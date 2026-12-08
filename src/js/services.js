(function () {
    "use strict";

    // Tap a service to open its panel; opening one closes the others.
    var buttons = Array.prototype.slice.call(document.querySelectorAll("[data-accordion-target]"));
    if (!buttons.length) { return; }

    function setOpen(button, open) {
        var panel = document.querySelector(button.getAttribute("data-accordion-target"));
        if (!panel) { return; }
        panel.classList.toggle("show", open);
        button.setAttribute("aria-expanded", open ? "true" : "false");
    }

    buttons.forEach(function (button) {
        button.addEventListener("click", function () {
            var open = button.getAttribute("aria-expanded") !== "true";
            buttons.forEach(function (other) { if (other !== button) { setOpen(other, false); } });
            setOpen(button, open);
        });
    });
})();
