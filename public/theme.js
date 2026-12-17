/* Sets the light or dark theme before the page draws, so it never flashes the wrong one.
   A saved choice wins; otherwise the device setting is used. The switch itself is in app.js. */
(function () {
  var saved = null;
  try { saved = localStorage.getItem("theme"); } catch (e) { /* storage blocked: follow the device */ }
  var dark = saved === "dark" || (saved !== "light" && window.matchMedia("(prefers-color-scheme: dark)").matches);
  document.documentElement.setAttribute("data-theme", dark ? "dark" : "light");
})();
