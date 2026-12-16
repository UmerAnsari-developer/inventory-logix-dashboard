/* =============================================================================
   InventoryLogix v3.0 — shared client scripts.
   Adds: theme persistence, toast helper, EOQ calculator (Chart.js + 3D surface).
   ============================================================================= */
(function () {
    'use strict';

    // ----- THEME (applied from settings/localStorage; sidebar toggle removed) -----
    document.addEventListener('DOMContentLoaded', () => {
        const saved = (() => { try { return localStorage.getItem('stockflow-theme'); } catch (e) { return null; } })();
        if (saved) document.documentElement.setAttribute('data-theme', saved);
    });

    // ----- TOAST -----
    function soundEnabled() {
        return !!(window.appSettings && window.appSettings.sound_alerts === 'on');
    }
    function playBeep(freq) {
        try {
            const Ctx = window.AudioContext || window.webkitAudioContext;
            if (!Ctx) return;
            const ctx = new Ctx();
            const osc = ctx.createOscillator();
            const gain = ctx.createGain();
            osc.type = 'sine';
            osc.frequency.value = freq || 880;
            gain.gain.setValueAtTime(0.001, ctx.currentTime);
            gain.gain.exponentialRampToValueAtTime(0.18, ctx.currentTime + 0.02);
            gain.gain.exponentialRampToValueAtTime(0.001, ctx.currentTime + 0.45);
            osc.connect(gain);
            gain.connect(ctx.destination);
            osc.start();
            osc.stop(ctx.currentTime + 0.5);
        } catch (e) {}
    }
    function showToast(message, type) {
        type = type || 'info';
        if (soundEnabled()) playBeep(type === 'error' ? 320 : 880);
        const region = document.getElementById('toastRegion');
        if (!region) return;
        const t = document.createElement('div');
        t.className = 'toast toast-' + type;
        t.setAttribute('role', 'status');
        t.textContent = message;
        region.appendChild(t);
        setTimeout(() => { t.classList.add('toast-out'); setTimeout(() => t.remove(), 320); }, 3200);
    }
    window.showToast = showToast;

    // ----- CSRF helper -----
    function csrfToken() {
        const meta = document.querySelector('meta[name="csrf-token"]');
        return meta ? meta.getAttribute('content') : '';
    }
    async function api(url, options) {
        options = options || {};
        options.headers = Object.assign({ 'Content-Type': 'application/json' }, options.headers || {});
        if (csrfToken()) options.headers['X-CSRFToken'] = csrfToken();
        const resp = await fetch(url, options);
        let data;
        try { data = await resp.json(); } catch (e) { data = { success: resp.ok, data: null }; }
        if (!resp.ok) {
            showToast((data && data.error && data.error.message) || ('Request failed (' + resp.status + ')'), 'error');
            throw new Error('API error');
        }
        return data;
    }
    window.StockflowAPI = { api, csrfToken };

    // ----- EOQ calculator -----
    function eoqCalc(d, s, h) { return Math.sqrt((2 * d * s) / h); }
    function initEOQ(cfg) {
        if (!cfg) return;

        const compute = () => {
            const d = parseFloat(cfg.demand?.value || 0);
            const s = parseFloat(cfg.ordering?.value || 0);
            const h = parseFloat(cfg.holding?.value || 0);
            const lead = parseFloat(cfg.lead?.value || 0);
            const safety = parseFloat(cfg.safety?.value || 0);

            // Update result elements safely
            const safeSet = (el, val) => { if (el) el.textContent = val; };

            if (!(d > 0 && s >= 0 && h > 0)) {
                safeSet(cfg.out.eoq, '—');
                safeSet(cfg.out.orders, '—');
                safeSet(cfg.out.rop, '—');
                safeSet(cfg.out.total, '—');
                return;
            }
            const eoq = eoqCalc(d, s, h);
            const orders = d / eoq;
            const daily = d / 365;
            const rop = daily * lead + safety;
            const total = (orders * s) + (eoq / 2) * h;
            safeSet(cfg.out.eoq, Math.round(eoq));
            safeSet(cfg.out.orders, orders.toFixed(1));
            safeSet(cfg.out.rop, Math.round(rop));
            safeSet(cfg.out.total, '₹ ' + total.toLocaleString('en-IN', {maximumFractionDigits: 0}));
        };

        // Event listeners
        [cfg.demand, cfg.ordering, cfg.holding, cfg.lead, cfg.safety].forEach(el => {
            if (el) el.addEventListener('input', compute);
        });

        // Initial compute
        compute();
    }
    window.StockflowEOQ = { init: initEOQ };

    // ----- Search quick navigation -----
    document.addEventListener('DOMContentLoaded', () => {
        const search = document.getElementById('searchInput');
        if (!search) return;
        search.addEventListener('keydown', (e) => {
            if (e.key === 'Enter') {
                window.location = '/inventory?search=' + encodeURIComponent(search.value);
            }
        });
    });
})();
