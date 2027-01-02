/* LeoraOS 1 Flowers Gate — Interactive Portal Controller */
(function () {
  "use strict";

  let curLang = "es";
  let curCat = "all";
  let pkgManifest = {};
  let releaseCfg = {
    os_name: "LeoraOS 1 Flowers Gate",
    version: "1.0.0-LTS",
    arch: "amd64 (x86_64)",
    iso_filename: "LeoOS-1-Flowers-Gate-LTS-amd64.iso",
    iso_size_label: "~3.8 GB",
    iso_sha256: "Generado por finalize-iso-release.sh (editar en config/release-links.json)",
    iso_google_drive_url: "https://drive.google.com/drive/my-drive",
  };

  const $ = (sel) => document.querySelector(sel);
  const $$ = (sel) => Array.from(document.querySelectorAll(sel));

  function t(key) {
    return (window.LEORA_I18N[curLang] && window.LEORA_I18N[curLang][key]) || window.LEORA_I18N.es[key] || key;
  }

  function applyI18n() {
    $$("[data-i18n]").forEach((el) => {
      el.textContent = t(el.getAttribute("data-i18n"));
    });
    $$(".lang-pill").forEach((b) => b.classList.toggle("active", b.dataset.lang === curLang));
    renderApps();
    applyReleaseConfig();
  }

  function renderApps() {
    const grid = $("#apps-grid");
    if (!grid) return;
    const list = window.LEORA_APPS.filter((a) => curCat === "all" || a.cat === curCat);
    grid.innerHTML = "";
    list.forEach((app) => {
      const meta = pkgManifest[app.pkg];
      const sizeTxt = meta ? `${meta.size_kb} KB · .deb` : ".deb listo";
      const desc = app[`short_${curLang}`] || app.short_es;
      const card = document.createElement("article");
      card.className = "app-card";
      const plats = (app.platforms || ["Linux"]).map((p) => {
        const cls = p.startsWith("Win") ? "plat-pill win" : p.startsWith("And") ? "plat-pill and" : "plat-pill";
        return `<span class="${cls}">${p}</span>`;
      }).join("");
      card.innerHTML = `
        <div class="app-card-head">
          <img class="app-icon" src="${app.icon}" alt="${app.name}" loading="lazy">
          <div>
            <h3>${app.name}</h3>
            <div class="app-cat">${t(app.cat)}</div>
          </div>
        </div>
        <div class="plat-row">${plats}</div>
        <p class="app-desc">${desc}</p>
        <div class="app-foot">
          <span>${sizeTxt}</span>
          <span class="app-badge">${t("dl_deb")} →</span>
        </div>
      `;
      card.addEventListener("click", () => openAppModal(app));
      grid.appendChild(card);
    });
  }

  const RELEASES_BASE = "https://github.com/Linesi1989/LeoraOS-Web/releases/download/v1.0.0-flowers-gate";

  function openAppModal(app) {
    const modal = $("#app-modal");
    const meta = pkgManifest[app.pkg] || {
      filename: `${app.pkg}_1.0.0_all.deb`,
      url: `downloads/${app.pkg}_1.0.0_all.deb`,
      github_release_url: `${RELEASES_BASE}/${app.pkg}_1.0.0_all.deb`,
      size_kb: "—",
      sha256: "Ver downloads/SHA256SUMS.txt",
    };
    const isRuntime = app.pkg === "leora-runtime";
    const cmd = isRuntime
      ? `sudo apt update && sudo apt install -y leora-runtime`
      : `sudo apt update && sudo apt install -y ${app.pkg}`;
    const dlUrl = meta.github_release_url || `${RELEASES_BASE}/${meta.filename}`;
    const rtUrl = (pkgManifest["leora-runtime"] && pkgManifest["leora-runtime"].github_release_url) || `${RELEASES_BASE}/leora-runtime_1.0.0_all.deb`;

    $("#m-icon").src = app.icon;
    $("#m-title").textContent = app.name;
    $("#m-sub").textContent = `${meta.filename} · ${meta.size_kb} KB · Debian / Ubuntu / Linux Mint`;
    $("#m-desc").textContent = app[`short_${curLang}`] || app.short_es;
    $("#m-bullets").innerHTML = app.highlights.map((h) => `<li>${h}</li>`).join("");
    $("#m-cmd").textContent = cmd;
    $("#m-sha").textContent = `SHA-256: ${meta.sha256}`;
    $("#m-dl").href = dlUrl;
    $("#m-dl").setAttribute("download", meta.filename);
    const rtBtn = $("#m-dl-rt");
    rtBtn.href = rtUrl;
    rtBtn.style.display = isRuntime ? "none" : "inline-flex";

    const cpBtn = $("#m-copy");
    cpBtn.textContent = t("copy_cmd");
    cpBtn.onclick = () => copyText(cmd, cpBtn);
    modal.classList.add("open");
  }

  function copyText(txt, btn) {
    if (navigator.clipboard) {
      navigator.clipboard.writeText(txt).catch(() => {});
    }
    const prev = btn.textContent;
    btn.textContent = t("copied");
    setTimeout(() => (btn.textContent = prev), 1600);
  }

  function renderProfile(key) {
    const prof = window.LEORA_PROFILES[key] || window.LEORA_PROFILES.standard;
    $$(".hw-btn").forEach((b) => b.classList.toggle("active", b.dataset.profile === key));
    $("#hw-name").textContent = prof.name;
    $("#hw-ram").textContent = `${prof.ram} · ${prof.disk}`;
    $("#hw-desc").textContent = prof.desc;
  }

  function applyReleaseConfig() {
    $("#iso-name").textContent = `${releaseCfg.os_name} (${releaseCfg.version})`;
    $("#iso-meta").textContent = `${releaseCfg.iso_filename} · ${releaseCfg.arch} · ${releaseCfg.iso_size_label}`;
    const link = $("#iso-drive-btn");
    const heroBtn = $("#hero-iso-btn");
    if (releaseCfg.iso_ready && releaseCfg.iso_google_drive_url) {
      $("#iso-sha").textContent = `SHA-256: ${releaseCfg.iso_sha256}`;
      link.href = releaseCfg.iso_google_drive_url;
      link.target = "_blank";
      link.textContent = t("iso_btn");
      heroBtn.href = "#iso";
    } else {
      $("#iso-sha").textContent = "Estado: compilando nueva ISO con las últimas mejoras de LeoraApps · Disponible muy pronto en Google Drive";
      link.href = "#apps";
      link.removeAttribute("target");
      link.textContent = "ISO en compilación · Ver Apps (.deb) ahora ↓";
      heroBtn.href = "#iso";
    }
    const aptCmd = $("#apt-cmd");
    if (aptCmd && window.location.protocol.startsWith("http") && !window.location.hostname.startsWith("127.")) {
      const base = window.location.href.replace(/\/(?:index\.html)?(?:[?#].*)?$/, "");
      aptCmd.textContent = `curl -fsSL ${base}/apt/setup-leora-apt.sh | sudo bash -s -- ${base}/apt`;
    }
  }

  async function hydrateData() {
    try {
      const r1 = await fetch("downloads/manifest.json");
      if (r1.ok) {
        const m = await r1.json();
        (m.packages || []).forEach((p) => (pkgManifest[p.pkg] = p));
      }
    } catch (_) {}
    for (const url of ["release-links.json", "../config/release-links.json"]) {
      try {
        const r2 = await fetch(url);
        if (r2.ok) {
          releaseCfg = Object.assign(releaseCfg, await r2.json());
          break;
        }
      } catch (_) {}
    }
    applyReleaseConfig();
    renderApps();
  }

  document.addEventListener("DOMContentLoaded", () => {
    $$(".lang-pill").forEach((btn) =>
      btn.addEventListener("click", () => {
        curLang = btn.dataset.lang;
        applyI18n();
      })
    );
    $$(".filter-pill").forEach((btn) =>
      btn.addEventListener("click", () => {
        curCat = btn.dataset.cat;
        $$(".filter-pill").forEach((b) => b.classList.toggle("active", b === btn));
        renderApps();
      })
    );
    $$(".hw-btn").forEach((btn) => btn.addEventListener("click", () => renderProfile(btn.dataset.profile)));

    $("#theme-toggle").addEventListener("click", () => {
      const html = document.documentElement;
      const next = html.getAttribute("data-theme") === "light" ? "dark" : "light";
      html.setAttribute("data-theme", next);
      $("#theme-toggle").textContent = next === "light" ? "☾" : "☀";
    });

    $("#modal-close").addEventListener("click", () => $("#app-modal").classList.remove("open"));
    $("#app-modal").addEventListener("click", (e) => {
      if (e.target.id === "app-modal") $("#app-modal").classList.remove("open");
    });
    $("#iso-copy-sha").addEventListener("click", (e) => copyText(releaseCfg.iso_sha256, e.currentTarget));
    const aptCopy = $("#apt-copy-btn");
    if (aptCopy) {
      aptCopy.addEventListener("click", (e) => {
        const txt = ($("#apt-cmd") && $("#apt-cmd").textContent) || "";
        copyText(txt, e.currentTarget);
      });
    }

    applyI18n();
    renderProfile("standard");
    applyReleaseConfig();
    hydrateData();
  });
})();
