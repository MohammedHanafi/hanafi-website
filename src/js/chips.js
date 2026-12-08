(function () {
    "use strict";

    // A scholarship whose deadline has passed is marked "Closed". Done in the browser so it stays
    // correct without rebuilding the site.
    var DAY = 24 * 60 * 60 * 1000;
    var now = Date.now();

    Array.prototype.forEach.call(document.querySelectorAll(".chip-deadline[data-deadline]"), function (chip) {
        var time = Date.parse(chip.getAttribute("data-deadline"));
        if (isNaN(time)) { return; }
        var label = chip.querySelector(".chip-deadline-text");
        if (now >= time + DAY) {
            chip.classList.add("chip-closed");
            if (label) { label.textContent = label.textContent.replace(/^Deadline:/, "Closed:"); }
        } else if (time - now <= 14 * DAY) {
            chip.classList.add("chip-soon");
        }
    });
})();
