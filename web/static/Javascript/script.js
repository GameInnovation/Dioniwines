(() => {
  const features = document.querySelector(".section-features");
  const nav = document.querySelector("header nav");
  const menu = document.querySelector(".js--main-nav");
  const openButton = document.querySelector(".js--nav-icon");
  const closeButton = document.querySelector(".js--nav-icon-2");
  const mobile = matchMedia("(max-width: 1023px)");
  const reducedMotion = matchMedia("(prefers-reduced-motion: reduce)");

  const setMenu = (expanded) => {
    if (!nav || !menu || !openButton || !closeButton) return;
    nav.classList.toggle("menu-expanded", expanded && mobile.matches);
    openButton.setAttribute("aria-expanded", String(expanded && mobile.matches));
  };

  if (openButton && closeButton) {
    for (const [button, expanded] of [[openButton, true], [closeButton, false]]) {
      button.addEventListener("click", (event) => {
        event.preventDefault();
        setMenu(expanded);
        (expanded ? closeButton : openButton).focus();
      });
      button.addEventListener("keydown", (event) => {
        if (event.key === " ") {
          event.preventDefault();
          button.click();
        }
      });
    }
    mobile.addEventListener("change", () => setMenu(false));
    nav.addEventListener("keydown", (event) => {
      if (event.key === "Escape" && nav.classList.contains("menu-expanded")) {
        setMenu(false);
        openButton.focus();
      }
    });
    menu.addEventListener("click", (event) => {
      if (event.target.closest('a[href^="#"]')?.hash) setMenu(false);
    });
  }

  if (nav && features) {
    const updateSticky = () => nav.classList.toggle("sticky", features.getBoundingClientRect().top <= 60);
    updateSticky();
    window.addEventListener("scroll", updateSticky, { passive: true });
    window.addEventListener("resize", updateSticky);
  }

  if (!reducedMotion.matches && "IntersectionObserver" in window) {
    document.documentElement.classList.add("dioni-motion");
    const observer = new IntersectionObserver((entries) => {
      for (const entry of entries) {
        if (entry.isIntersecting) {
          entry.target.classList.add("dioni-revealed");
          observer.unobserve(entry.target);
        }
      }
    }, { rootMargin: "0px 0px -15% 0px" });
    document.querySelectorAll(".js--wp-1, .js--wp-2, .js--wp-3, .js--wp-4").forEach((el) => observer.observe(el));
  }

  const contact = document.querySelector("[data-demo-contact]");
  if (contact) {
    contact.addEventListener("submit", (event) => {
      event.preventDefault();
      contact.querySelector("[role=status]").textContent = contact.dataset.demoContact;
      contact.reset();
    });
  }
})();
