/* LeoraOS 1 Flowers Gate — Lightbox & Media Interactions */
(function () {
  "use strict";

  document.addEventListener("DOMContentLoaded", () => {
    const lb = document.getElementById("lightbox");
    const lbImg = document.getElementById("lightbox-img");
    const lbCap = document.getElementById("lightbox-cap");
    if (!lb || !lbImg || !lbCap) return;

    document.querySelectorAll("[data-lightbox]").forEach((card) => {
      card.addEventListener("click", () => {
        const src = card.getAttribute("data-lightbox");
        const cap = card.getAttribute("data-caption") || "";
        if (!src) return;
        lbImg.src = src;
        lbImg.alt = cap;
        lbCap.textContent = cap;
        lb.classList.add("open");
      });
    });

    const closeLb = () => lb.classList.remove("open");
    lb.addEventListener("click", (e) => {
      if (e.target === lb || e.target.id === "lightbox-close") closeLb();
    });
    document.addEventListener("keydown", (e) => {
      if (e.key === "Escape") closeLb();
    });
  });
})();
