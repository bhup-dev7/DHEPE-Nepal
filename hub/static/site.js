const menu = document.querySelector("#menu");
function toggle(open) {
  menu.setAttribute("aria-expanded", String(open));
  document.querySelector("#nav").classList.toggle("open", open);
}
menu.onclick = () => toggle(menu.getAttribute("aria-expanded") !== "true");
document.addEventListener("keydown", (event) => {
  if (event.key === "Escape" && menu.getAttribute("aria-expanded") === "true") {
    toggle(false);
    menu.focus();
  }
});
document
  .querySelectorAll("[data-print]")
  .forEach((button) => (button.onclick = () => window.print()));
const nav = document.querySelector("#nav");
menu.addEventListener("click", () => {
  if (nav.classList.contains("open")) nav.querySelector("a").focus();
});
document.addEventListener("click", (e) => {
  if (!nav.contains(e.target) && !menu.contains(e.target)) toggle(false);
});
document.addEventListener("focusin", (e) => {
  if (!nav.contains(e.target) && !menu.contains(e.target)) toggle(false);
});
for (const field of document.querySelectorAll(".write textarea")) {
  field.addEventListener("input", () => {
    field.style.height = "auto";
    field.style.height = field.scrollHeight + 4 + "px";
  });
}
