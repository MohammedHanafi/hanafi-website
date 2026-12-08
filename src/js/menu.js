(function () {
    "use strict";

    // Today's date in the top strip
    var dateEl = document.getElementById("today-date");
    if (dateEl) {
        try {
            dateEl.textContent = new Date().toLocaleDateString("en-GB", { weekday: "long", day: "numeric", month: "long", year: "numeric" });
        } catch (err) { /* leave it empty */ }
    }

    // The "Menu" button on phones
    var toggler = document.querySelector("[data-nav-toggle]");
    var panel = document.getElementById("navbarCollapse");
    if (toggler && panel) {
        toggler.addEventListener("click", function () {
            var open = !panel.classList.contains("show");
            panel.classList.toggle("show", open);
            toggler.setAttribute("aria-expanded", open ? "true" : "false");
        });
        document.addEventListener("keydown", function (event) {
            if (event.key === "Escape" && panel.classList.contains("show") && !document.querySelector(".main-nav .dropdown.show")) {
                panel.classList.remove("show");
                toggler.setAttribute("aria-expanded", "false");
                toggler.focus();
            }
        });
    }

    // Dropdown menus. On large screens they also open on hover or keyboard focus (CSS); this adds tap/click.
    var dropdowns = Array.prototype.slice.call(document.querySelectorAll(".main-nav .dropdown"));

    function isDesktop() {
        return window.matchMedia("(min-width: 992px)").matches;
    }

    function setOpen(dropdown, open) {
        var toggle = dropdown.querySelector("[data-menu-toggle]");
        var menu = dropdown.querySelector(".dropdown-menu");
        dropdown.classList.toggle("show", open);
        menu.classList.toggle("show", open);
        toggle.setAttribute("aria-expanded", open ? "true" : "false");
    }

    function closeAll(except) {
        dropdowns.forEach(function (dropdown) {
            if (dropdown !== except) { setOpen(dropdown, false); }
        });
    }

    dropdowns.forEach(function (dropdown) {
        var toggle = dropdown.querySelector("[data-menu-toggle]");
        toggle.addEventListener("click", function (event) {
            event.preventDefault();
            dropdown.classList.remove("dropdown-dismissed");
            var open = !dropdown.classList.contains("show");
            closeAll(dropdown);
            setOpen(dropdown, open);
        });
        dropdown.addEventListener("mouseleave", function () {
            dropdown.classList.remove("dropdown-dismissed");
            if (isDesktop()) { setOpen(dropdown, false); }
        });
        dropdown.addEventListener("focusout", function (event) {
            if (!dropdown.contains(event.relatedTarget)) { dropdown.classList.remove("dropdown-dismissed"); }
        });
    });

    document.addEventListener("click", function (event) {
        if (!event.target.closest(".main-nav .dropdown")) { closeAll(); }
    });

    document.addEventListener("keydown", function (event) {
        if (event.key !== "Escape") { return; }
        // Escape closes a menu even if the mouse is still resting on it (or focus is inside it)
        var open = document.querySelector(".main-nav .dropdown.show, .main-nav .dropdown:hover, .main-nav .dropdown:focus-within");
        if (open) {
            setOpen(open, false);
            open.classList.add("dropdown-dismissed");
            open.querySelector("[data-menu-toggle]").focus();
        }
    });
})();
