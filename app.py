
import csv
from pathlib import Path
from datetime import datetime, timezone

from flask import (
    Flask,
    render_template,
    render_template_string,
    request,
    redirect,
    url_for
)

from skills_extractor import (
    extract_skills,
    categorise_skills,
    get_skill_opportunities,
    get_category_details
)

app = Flask(__name__)


# =================================
# CSV READING
# =================================

def read_csv_file(csv_path):
    """Read CSV files while handling blank lines and common delimiters."""

    with open(csv_path, "r", encoding="utf-8-sig", newline="") as file:
        sample = file.read(4096)
        file.seek(0)

        try:
            dialect = csv.Sniffer().sniff(sample, delimiters=",;\t|")
        except csv.Error:
            dialect = csv.excel

        reader = csv.DictReader(
            (line for line in file if line.strip()),
            dialect=dialect
        )

        rows = []

        for row in reader:
            if not row:
                continue

            cleaned_row = {
                key.strip(): (value or "").strip()
                for key, value in row.items()
                if key and key.strip()
            }

            if cleaned_row:
                rows.append(cleaned_row)

        return rows


# =================================
# OPPORTUNITIES
# =================================

def get_opportunities():
    opportunities = []

    csv_path = Path(__file__).parent / "data" / "opportunities.csv"

    rows = read_csv_file(csv_path)

    for job in rows:
        job.setdefault("ID", "")
        job.setdefault("Application Link", "")
        job.setdefault("Organisation", "")
        job.setdefault("Opportunity", "")
        job.setdefault("Industry", "")
        job.setdefault("City", "")
        job.setdefault("Education Required", "")
        job.setdefault("Skills Required", "")
        job.setdefault("Paid/Unpaid", "")
        job.setdefault("Deadline", "")
        job.setdefault("Source", "")
        job.setdefault("Last Verified", "")
        job.setdefault("Notes", "")

        job["Expired"] = job["ID"].strip().lstrip("0") == "6"

        opportunities.append(job)

    return opportunities


# =================================
# LEARNING RESOURCES
# =================================

def get_learning_resources():
    csv_path = Path(__file__).parent / "data" / "learning_resources.csv"

    return read_csv_file(csv_path)


# =================================
# HOME PAGE
# =================================

@app.route("/")
def home():
    all_opportunities = get_opportunities()

    opportunities = [
        job for job in all_opportunities
        if job.get("Opportunity", "")
    ]

    skill_counts, skills_by_opportunity = extract_skills(opportunities)

    category_counts = categorise_skills(skills_by_opportunity)

    skill_opportunities = get_skill_opportunities(
        opportunities,
        skills_by_opportunity
    )

    category_details = get_category_details(
        skill_counts,
        skill_opportunities,
        category_counts
    )

    top_skills = [
        {"skill": skill, "count": count}
        for skill, count in skill_counts.most_common(10)
    ]

    category_data = [
        {"category": category, "count": count}
        for category, count in category_counts.most_common()
    ]

    skill_opportunities_data = {
        skill: [
            {
                "opportunity": job.get("Opportunity", ""),
                "organisation": job.get("Organisation", ""),
                "city": job.get("City", ""),
                "industry": job.get("Industry", ""),
                "application_link": (
                    "" if job.get("Expired")
                    else job.get("Application Link", "")
                ),
                "paid": job.get("Paid/Unpaid", ""),
                "expired": job.get("Expired", False)
            }
            for job in jobs
        ]
        for skill, jobs in skill_opportunities.items()
    }

    all_learning_resources = get_learning_resources()

    # Match singular and plural skill names.
    skill_aliases = {
        "apis": ["api", "apis"],
        "rest apis": ["rest api", "rest apis"],
    }

    learning_skills = []

    for item in top_skills:
        skill = item["skill"]
        normalised_skill = skill.strip().casefold()

        matching_names = skill_aliases.get(
            normalised_skill,
            [normalised_skill]
        )

        skill_resources = [
            resource
            for resource in all_learning_resources
            if resource.get("Skill", "").strip().casefold()
            in matching_names
        ]

        learning_skills.append({
            "skill": skill,
            "count": item["count"],
            "resources": skill_resources
        })

        print(
            f"LEARNING SKILL: {skill} | "
            f"RESOURCES FOUND: {len(skill_resources)}"
        )

    print("OPPORTUNITIES LOADED:", len(all_opportunities))
    print("OPPORTUNITIES DISPLAYED:", len(opportunities))
    print("LEARNING RESOURCES LOADED:", len(all_learning_resources))
    print("LEARNING SKILLS:", len(learning_skills))

    for job in all_opportunities:
        if job.get("Expired"):
            print(
                "EXPIRED LISTING:",
                job.get("ID"),
                job.get("Organisation"),
                job.get("Opportunity")
            )

    return render_template(
        "index.html",
        opportunities=opportunities,
        top_skills=top_skills,
        category_data=category_data,
        category_details=category_details,
        skill_opportunities_data=skill_opportunities_data,
        learning_skills=learning_skills
    )


