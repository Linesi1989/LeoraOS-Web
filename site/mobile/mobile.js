/* LeoraOS Companion — Android & Tablet Continuity Controller */
(function () {
  "use strict";

  const $ = (s) => document.querySelector(s);
  const $$ = (s) => Array.from(document.querySelectorAll(s));
  let deferredPrompt = null;

  const state = {
    pc: localStorage.getItem("leora_pc_url") || "",
    token: localStorage.getItem("leora_pc_token") || "",
  };

  function toast(msg) {
    const el = $("#toast");
    el.textContent = msg;
    el.classList.add("show");
    clearTimeout(toast._t);
    toast._t = setTimeout(() => el.classList.remove("show"), 2600);
  }

  function applyQueryPairing() {
    const p = new URLSearchParams(window.location.search);
    if (p.get("pc")) {
      state.pc = p.get("pc").replace(/\/$/, "");
      localStorage.setItem("leora_pc_url", state.pc);
    } else if (!state.pc && window.location.port === "8770") {
      state.pc = window.location.origin;
    }
    if (p.get("token")) {
      state.token = p.get("token");
      localStorage.setItem("leora_pc_token", state.token);
    }
    $("#inp-pc").value = state.pc;
    $("#inp-token").value = state.token;
  }

  async function api(path, opts = {}) {
    if (!state.pc) {
      toast("Conecta primero tu LeoraPC en la pestaña Ajustes");
      return null;
    }
    const headers = Object.assign({ "X-Leora-Token": state.token }, opts.headers || {});
    try {
      const r = await fetch(`${state.pc}${path}`, Object.assign({}, opts, { headers }));
      return await r.json();
    } catch (_) {
      toast("No se pudo conectar con tu LeoraPC (¿mismo Wi-Fi?)");
      return null;
    }
  }

  async function checkPC() {
    const chip = $("#pc-chip");
    if (!state.pc) {
      chip.classList.remove("online");
      chip.textContent = "Sin emparejar";
      return;
    }
    try {
      const r = await fetch(`${state.pc}/api/status`);
      const d = await r.json();
      if (d && d.ok) {
        chip.classList.add("online");
        chip.textContent = `● ${d.host || "LeoraPC"}`;
        $("#pc-info").textContent = `Conectado a ${d.host} (${d.lan_ip}:${d.port}) · ${d.os}`;
        return;
      }
    } catch (_) {}
    chip.classList.remove("online");
    chip.textContent = "PC desconectado";
  }

  function switchTab(id) {
    $$(".tab-panel").forEach((p) => p.classList.toggle("active", p.id === `tab-${id}`));
    $$(".nav-btn").forEach((b) => b.classList.toggle("active", b.dataset.tab === id));
  }

  document.addEventListener("DOMContentLoaded", () => {
    const savedTheme = localStorage.getItem("leora_mobile_theme");
    const initTheme = savedTheme || (window.matchMedia && window.matchMedia("(prefers-color-scheme: light)").matches ? "light" : "dark");
    const applyTheme = (mode) => {
      document.documentElement.setAttribute("data-theme", mode);
      const tb = $("#btn-theme");
      if (tb) tb.textContent = mode === "light" ? "☾" : "☀";
      localStorage.setItem("leora_mobile_theme", mode);
    };
    applyTheme(initTheme);
    const tb = $("#btn-theme");
    if (tb) tb.addEventListener("click", () => applyTheme(document.documentElement.getAttribute("data-theme") === "light" ? "dark" : "light"));

    applyQueryPairing();
    checkPC();
    const initHash = (window.location.hash || "").replace("#", "");
    if (["eco", "phonebox", "theme", "apps", "pair"].includes(initHash)) {
      switchTab(initHash);
    }

    if ("serviceWorker" in navigator) {
      navigator.serviceWorker.register("./sw.js").catch(() => {});
    }

    window.addEventListener("beforeinstallprompt", (ev) => {
      ev.preventDefault();
      deferredPrompt = ev;
      $("#btn-install-pwa").style.display = "inline-flex";
    });

    $("#btn-install-pwa").addEventListener("click", async () => {
      if (deferredPrompt) {
        deferredPrompt.prompt();
        await deferredPrompt.userChoice;
        deferredPrompt = null;
      } else {
        toast("En tu navegador Android toca ⋮ → «Añadir a pantalla de inicio»");
      }
    });

    $$(".nav-btn").forEach((b) => b.addEventListener("click", () => switchTab(b.dataset.tab)));

    $$("[data-media]").forEach((b) =>
      b.addEventListener("click", async () => {
        const res = await api("/api/media", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ action: b.dataset.media }),
        });
        if (res && res.ok) toast(res.message || "Enviado al LeoraPC");
      })
    );

    $("#btn-clip-push").addEventListener("click", async () => {
      const txt = $("#clip-box").value;
      if (!txt) return toast("Escribe o pega texto primero");
      const res = await api("/api/clipboard", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ text: txt }),
      });
      if (res && res.ok) toast("Portapapeles enviado a tu LeoraPC");
    });

    $("#btn-clip-pull").addEventListener("click", async () => {
      const res = await api("/api/clipboard");
      if (res && res.ok) {
        $("#clip-box").value = res.text || "";
        if (navigator.clipboard && res.text) navigator.clipboard.writeText(res.text).catch(() => {});
        toast("Texto traído desde tu LeoraPC");
      }
    });

    $("#btn-handoff").addEventListener("click", async () => {
      const url = $("#handoff-url").value.trim();
      if (!url) return toast("Pega un enlace https:// para abrir en el PC");
      const res = await api("/api/open-url", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ url }),
      });
      if (res && res.ok) toast("Enlace abierto en tu LeoraPC");
    });

    $("#drop-file").addEventListener("change", async (e) => {
      const file = e.target.files && e.target.files[0];
      if (!file) return;
      const fd = new FormData();
      fd.append("file", file);
      toast(`Enviando ${file.name}…`);
      const res = await api("/api/drop", { method: "POST", body: fd });
      if (res && res.ok) toast(`✓ Guardado en LeoraDrop: ${res.filename}`);
      e.target.value = "";
    });

    $("#btn-save-pc").addEventListener("click", () => {
      state.pc = $("#inp-pc").value.trim().replace(/\/$/, "");
      state.token = $("#inp-token").value.trim();
      localStorage.setItem("leora_pc_url", state.pc);
      localStorage.setItem("leora_pc_token", state.token);
      toast("Conexión guardada");
      checkPC();
    });
  });
})();
