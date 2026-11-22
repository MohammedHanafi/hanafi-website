(function () {
    "use strict";

    var form = document.getElementById("searchForm");
    var input = document.getElementById("searchInput");
    var results = document.getElementById("searchResults");
    var status = document.getElementById("searchStatus");
    if (!form || !input || !results || !status) { return; }

    var index = null;      // the list of articles, loaded once
    var loading = null;

    function load() {
        if (index) { return Promise.resolve(index); }
        if (!loading) {
            loading = fetch("/search-index.json")
                .then(function (response) {
                    if (!response.ok) { throw new Error("HTTP " + response.status); }
                    return response.json();
                })
                .then(function (data) { index = data; return index; });
        }
        return loading;
    }

    function formatDate(iso) {
        var d = new Date(iso);
        if (isNaN(d.getTime())) { return ""; }
        return d.toLocaleDateString("en-GB", { day: "numeric", month: "short", year: "numeric" });
    }

    function score(item, terms) {
        var title = (item.title || "").toLowerCase();
        var category = (item.category || "").toLowerCase();
        var excerpt = (item.excerpt || "").toLowerCase();
        var total = 0;
        for (var i = 0; i < terms.length; i += 1) {
            var inTitle = title.indexOf(terms[i]) !== -1;
            var inRest = category.indexOf(terms[i]) !== -1 || excerpt.indexOf(terms[i]) !== -1;
            if (!inTitle && !inRest) { return 0; }   // every word must appear somewhere
            total += inTitle ? 3 : 1;
        }
        return total;
    }

    function draw(matches) {
        results.textContent = "";
        matches.forEach(function (item) {
            var article = document.createElement("article");
            article.className = "search-result";

            var tag = document.createElement("span");
            tag.className = "story-category";
            tag.textContent = item.category || "";
            article.appendChild(tag);

            var heading = document.createElement("h3");
            heading.className = "search-result-title";
            var link = document.createElement("a");
            link.href = item.url;
            link.textContent = item.title;
            heading.appendChild(link);
            article.appendChild(heading);

            var meta = document.createElement("span");
            meta.className = "story-meta";
            meta.textContent = formatDate(item.date);
            article.appendChild(meta);

            if (item.excerpt) {
                var excerpt = document.createElement("p");
                excerpt.className = "search-result-excerpt";
                excerpt.textContent = item.excerpt;
                article.appendChild(excerpt);
            }
            results.appendChild(article);
        });
    }

    function run(query) {
        var terms = query.toLowerCase().split(/\s+/).filter(Boolean);
        if (!terms.length) {
            results.textContent = "";
            status.textContent = "";
            return;
        }
        load().then(function (items) {
            var matches = items
                .map(function (item) { return { item: item, score: score(item, terms) }; })
                .filter(function (entry) { return entry.score > 0; })
                .sort(function (a, b) {
                    return (b.score - a.score) || (new Date(b.item.date) - new Date(a.item.date));
                })
                .map(function (entry) { return entry.item; });
            draw(matches);
            status.textContent = matches.length === 0
                ? "No articles found for \u201c" + query.trim() + "\u201d."
                : matches.length + (matches.length === 1 ? " article found" : " articles found");
        }).catch(function () {
            results.textContent = "";
            status.textContent = "Search is not available right now. Please try again later.";
        });
    }

    function setUrl(query) {
        if (!window.history || !window.history.replaceState) { return; }
        var url = window.location.pathname + (query.trim() ? "?q=" + encodeURIComponent(query.trim()) : "");
        window.history.replaceState(null, "", url);
    }

    form.addEventListener("submit", function (event) {
        event.preventDefault();
        setUrl(input.value);
        run(input.value);
    });
    input.addEventListener("input", function () {
        setUrl(input.value);
        run(input.value);
    });

    var match = /[?&]q=([^&]*)/.exec(window.location.search);
    if (match) {
        try { input.value = decodeURIComponent(match[1].replace(/\+/g, " ")); } catch (err) { input.value = ""; }
        run(input.value);
    }
})();
