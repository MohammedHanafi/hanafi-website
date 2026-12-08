(function () {
    "use strict";

    // Filters the articles on a category page (used on the Scholarship page).
    var form = document.querySelector(".post-filter");
    if (!form) { return; }

    var items = Array.prototype.slice.call(document.querySelectorAll(".post-item"));
    var search = document.getElementById("filterSearch");
    var country = document.getElementById("filterCountry");
    var level = document.getElementById("filterLevel");
    var funding = document.getElementById("filterFunding");
    var open = document.getElementById("filterOpen");
    var count = document.getElementById("filterCount");
    var none = document.getElementById("filterNone");
    var DAY = 24 * 60 * 60 * 1000;
    var now = Date.now();

    function apply() {
        var terms = ((search && search.value) || "").toLowerCase().split(/\s+/).filter(Boolean);
        var shown = 0;

        items.forEach(function (item) {
            var card = item.querySelector(".post-card");
            if (!card) { return; }
            var text = (card.getAttribute("data-search") || "").toLowerCase();
            var ok = terms.every(function (term) { return text.indexOf(term) !== -1; });

            if (ok && country && country.value) { ok = card.getAttribute("data-country") === country.value; }
            if (ok && level && level.value) {
                var cardLevel = card.getAttribute("data-level");
                ok = cardLevel === level.value || cardLevel === "Any level";
            }
            if (ok && funding && funding.value) { ok = card.getAttribute("data-funding") === funding.value; }
            if (ok && open && open.checked) {
                var deadline = Date.parse(card.getAttribute("data-deadline-date"));
                if (!isNaN(deadline) && now >= deadline + DAY) { ok = false; }   // no deadline counts as open
            }

            if (ok) { item.removeAttribute("hidden"); shown += 1; } else { item.setAttribute("hidden", ""); }
        });

        var filtering = terms.length || (country && country.value) || (level && level.value) || (funding && funding.value) || (open && open.checked);
        if (count) { count.textContent = filtering ? shown + (shown === 1 ? " article found" : " articles found") : ""; }
        if (none) { if (shown === 0) { none.removeAttribute("hidden"); } else { none.setAttribute("hidden", ""); } }
    }

    form.addEventListener("submit", function (event) { event.preventDefault(); });
    [search, country, level, funding, open].forEach(function (control) {
        if (!control) { return; }
        control.addEventListener(control === search ? "input" : "change", apply);
    });
})();
