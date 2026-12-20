
document.addEventListener('DOMContentLoaded', () => {

    // Smooth scrolling
    document.querySelectorAll('a[href^="#"]').forEach(link => {
        link.addEventListener('click', function (event) {
            const target = document.querySelector(this.getAttribute('href'));

            if (target) {
                event.preventDefault();
                target.scrollIntoView({ behavior: 'smooth' });
            }
        });
    });


    // Copyright year
    const footer = document.querySelector('footer p');

    if (footer) {
        footer.textContent = `© ${new Date().getFullYear()} Mauqa. Built for opportunity.`;
    }


    // Filter elements
    const searchInput = document.getElementById('searchInput');
    const cityFilter = document.getElementById('cityFilter');
    const industryFilter = document.getElementById('industryFilter');
    const paymentFilter = document.getElementById('paymentFilter');

    const clearFilters = document.getElementById('clearFilters');
    const resultsCount = document.getElementById('resultsCount');

    const cards = document.querySelectorAll('.opportunity-card');


    // Filter opportunities
    function filterOpportunities() {

        const search = searchInput.value.toLowerCase().trim();
        const city = cityFilter.value.toLowerCase();
        const industry = industryFilter.value.toLowerCase();
        const payment = paymentFilter.value.toLowerCase();

        let visibleCount = 0;

        cards.forEach(card => {

            const title = card.dataset.title || '';
            const organisation = card.dataset.organisation || '';
            const cardCity = card.dataset.city || '';
            const cardIndustry = card.dataset.industry || '';
            const cardPayment = card.dataset.payment || '';
            const cardText = card.textContent.toLowerCase();

            const matchesSearch =
                !search ||
                cardText.includes(search) ||
                title.includes(search) ||
                organisation.includes(search);

            const matchesCity =
                !city || cardCity.includes(city);


            // Industry matching
            let matchesIndustry = true;

            if (industry === 'artificial intelligence') {
                matchesIndustry =
                    /ai|artificial intelligence|machine learning|llm/i.test(cardIndustry + ' ' + cardText);

            } else if (industry === 'it') {
                matchesIndustry =
                    /it|technology|technical support|network/i.test(cardIndustry);

            } else if (industry === 'software development') {
                matchesIndustry =
                    /software|developer|programming/i.test(cardIndustry + ' ' + title);

            } else if (industry === 'data') {
                matchesIndustry =
                    /data|analytics|analyst/i.test(cardIndustry + ' ' + title);

            } else if (industry === 'sales') {
                matchesIndustry =
                    /sales|business development|lead generation/i.test(cardIndustry + ' ' + title);

            } else if (industry === 'digital marketing') {
                matchesIndustry =
                    /digital marketing|marketing/i.test(cardIndustry + ' ' + title);

            } else if (industry === 'education') {
                matchesIndustry =
                    /education|teaching|instructor|training/i.test(cardIndustry + ' ' + title);
            }


            // Compensation matching
            let matchesPayment = true;

            if (payment === 'paid') {
                matchesPayment =
                    cardPayment.startsWith('paid');

            } else if (payment === 'unpaid') {
                matchesPayment =
                    cardPayment.includes('unpaid');

            } else if (payment === 'commission') {
                matchesPayment =
                    cardPayment.includes('commission');
            }


            // Show or hide cards
            const isVisible =
                matchesSearch &&
                matchesCity &&
                matchesIndustry &&
                matchesPayment;

            card.style.display = isVisible ? '' : 'none';

            if (isVisible) {
                visibleCount++;
            }

        });


        // Update results counter
        if (resultsCount) {
            resultsCount.textContent =
                `${visibleCount} ${visibleCount === 1 ? 'opportunity' : 'opportunities'} found`;
        }

    }


    // Clear all filters
    if (clearFilters) {

        clearFilters.addEventListener('click', () => {

            searchInput.value = '';
            cityFilter.value = '';
            industryFilter.value = '';
            paymentFilter.value = '';

            filterOpportunities();

        });

    }


    // Filter event listeners
    if (searchInput && cityFilter && industryFilter && paymentFilter) {

        searchInput.addEventListener('input', filterOpportunities);
        cityFilter.addEventListener('change', filterOpportunities);
        industryFilter.addEventListener('change', filterOpportunities);
        paymentFilter.addEventListener('change', filterOpportunities);

    }


    // Initial results count
    filterOpportunities();

});
