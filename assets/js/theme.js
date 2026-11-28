const systemTheme = window.matchMedia("(prefers-color-scheme: dark)");
function applyTheme() {
  let theme;
  try { theme = localStorage.getItem("theme"); } catch {}
  if (theme !== "dark" && theme !== "light") theme = systemTheme.matches ? "dark" : "light";
  document.documentElement.dataset.theme = theme;
}
applyTheme();
systemTheme.addEventListener("change", applyTheme);
window.addEventListener("storage", applyTheme);
