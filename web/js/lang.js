// Lightweight language routing for the static site.
// Convention:
// - Turkish pages: *.html (e.g., index.html)
// - English pages: *.en.html (e.g., index.en.html)
(function () {
  var STORAGE_KEY = "site_lang";

  function getStoredLang() {
    try { return localStorage.getItem(STORAGE_KEY); } catch (e) { return null; }
  }

  function setStoredLang(lang) {
    try { localStorage.setItem(STORAGE_KEY, lang); } catch (e) {}
  }

  function isEnglishPath(pathname) {
    return /\.en\.html$/i.test(pathname);
  }

  function toEnglishPath(pathname) {
    if (isEnglishPath(pathname)) return pathname;
    return pathname.replace(/\.html$/i, ".en.html");
  }

  function toTurkishPath(pathname) {
    return pathname.replace(/\.en\.html$/i, ".html");
  }

  function updateActiveLinks(lang) {
    var links = document.querySelectorAll("[data-lang]");
    for (var i = 0; i < links.length; i++) {
      var a = links[i];
      if (a.getAttribute("data-lang") === lang) a.classList.add("is-active");
      else a.classList.remove("is-active");
    }
  }

  function attachClickHandlers() {
    document.addEventListener("click", function (e) {
      var el = e.target;
      if (!el) return;
      var a = el.closest ? el.closest("a[data-lang]") : null;
      if (!a) return;
      var lang = a.getAttribute("data-lang");
      if (lang !== "tr" && lang !== "en") return;
      setStoredLang(lang);
      // Allow normal navigation to proceed.
    });
  }

  function maybeRedirect() {
    var stored = getStoredLang();
    if (stored !== "tr" && stored !== "en") return;

    var path = window.location.pathname || "";
    // Only handle .html pages (ignore directories, etc.)
    if (!/\.html$/i.test(path)) return;

    var isEn = isEnglishPath(path);
    if (stored === "en" && !isEn) {
      window.location.replace(toEnglishPath(path) + window.location.search + window.location.hash);
      return;
    }
    if (stored === "tr" && isEn) {
      window.location.replace(toTurkishPath(path) + window.location.search + window.location.hash);
      return;
    }
  }

  // Init
  attachClickHandlers();
  maybeRedirect();
  var currentLang = isEnglishPath(window.location.pathname || "") ? "en" : "tr";
  updateActiveLinks(currentLang);
})();

