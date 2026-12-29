const nav = document.querySelector(".primary-navigation");
const menuToggle = document.querySelector(".menu-toggle");

if (nav && menuToggle) {
  menuToggle.addEventListener("click", () => {
    const isOpen = nav.classList.toggle("is-open");
    menuToggle.setAttribute("aria-expanded", String(isOpen));
    menuToggle.setAttribute("aria-label", isOpen ? "Close menu" : "Open menu");
  });

  document.addEventListener("click", event => {
    const link = event.target.closest('a[href]');
    if (link && nav.classList.contains("is-open")) {
      nav.classList.remove("is-open");
      menuToggle.setAttribute("aria-expanded", "false");
      menuToggle.setAttribute("aria-label", "Open menu");
    }
  });
}

document.querySelectorAll(".site-message").forEach(message => {
  window.setTimeout(() => {
    message.classList.add("is-dismissing");
    window.setTimeout(() => message.remove(), 400);
  }, 5000);
});

