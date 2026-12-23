/* ==========================================================================
   Halal Stocks — Frontend Interactivity (Theme, Live Autocomplete, API Stats, Trade Calc)
   ========================================================================== */

(function () {
  // 1) Theme Management (Light / Dark) + Sync Matplotlib Chart Theme
  const root = document.documentElement;
  const themeBtn = document.getElementById("themeToggle");

  function currentTheme() {
    return root.getAttribute("data-theme") === "dark" ? "dark" : "light";
  }

  function syncChartTheme() {
    const img = document.getElementById("chart");
    if (!img || !img.dataset.baseSrc) return;
    const sep = img.dataset.baseSrc.includes("?") ? "&" : "?";
    img.src = `${img.dataset.baseSrc}${sep}theme=${currentTheme()}&t=${Date.now()}`;
  }

  function applyTheme(theme) {
    root.setAttribute("data-theme", theme);
    try { localStorage.setItem("halal_theme", theme); } catch (_) {}
    if (themeBtn) {
      themeBtn.setAttribute("aria-label", theme === "dark" ? "تفعيل الوضع الفاتح" : "تفعيل الوضع الداكن");
      themeBtn.innerHTML = theme === "dark"
        ? '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="5"/><path d="M12 1v2M12 21v2M4.22 4.22l1.42 1.42M18.36 18.36l1.42 1.42M1 12h2M21 12h2M4.22 19.78l1.42-1.42M18.36 5.64l1.42-1.42"/></svg>'
        : '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M21 12.79A9 9 0 1 1 11.21 3 7 7 0 0 0 21 12.79z"/></svg>';
    }
    syncChartTheme();
  }

  const savedTheme = (() => {
    try { return localStorage.getItem("halal_theme"); } catch (_) { return null; }
  })();
  applyTheme(savedTheme || "light");

  if (themeBtn) {
    themeBtn.addEventListener("click", () => {
      applyTheme(currentTheme() === "dark" ? "light" : "dark");
    });
  }

  // 2) Flash Dismiss
  document.querySelectorAll(".flash-close").forEach((btn) => {
    btn.addEventListener("click", () => btn.closest(".flash")?.remove());
  });

  // 3) Live Search Autocomplete via /api/companies
  const searchInput = document.getElementById("symbolSearch");
  const acBox = document.getElementById("autocompleteBox");
  let acTimer = null;

  const STATUS_AR = {
    halal: "متوافق شرعيًا",
    haram: "غير متوافق",
    doubtful: "مشكوك فيه",
  };

  if (searchInput && acBox) {
    async function fetchSuggestions(query) {
      try {
        const res = await fetch(`/api/companies?q=${encodeURIComponent(query)}&limit=7`);
        if (!res.ok) return;
        const data = await res.json();
        if (!data.companies || data.companies.length === 0) {
          acBox.classList.remove("open");
          acBox.innerHTML = "";
          return;
        }
        acBox.innerHTML = data.companies.map((c) => `
          <a class="ac-item" href="/?symbol=${encodeURIComponent(c.symbol)}">
            <div class="ac-main">
              <span class="ac-sym">${c.symbol}</span>
              <div class="ac-names">
                <span class="ac-ar">${c.name_ar}</span>
                <span class="ac-en">${c.name} · ${c.market || c.sector_ar}</span>
              </div>
            </div>
            <span class="verdict-badge sm ${c.expected_status}">${STATUS_AR[c.expected_status] || c.expected_status}</span>
          </a>
        `).join("");
        acBox.classList.add("open");
      } catch (_) {
        acBox.classList.remove("open");
      }
    }

    searchInput.addEventListener("input", () => {
      const q = searchInput.value.trim();
      clearTimeout(acTimer);
      if (!q) {
        acBox.classList.remove("open");
        return;
      }
      acTimer = setTimeout(() => fetchSuggestions(q), 150);
    });

    searchInput.addEventListener("focus", () => {
      if (searchInput.value.trim().length > 0 && acBox.children.length > 0) {
        acBox.classList.add("open");
      }
    });

    document.addEventListener("click", (e) => {
      if (!e.target.closest(".search-wrap")) {
        acBox.classList.remove("open");
      }
    });
  }

  // 4) Live Chart Refresh & 5-Day Stats via /api/history/<symbol>
  const chartImg = document.getElementById("chart");
  if (chartImg && chartImg.dataset.symbol) {
    const symbol = chartImg.dataset.symbol;
    const stampEl = document.getElementById("stamp");
    const refreshBtn = document.getElementById("refreshChartBtn");

    async function loadHistoryStats() {
      try {
        const res = await fetch(`/api/history/${encodeURIComponent(symbol)}`);
        if (!res.ok) return;
        const data = await res.json();
        if (!data.ok) return;

        const highEl = document.getElementById("statHigh");
        const lowEl = document.getElementById("statLow");
        const openEl = document.getElementById("statOpen");
        const chgEl = document.getElementById("priceChangePill");

        if (highEl) highEl.textContent = Number(data.high).toLocaleString(undefined, { minimumFractionDigits: 2, maximumFractionDigits: 2 });
        if (lowEl) lowEl.textContent = Number(data.low).toLocaleString(undefined, { minimumFractionDigits: 2, maximumFractionDigits: 2 });
        if (openEl) openEl.textContent = Number(data.open).toLocaleString(undefined, { minimumFractionDigits: 2, maximumFractionDigits: 2 });
        if (chgEl) {
          const sign = data.change >= 0 ? "+" : "";
          chgEl.textContent = `${sign}${data.change.toFixed(2)} (${sign}${data.change_pct.toFixed(2)}%) · 5 أيام`;
          chgEl.classList.remove("up", "down");
          chgEl.classList.add(data.change >= 0 ? "up" : "down");
        }
      } catch (_) {}
    }

    function refreshAll() {
      syncChartTheme();
      loadHistoryStats();
      if (stampEl) stampEl.textContent = new Date().toLocaleTimeString("ar-EG");
    }

    loadHistoryStats();
    if (refreshBtn) refreshBtn.addEventListener("click", refreshAll);
    setInterval(refreshAll, 15000);
  }

  // 5) Trade Ticket Tabs + Live Order Total Calculator + Quick Presets
  const tradeTabs = document.querySelectorAll("[data-trade-tab]");
  tradeTabs.forEach((tab) => {
    tab.addEventListener("click", () => {
      const target = tab.dataset.tradeTab;
      tradeTabs.forEach((t) => {
        t.classList.remove("active-buy", "active-sell");
      });
      tab.classList.add(target === "buy" ? "active-buy" : "active-sell");
      document.querySelectorAll(".trade-panel").forEach((p) => {
        p.classList.toggle("active", p.id === `panel-${target}`);
      });
    });
  });

  document.querySelectorAll("[data-qty-input]").forEach((input) => {
    const price = parseFloat(input.dataset.price || "0");
    const outId = input.dataset.totalOut;
    const outEl = outId ? document.getElementById(outId) : null;

    function updateEstimate() {
      if (!outEl) return;
      const qty = parseFloat(input.value);
      if (!isNaN(qty) && qty > 0 && price > 0) {
        outEl.textContent = (qty * price).toLocaleString(undefined, {
          minimumFractionDigits: 2,
          maximumFractionDigits: 2,
        }) + "$";
      } else {
        outEl.textContent = "0.00$";
      }
    }

    input.addEventListener("input", updateEstimate);
    updateEstimate();
  });

  document.querySelectorAll("[data-preset-target]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const input = document.getElementById(btn.dataset.presetTarget);
      if (!input) return;
      const val = btn.dataset.presetValue;
      input.value = val;
      input.dispatchEvent(new Event("input", { bubbles: true }));
    });
  });

  // 6) Auth Page Tabs (Login / Register)
  const authTabs = document.querySelectorAll("[data-auth-tab]");
  authTabs.forEach((tab) => {
    tab.addEventListener("click", () => {
      const target = tab.dataset.authTab;
      authTabs.forEach((t) => t.classList.toggle("active", t === tab));
      document.querySelectorAll(".auth-panel").forEach((p) => {
        p.classList.toggle("active", p.id === `auth-${target}`);
      });
    });
  });

  // 7) Homepage Featured Companies Quick Status Filter
  const featBtns = document.querySelectorAll("[data-featured-filter]");
  const featCards = document.querySelectorAll("[data-featured-card]");
  featBtns.forEach((btn) => {
    btn.addEventListener("click", () => {
      const st = btn.dataset.featuredFilter;
      featBtns.forEach((b) => b.classList.toggle("active", b === btn));
      featCards.forEach((card) => {
        card.style.display = (st === "all" || card.dataset.status === st) ? "" : "none";
      });
    });
  });
})();