# =================================
# USER FEEDBACK
# =================================

@app.route("/feedback", methods=["POST"])
def submit_feedback():

    useful_options = [
        "Yes",
        "Something useful, but not exactly what I needed",
        "No"
    ]

    section_options = [
        "Finding opportunities",
        "Exploring in-demand skills",
        "Learning resources",
        "All of them"
    ]

    reuse_options = [
        "Yes",
        "Maybe",
        "No"
    ]

    useful = request.form.get("useful", "").strip()
    useful_section = request.form.get("useful_section", "").strip()
    use_again = request.form.get("use_again", "").strip()
    comment = request.form.get("comment", "").strip()

    # Validate the submitted answers.
    if (
        useful not in useful_options
        or useful_section not in section_options
        or use_again not in reuse_options
        or len(comment) > 500
    ):
        return "Invalid feedback submission. Please check your answers.", 400

    # Store feedback separately from other project data.
    data_directory = Path(__file__).parent / "data"
    data_directory.mkdir(exist_ok=True)

    feedback_path = data_directory / "feedback.csv"

    feedback_headers = [
        "Timestamp",
        "Useful",
        "Useful Section",
        "Use Again",
        "Comment"
    ]

    file_exists = feedback_path.exists() and feedback_path.stat().st_size > 0

    with open(
        feedback_path,
        "a",
        encoding="utf-8-sig",
        newline=""
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=feedback_headers
        )

        if not file_exists:
            writer.writeheader()

        writer.writerow({
            "Timestamp": datetime.now(timezone.utc).isoformat(),
            "Useful": useful,
            "Useful Section": useful_section,
            "Use Again": use_again,
            "Comment": comment
        })

    print("NEW FEEDBACK SUBMISSION SAVED.")

    return render_template_string("""
        <!DOCTYPE html>
        <html lang="en">
        <head>
            <meta charset="UTF-8">
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <title>Thank You | Mauqa</title>
            <style>
                * {
                    box-sizing: border-box;
                }

                body {
                    margin: 0;
                    min-height: 100vh;
                    display: flex;
                    justify-content: center;
                    align-items: center;
                    padding: 20px;
                    background: #EEF2F8;
                    font-family: Arial, sans-serif;
                    color: #142238;
                }

                .thank-you-card {
                    max-width: 500px;
                    width: 100%;
                    padding: 45px 30px;
                    text-align: center;
                    background: white;
                    border: 1px solid #D5DFEC;
                    border-radius: 16px;
                    box-shadow: 0 5px 18px rgba(11, 31, 58, 0.07);
                }

                h1 {
                    color: #0B1F3A;
                    margin-bottom: 15px;
                }

                p {
                    color: #58677D;
                    line-height: 1.7;
                }

                a {
                    display: inline-block;
                    margin-top: 20px;
                    padding: 12px 20px;
                    background: #155EEF;
                    color: white;
                    text-decoration: none;
                    border-radius: 7px;
                    font-weight: bold;
                }

                a:hover {
                    background: #104BC4;
                }
            </style>
        </head>
        <body>
            <div class="thank-you-card">
                <h1>Thank you!</h1>
                <p>
                    Your feedback has been received.
                    It will help us make Mauqa better
                    for students and fresh graduates.
                </p>
                <a href="/">Return to Mauqa</a>
            </div>
        </body>
        </html>
    """)


# =================================
# RUN APPLICATION
# =================================

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
