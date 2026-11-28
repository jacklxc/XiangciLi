const menu = document.querySelector(".menu-toggle");
const nav = document.querySelector("#sections");
const links = [...nav.querySelectorAll('a[href^="#"]')];
const sections = links.map(link => document.getElementById(link.hash.slice(1)));
const themeSelect = document.getElementById("theme");

menu.hidden = false;
menu.addEventListener("click", () => {
  menu.setAttribute("aria-expanded", menu.getAttribute("aria-expanded") !== "true");
});
nav.addEventListener("click", () => menu.setAttribute("aria-expanded", "false"));
document.addEventListener("keydown", event => {
  if (event.key === "Escape" && menu.getAttribute("aria-expanded") === "true") {
    menu.setAttribute("aria-expanded", "false");
    menu.focus();
  }
});

function markCurrentSection() {
  const headerBottom = document.querySelector(".site-header").getBoundingClientRect().bottom;
  let current = 0;
  sections.forEach((section, index) => {
    if (section.getBoundingClientRect().top <= headerBottom + 12) current = index;
  });
  if (window.innerHeight + window.scrollY >= document.documentElement.scrollHeight - 1) {
    current = sections.length - 1;
  }
  links.forEach((link, index) => {
    if (index === current) link.setAttribute("aria-current", "location");
    else link.removeAttribute("aria-current");
  });
}
markCurrentSection();
window.addEventListener("scroll", markCurrentSection, { passive: true });
window.addEventListener("resize", markCurrentSection);

function syncThemeSelect() {
  try { themeSelect.value = localStorage.getItem("theme") || "auto"; } catch {}
}
syncThemeSelect();
window.addEventListener("pageshow", () => { applyTheme(); syncThemeSelect(); });
themeSelect.addEventListener("change", () => {
  try {
    if (themeSelect.value === "auto") localStorage.removeItem("theme");
    else localStorage.setItem("theme", themeSelect.value);
  } catch {}
  applyTheme();
});
