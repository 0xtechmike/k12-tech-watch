/* Sets the light or dark theme before the page draws, so it never flashes the wrong one.
   A saved choice wins; otherwise the device setting is used. The switch itself is in app.js. */
(function () {
  var saved = null;
  try { saved = localStorage.getItem("theme"); } catch (e) { /* storage blocked: follow the device */ }
  var dark = saved === "dark" || (saved !== "light" && window.matchMedia("(prefers-color-scheme: dark)").matches);
  document.documentElement.setAttribute("data-theme", dark ? "dark" : "light");
})();

/* Mobile menu: on small screens the theme switch and site links sit behind a Menu button.
   Without JavaScript they stay visible. */
(function () {
  document.documentElement.classList.add("js-nav");
  document.addEventListener("DOMContentLoaded", function () {
    var button = document.querySelector(".nav-toggle");
    var menu = document.getElementById("site-menu");
    if (!button || !menu) return;
    var label = button.querySelector(".nav-toggle-label");
    function set(open) {
      button.setAttribute("aria-expanded", open ? "true" : "false");
      menu.classList.toggle("is-open", open);
      if (label) label.textContent = open ? "Close" : "Menu";
    }
    button.addEventListener("click", function () {
      set(button.getAttribute("aria-expanded") !== "true");
    });
    document.addEventListener("keydown", function (e) {
      if (e.key === "Escape" && menu.classList.contains("is-open")) { set(false); button.focus(); }
    });
    document.addEventListener("click", function (e) {
      if (menu.classList.contains("is-open") && !e.target.closest(".site-header")) set(false);
    });
    window.matchMedia("(min-width: 44.01rem)").addEventListener("change", function (m) { if (m.matches) set(false); });
  });
})();
