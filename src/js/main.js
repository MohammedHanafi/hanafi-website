(function () {
    "use strict";

    // Back to top button
    var topButton = document.querySelector(".back-to-top");
    if (topButton) {
        var update = function () {
            var offset = window.pageYOffset || document.documentElement.scrollTop || 0;
            topButton.style.display = offset > 100 ? "block" : "none";
        };
        window.addEventListener("scroll", update, { passive: true });
        update();
        topButton.addEventListener("click", function (event) {
            event.preventDefault();
            var reduce = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
            window.scrollTo({ top: 0, behavior: reduce ? "auto" : "smooth" });
        });
    }

    // Current year in the footer
    Array.prototype.forEach.call(document.querySelectorAll(".js-year"), function (el) {
        el.textContent = new Date().getFullYear();
    });
})();
