/* PhoneBox Mode for LeoraOS Companion — NOCA Gatekeeper (Permitir/No), Live PC/Aitana Monitor & Nightstand Clock */
(function () {
  "use strict";

  const $ = (s) => document.querySelector(s);
  const $$ = (s) => Array.from(document.querySelectorAll(s));
  let pollTimer = null;
  let clockTimer = null;

  function getCreds() {
    return {
      pc: (localStorage.getItem("leora_pc_url") || (window.location.port === "8770" ? window.location.origin : "")).replace(/\/$/, ""),
      token: localStorage.getItem("leora_pc_token") || "",
    };
  }

  function showToast(msg) {
    const el = $("#toast");
    if (!el) return;
    el.textContent = msg;
    el.classList.add("show");
    clearTimeout(showToast._t);
    showToast._t = setTimeout(() => el.classList.remove("show"), 2600);
  }

  async function pbApi(path, opts = {}) {
    const { pc, token } = getCreds();
    if (!pc) return null;
    const headers = Object.assign({ "X-Leora-Token": token }, opts.headers || {});
    try {
      const r = await fetch(`${pc}${path}`, Object.assign({}, opts, { headers }));
      return await r.json();
    } catch (_) {
      return null;
    }
  }

  function renderTelemetry(d) {
    if (!d || !d.ok) return;
    const ait = d.aitana || {};
    const ok = ait.status === "ok";
    const mEl = $("#pb-metrics");
    if (mEl) {
      mEl.innerHTML =
        `<div class="pb-stat"><span>Aitana</span><strong>${ok ? "🟢" : "🟡"} ${ait.mics || 0} mics</strong></div>` +
        `<div class="pb-stat"><span>CPU</span><strong>${d.cpu_temp_c || "--"} °C</strong></div>` +
        `<div class="pb-stat"><span>RAM</span><strong>${d.ram_pct || 0}%</strong></div>` +
        `<div class="pb-stat"><span>Carga</span><strong>${d.load_1m ?? 0}</strong></div>`;
    }

    const hEl = $("#pb-hung");
    if (hEl) {
      const hung = d.hung || [];
      hEl.innerHTML = hung.length
        ? hung.map((p) => `<div class="pb-alert">⚠ <strong>${p.name}</strong> (PID ${p.pid} · ${p.stat} · CPU ${p.cpu}%)</div>`).join("")
        : `<p class="pb-ok">✓ Todo fluido — ningún programa colgado ni saturando CPU.</p>`;
    }

    const aEl = $("#pb-approvals");
    const pending = d.approvals || [];
    const badge = $("#pb-clock-alert");
    if (badge) {
      badge.textContent = pending.length ? `🔔 ${pending.length} permiso(s) esperando aprobación` : "Aitana vigilando tu LeoraPC";
      badge.classList.toggle("warn", pending.length > 0);
    }
    if (aEl) {
      if (!pending.length) {
        aEl.innerHTML = `<p class="pb-ok">🛡 Sin acciones riesgosas pendientes. Cuando Aitana pida permiso aparecerá aquí.</p>`;
      } else {
        aEl.innerHTML = pending
          .map(
            (req) =>
              `<div class="pb-req">` +
              `<div class="pb-req-title">🔔 Aitana pide tu permiso</div>` +
              `<div class="pb-req-cmd">${req.command || req.action}</div>` +
              `<div class="row">` +
              `<button class="btn btn-deny" data-appr-id="${req.id}" data-allow="0">✕ No</button>` +
              `<button class="btn btn-allow" data-appr-id="${req.id}" data-allow="1">✓ Permitir</button>` +
              `</div></div>`
          )
          .join("");
        aEl.querySelectorAll("[data-appr-id]").forEach((btn) =>
          btn.addEventListener("click", async () => {
            const allow = btn.dataset.allow === "1";
            const res = await pbApi("/api/approval", {
              method: "POST",
              headers: { "Content-Type": "application/json" },
              body: JSON.stringify({ id: btn.dataset.apprId, allow }),
            });
            showToast(res && res.ok ? (allow ? "✓ Permiso concedido" : "✕ Acción bloqueada") : "No se pudo enviar decisión");
            refreshPhoneBox();
          })
        );
      }
    }
  }

  async function refreshPhoneBox() {
    const d = await pbApi("/api/phonebox");
    if (d) renderTelemetry(d);
  }

  function updateClock() {
    const now = new Date();
    const tEl = $("#pb-clock-time");
    const dEl = $("#pb-clock-date");
    if (tEl) tEl.textContent = now.toLocaleTimeString("es-ES", { hour: "2-digit", minute: "2-digit" });
    if (dEl) dEl.textContent = now.toLocaleDateString("es-ES", { weekday: "long", day: "numeric", month: "long" });
  }

  function toggleNightClock(show) {
    const ov = $("#pb-clock-overlay");
    if (!ov) return;
    ov.classList.toggle("open", show);
    if (show) {
      updateClock();
      clearInterval(clockTimer);
      clockTimer = setInterval(updateClock, 1000);
      if (document.documentElement.requestFullscreen) {
        document.documentElement.requestFullscreen().catch(() => {});
      }
    } else {
      clearInterval(clockTimer);
      if (document.fullscreenElement && document.exitFullscreen) {
        document.exitFullscreen().catch(() => {});
      }
    }
  }

  document.addEventListener("DOMContentLoaded", () => {
    $$("[data-scene]").forEach((btn) =>
      btn.addEventListener("click", async () => {
        showToast(`Ejecutando ${btn.textContent.trim()}…`);
        const res = await pbApi("/api/scene", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ command: btn.dataset.scene }),
        });
        showToast(res && res.ok ? (res.message || "Listo") : (res && res.error) || "Conecta tu LeoraPC primero");
        if (btn.dataset.scene === "noche") toggleNightClock(true);
        refreshPhoneBox();
      })
    );

    const openClk = $("#btn-night-clock");
    const closeClk = $("#btn-exit-clock");
    if (openClk) openClk.addEventListener("click", () => toggleNightClock(true));
    if (closeClk) closeClk.addEventListener("click", () => toggleNightClock(false));

    refreshPhoneBox();
    pollTimer = setInterval(refreshPhoneBox, 4000);
  });
})();
