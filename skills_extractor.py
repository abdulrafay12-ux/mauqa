
import csv
import re
from pathlib import Path
from collections import Counter


def load_opportunities():
    csv_path = Path(__file__).parent / "data" / "opportunities.csv"

    with open(csv_path, "r", encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)

        return [
            row for row in reader
            if row and (row.get("Opportunity") or "").strip()
        ]


SKILL_ALIASES = {
    "js": "JavaScript",
    "javascript": "JavaScript",
    "react js": "React",
    "react.js": "React",
    "ml": "Machine Learning",
    "ai": "Artificial Intelligence",
    "large language models": "LLMs",
    "rest api": "REST APIs",
    "rest apis": "REST APIs",
    "sklearn": "Scikit-learn",
    "scikit-learn": "Scikit-learn",
    "node.js": "Node.js",
    "node js": "Node.js",
    "typescript": "TypeScript",
}


CATEGORIES = {
    "Programming": [
        "Python", "JavaScript", "Java", "C++", "C#", "Go",
        "TypeScript", "PHP", "Ruby", "Kotlin", "Rust"
    ],
    "AI & Machine Learning": [
        "Artificial Intelligence", "Machine Learning", "Deep Learning",
        "LLMs", "RAG", "Generative AI", "PyTorch", "TensorFlow",
        "Scikit-learn", "Pandas", "NumPy", "Transformers",
        "Computer Vision", "NLP", "LangChain"
    ],
    "Web Development": [
        "HTML", "CSS", "React", "Angular", "Vue", "Node.js",
        "Django", "Flask", "FastAPI", "WordPress", "Flutter"
    ],
    "Databases": [
        "SQL", "MySQL", "PostgreSQL", "MongoDB", "Supabase",
        "Vector Databases", "ClickHouse"
    ],
    "Tools & Platforms": [
        "Git", "Docker", "Linux", "Jupyter", "n8n",
        "Zapier", "Jira", "Power BI", "Tableau", "Excel"
    ],
    "Soft Skills": [
        "Communication", "Negotiation", "Problem-solving",
        "Critical thinking", "Research", "Writing",
        "Teamwork", "Customer handling"
    ],
}


def split_skills(text):
    skills = []
    current = ""
    depth = 0

    for char in text:
        if char == "(":
            depth += 1
        elif char == ")":
            depth = max(0, depth - 1)

        if char == "," and depth == 0:
            if current.strip():
                skills.append(current.strip())
            current = ""
        else:
            current += char

    if current.strip():
        skills.append(current.strip())

    return skills


def normalise_skill(skill):
    skill = re.sub(r"\s+", " ", skill).strip()

    skill = SKILL_ALIASES.get(skill.lower(), skill)

    # Match category skill names consistently, regardless of capitalisation.
    for category_skills in CATEGORIES.values():
        for category_skill in category_skills:
            if skill.lower() == category_skill.lower():
                return category_skill

    return skill


def extract_skills(opportunities):
    skill_counts = Counter()
    skills_by_opportunity = []

    for opportunity in opportunities:
        raw_skills = opportunity.get("Skills Required", "")
        skills = split_skills(raw_skills)

        unique_skills = {
            normalise_skill(skill)
            for skill in skills
            if skill.strip()
        }

        skill_counts.update(unique_skills)
        skills_by_opportunity.append(unique_skills)

    return skill_counts, skills_by_opportunity


def get_skill_opportunities(opportunities, skills_by_opportunity):
    skill_opportunities = {}

    for opportunity, skills in zip(opportunities, skills_by_opportunity):

        for skill in skills:
            skill_opportunities.setdefault(skill, []).append(opportunity)

    return skill_opportunities


def categorise_skills(skills_by_opportunity):
    category_counts = Counter()

    for skills in skills_by_opportunity:
        categories_found = set()

        for category, category_skills in CATEGORIES.items():
            category_skill_names = {
                skill.lower() for skill in category_skills
            }

            if any(skill.lower() in category_skill_names for skill in skills):
                categories_found.add(category)

        category_counts.update(categories_found)

    return category_counts


def get_category_details(skill_counts, skill_opportunities, category_counts):
    category_details = []

    for category, category_skills in CATEGORIES.items():
        skills = []

        for skill in category_skills:
            count = skill_counts.get(skill, 0)

            if count > 0:
                skills.append({
                    "skill": skill,
                    "count": count,
                    "opportunities": skill_opportunities.get(skill, [])
                })

        if skills:
            skills.sort(key=lambda item: item["count"], reverse=True)

            category_details.append({
                "category": category,
                "count": category_counts.get(category, 0),
                "skills": skills
            })

    return category_details


def main():
    opportunities = load_opportunities()

    print(f"Total opportunities analysed: {len(opportunities)}")

    skill_counts, skills_by_opportunity = extract_skills(opportunities)

    print("\nTOP 20 MOST REQUESTED SKILLS\n")

    for skill, count in skill_counts.most_common(20):
        print(f"{skill}: {count} opportunities")

    category_counts = categorise_skills(skills_by_opportunity)

    print("\nOPPORTUNITIES BY SKILL CATEGORY\n")

    for category, count in category_counts.most_common():
        print(f"{category}: {count} opportunities")

    skill_opportunities = get_skill_opportunities(
        opportunities,
        skills_by_opportunity
    )

    category_details = get_category_details(
        skill_counts,
        skill_opportunities,
        category_counts
    )

    print("\nSKILLS AVAILABLE BY CATEGORY\n")

    for category in category_details:
        print(f"\n{category['category']}:")

        for skill in category["skills"]:
            print(f"  {skill['skill']}: {skill['count']} opportunities")


if __name__ == "__main__":
    main()
