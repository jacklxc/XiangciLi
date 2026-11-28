const languageSetting = document.getElementById("blog-language");
const blogLanguageKey = "fieldward-language";
const editions = new Map(
  Array.from(document.querySelectorAll('link[rel="alternate"][hreflang]'), link => [link.hreflang, link.href])
);

window.addEventListener("pageshow", () => {
  const pageLanguage = document.documentElement.lang;
  languageSetting.value = pageLanguage;
  if (window.location.pathname.endsWith("/")) {
    let preferredLanguage;
    try {
      preferredLanguage = localStorage.getItem(blogLanguageKey);
    } catch {}
    if (preferredLanguage !== pageLanguage && editions.has(preferredLanguage)) {
      window.location.replace(editions.get(preferredLanguage));
      return;
    }
  }
  languageSetting.disabled = false;
});

languageSetting.addEventListener("change", () => {
  const language = languageSetting.value;
  try {
    localStorage.setItem(blogLanguageKey, language);
  } catch {}
  window.location.assign(editions.get(language));
});
