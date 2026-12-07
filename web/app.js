/* ClawBay frontend: chain reads via Gno RPC qeval, writes via Adena. */
(function () {
  "use strict";

  const CFG = window.CLAWBAY_CONFIG;
  const SEED = window.CLAWBAY_SEED || [];
  const LS_KEY = "clawbay_local_nfts_v1";

  const state = {
    view: "market",
    filter: "all",
    sort: "latest",
    search: "",
    account: null,
    chainItems: [],
    localItems: [],
    trades: 0,
    uploadDataUrl: null,
    detail: null,
    lastHash: ""
  };

  const $ = (sel) => document.querySelector(sel);
  const $$ = (sel) => Array.from(document.querySelectorAll(sel));

  /* ---------- helpers ---------- */

  function esc(s) {
    return String(s == null ? "" : s)
      .replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;").replace(/'/g, "&#39;");
  }

  function shortAddr(addr) {
    if (!addr) return "—";
    return addr.length > 16 ? addr.slice(0, 8) + "…" + addr.slice(-5) : addr;
  }

  function priceGNOT(ugnot) {
    const n = Number(ugnot || 0);
    if (!n) return "Not listed";
    return (n / 1_000_000).toLocaleString("en-US", { maximumFractionDigits: 3 }) + " GNOT";
  }

  const CATEGORY_LABELS = {
    "lobster": "Lobster Empire",
    "game-item": "Game Item",
    "collectible": "Collectible",
    "art": "Art",
    "avatar": "Avatar"
  };
  function categoryLabel(category) {
    if (CATEGORY_LABELS[category]) return CATEGORY_LABELS[category];
    return String(category || "Collectible").replace(/(^|-)\w/g, (c) => c.toUpperCase());
  }

  function toast(msg, type) {
    const el = $("#toast");
    el.textContent = msg;
    el.className = "toast" + (type ? " " + type : "");
    el.hidden = false;
    clearTimeout(toast.timer);
    toast.timer = setTimeout(() => { el.hidden = true; }, 3800);
  }

  function toBase64(str) {
    const bytes = new TextEncoder().encode(str);
    let bin = "";
    bytes.forEach((b) => { bin += String.fromCharCode(b); });
    return btoa(bin);
  }

  async function qeval(expr) {
    const url = CFG.RPC + "/abci_query?path=vm%2Fqeval&data=" +
      encodeURIComponent(toBase64(expr));
    const res = await fetch(url, { cache: "no-store" });
    if (!res.ok) throw new Error("RPC request failed " + res.status);
    const json = await res.json();
    const response = json.result && json.result.response;
    const base = (response && (response.ResponseBase || response)) || {};
    if (base.Error) throw new Error("Chain query failed");
    if (!base.Data) throw new Error("Empty chain response");
    const bytes = Uint8Array.from(atob(base.Data), (c) => c.charCodeAt(0));
    return new TextDecoder("utf-8").decode(bytes);
  }

  function parseQeval(raw) {
    let m = String(raw).match(/^\((\d+)\s+int\)$/);
    if (m) return Number(m[1]);
    m = String(raw).match(/^\("([\s\S]*)"\s+string\)$/);
    if (m) {
      try { return JSON.parse('"' + m[1] + '"'); }
      catch (e) { return m[1]; }
    }
    m = String(raw).match(/^\(([\s\S]+)\)$/);
    return m ? m[1] : raw;
  }

  function resolveImage(uri) {
    if (!uri) return "assets/lobsters/L001_thumb.jpg";
    // On-chain tokens store an absolute URL on the old preview host
    // (clawbay-market.app.workbuddy.host). That host is not reachable from
    // every browser, so always serve the artwork from this site's own copies.
    // Match just the "assets/lobsters/Lxxx.jpg" part and drop any query string.
    var m = String(uri).match(/(assets\/lobsters\/[A-Za-z0-9_]+\.(?:jpg|jpeg|png|webp))/i);
    if (m) return m[1];
    if (uri.indexOf("https://nomadlab.site/market/") === 0) return uri.slice("https://nomadlab.site/market/".length);
    if (uri.indexOf("http://nomadlab.site/market/") === 0) return uri.slice("http://nomadlab.site/market/".length);
    return uri;
  }

  function saveLocal() {
    localStorage.setItem(LS_KEY, JSON.stringify(state.localItems));
  }

  function loadLocal() {
    try {
      state.localItems = JSON.parse(localStorage.getItem(LS_KEY) || "[]");
    } catch (e) {
      state.localItems = [];
    }
  }

  function allItems() {
    // Open marketplace: show every on-chain item minted by any creator
    // (the GRC721 realm uses IDs 1-52), plus demo seeds and locally
    // minted items. Nothing is filtered by ID.
    const chain = state.chainItems.map((x) => Object.assign({}, x, { source: "chain" }));
    const seed = SEED.map((x) => Object.assign({}, x, {
      source: "seed",
      owner: "",
      price: Number(x.price || 0),
      creator: x.creator || "ClawBay Studio",
      category: x.category || "lobster"
    }));
    // On-chain items with the same name replace curated demo seeds.
    const chainNames = new Set(chain.map((x) => x.name));
    const merged = chain.concat(seed.filter((x) => !chainNames.has(x.name)), state.localItems);
    return merged;
  }

  /* ---------- chain ---------- */

  async function loadChain(silent) {
    const badge = $("#dataBadge");
    try {
      const supply = parseQeval(await qeval(CFG.REALM + ".TotalSupply()"));
      const trades = parseQeval(await qeval(CFG.REALM + ".TradeCount()"));
      const piped = parseQeval(await qeval(CFG.REALM + ".GetAllPiped()"));
      state.trades = Number(trades) || 0;
      state.chainItems = String(piped || "").split(";").filter(Boolean).map((line) => {
        const f = line.split("|");
        return {
          id: f[0] || "",
          name: f[1] || "",
          description: f[2] || "",
          image: resolveImage(f[3]),
          category: f[4] || "lobster",
          rarity: f[5] || "Common",
          attributes: f[6] || "—",
          creator: f[7] || "",
          owner: f[8] || "",
          price: Number(f[9] || 0),
          createdAt: Number(f[10] || 0),
          source: "chain"
        };
      });
      badge.textContent = "● Live chain data · " + supply + " total items · " + state.chainItems.length + " listed here";
      badge.className = "data-badge live";
      updateStats();
      render();
      if (!silent) toast("Chain data synced", "success");
    } catch (e) {
      badge.textContent = "● Demo data (chain query unavailable)";
      badge.className = "data-badge demo";
      updateStats();
      render();
      if (!silent) toast("Chain query failed, switched to demo data", "error");
    }
  }

  async function callContract(func, args, send) {
    if (!state.account || !state.account.address) throw new Error("Please connect your Adena wallet");
    if (state.account.chainId && state.account.chainId !== CFG.CHAIN_ID) {
      throw new Error("Wallet network is " + state.account.chainId + ", please switch to " + CFG.CHAIN_ID);
    }
    if (!window.adena || !window.adena.DoContract) throw new Error("This Adena version does not support contract calls");
    const message = {
      type: "/vm.m_call",
      value: {
        caller: state.account.address,
        send: send || "",
        pkg_path: CFG.REALM,
        func: func,
        args: (args || []).map(String)
      }
    };
    const res = await window.adena.DoContract({ messages: [message] });
    if (!res || res.status !== "success") throw new Error((res && res.message) || "Transaction rejected or failed");
    return res;
  }

  function txHash(res) {
    if (!res || !res.data) return "";
    const d = res.data;
    if (typeof d === "string") return d;
    for (const key of ["hash", "txHash", "tx_hash"]) {
      if (d[key]) return d[key];
    }
    return "";
  }

  function txMessage(res, fallback) {
    const h = txHash(res);
    if (!h) return fallback;
    return fallback + ' <a href="' + CFG.EXPLORER + encodeURIComponent(h) + '" target="_blank" rel="noopener">View transaction ↗</a>';
  }

  function extractId(res) {
    const d = res && res.data;
    if (!d) return null;
    const candidates = [];
    if (typeof d === "string") candidates.push(d);
    if (typeof d === "object") {
      for (const k of ["data", "result", "return", "value", "response"]) {
        if (typeof d[k] === "string" || typeof d[k] === "number") candidates.push(String(d[k]));
      }
    }
    for (const s of candidates) {
      const m = s.match(/\((\d+)\s+string\)/) || s.match(/\b(\d+)\b/);
      if (m) return m[1];
    }
    return null;
  }

  /* ---------- wallet ---------- */

  async function connectWallet() {
    if (!window.adena) {
      toast("Adena wallet not detected, opening install page", "error");
      window.open(CFG.ADENA_URL, "_blank", "noopener,noreferrer");
      return;
    }
    try {
      if (window.adena.AddEstablish) await window.adena.AddEstablish("ClawBay");
      const res = await window.adena.GetAccount();
      if (!res || res.status !== "success" || !res.data || !res.data.address) {
        throw new Error((res && res.message) || "No wallet account found");
      }
      state.account = res.data;
      updateWalletUI();
      toast("Wallet connected: " + shortAddr(state.account.address), "success");
      render();
    } catch (e) {
      toast(e.message || "Failed to connect wallet", "error");
    }
  }

  const WALLET_ICON = '<img src="assets/adena-icon.svg" alt="" class="wallet-icon" /> ';
  function updateWalletUI() {
    const btn = $("#walletBtn");
    if (state.account && state.account.address) {
      btn.innerHTML = WALLET_ICON + esc(shortAddr(state.account.address));
      btn.classList.add("connected");
    } else {
      btn.innerHTML = WALLET_ICON + "Connect Adena";
      btn.classList.remove("connected");
    }
  }

  /* ---------- rendering ---------- */

  function updateStats() {
    $("#statSupply").textContent = allItems().length;
    $("#statChain").textContent = state.chainItems.length;
    $("#statTrades").textContent = state.trades;
  }

  function isMine(item) {
    if (!state.account || !state.account.address) return false;
    return item.owner === state.account.address;
  }

  function visibleItems() {
    let items = allItems();
    if (state.filter === "mine") {
      items = items.filter((x) => (x.source === "local") || isMine(x));
    } else if (state.filter !== "all") {
      items = items.filter((x) => x.category === state.filter);
    }
    const q = state.search.trim().toLowerCase();
    if (q) {
      items = items.filter((x) =>
        [x.name, x.description, x.rarity, x.attributes, x.category].join(" ").toLowerCase().indexOf(q) >= 0);
    }
    const rarityRank = { "Legendary": 4, "Epic": 3, "Rare": 2, "Common": 1 };
    items.sort((a, b) => {
      if (state.sort === "priceAsc") return (a.price || 0) - (b.price || 0);
      if (state.sort === "priceDesc") return (b.price || 0) - (a.price || 0);
      if (state.sort === "rarity") return (rarityRank[b.rarity] || 0) - (rarityRank[a.rarity] || 0);
      return (Number(b.createdAt) || 0) - (Number(a.createdAt) || 0);
    });
    return items;
  }

  function cardHTML(item) {
    const badge = item.source === "chain" ? "⛓️ On-chain" :
      item.source === "local" ? "💾 Local" : "🎨 Featured";
    const badgeClass = item.source === "chain" ? "onchain" : "local";
    const price = Number(item.price || 0);
    const action = price > 0 && !isMine(item)
      ? '<button class="buy-btn" data-buy="' + esc(item.id) + '">Buy now</button>'
      : '<span class="sub">' + (isMine(item) ? "You own" : "Not listed") + '</span>';
    return '<article class="nft-card" data-id="' + esc(item.id) + '">' +
      '<div class="thumb"><img src="' + esc(item.thumb || item.image) + '" alt="' + esc(item.name) + '" loading="lazy" />' +
      '<span class="rarity-badge" data-r="' + esc(item.rarity) + '">' + esc(item.rarity) + '</span>' +
      '<span class="chain-badge ' + badgeClass + '">' + badge + '</span></div>' +
      '<div class="card-body"><h3>' + esc(item.name) + '</h3>' +
      '<div class="sub">' + esc(categoryLabel(item.category)) + ' · ' + esc(item.attributes || "—") + '</div>' +
      '<div class="price"><b>' + priceGNOT(price) + '</b>' + action + '</div></div></article>';
  }

  function render() {
    const items = visibleItems();
    $("#grid").innerHTML = items.map(cardHTML).join("");
    $("#emptyState").hidden = items.length > 0;

    let mine = allItems().filter((x) => x.source === "local" || isMine(x));
    $("#mineGrid").innerHTML = mine.length ? mine.map(cardHTML).join("") :
      '<div class="empty-state">No items yet. Create one! ✨</div>';
    updateStats();
  }

  function switchView(view) {
    state.view = view;
    $$(".view").forEach((v) => v.classList.toggle("active", v.id === "view-" + view));
    $$(".nav-link").forEach((b) => b.classList.toggle("active", b.dataset.view === view));
    if (location.hash !== "#/" + view) location.hash = "#/" + view;
    window.scrollTo({ top: 0, behavior: "smooth" });
  }

  /* ---------- detail modal ---------- */

  function openDetail(item) {
    state.detail = item;
    $("#detailImage").src = item.image;
    $("#detailRarity").textContent = item.rarity;
    $("#detailTitle").textContent = item.name;
    $("#detailDesc").textContent = item.description || "No description yet.";
    $("#detailId").textContent = "#" + item.id;
    $("#detailCategory").textContent = categoryLabel(item.category);
    $("#detailAttrs").textContent = item.attributes || "—";
    $("#detailOwner").textContent = shortAddr(item.owner);
    $("#detailPrice").textContent = priceGNOT(item.price);
    $("#txHint").innerHTML = item.source === "chain"
      ? "Contract: " + esc(CFG.REALM)
      : "Local demo item, saved in this browser.";

    const mine = isMine(item) || item.source === "local";
    const price = Number(item.price || 0);
    let html = "";
    if (price > 0 && !mine) {
      html += '<button class="btn btn-primary" data-action="buy">💳 Buy · ' + priceGNOT(price) + '</button>';
    }
    if (mine) {
      html += '<input id="listPrice" type="number" min="0.1" step="0.1" placeholder="Price GNOT" />';
      html += '<button class="btn btn-primary" data-action="list">🏷️ List / Update price</button>';
      if (price > 0) html += '<button class="btn btn-ghost" data-action="cancel">🚫 Cancel listing</button>';
      html += '<input id="transferTo" placeholder="g1… address" />';
      html += '<button class="btn btn-ghost" data-action="transfer">🔁 Transfer</button>';
    }
    if (!state.account || !state.account.address) {
      html += '<button class="btn btn-ghost" data-action="connect">' + WALLET_ICON + 'Connect wallet</button>';
    }
    $("#detailActions").innerHTML = html;
    $("#detailModal").hidden = false;
  }

  function closeDetail() {
    $("#detailModal").hidden = true;
    state.detail = null;
  }

  /* ---------- actions ---------- */

  async function doBuy(item) {
    const price = Number(item.price || 0);
    if (!price) return toast("This item is not listed", "error");
    if (!state.account || !state.account.address) return toast("Please connect your Adena wallet", "error");
    if (isMine(item)) return toast("You cannot buy your own item", "error");
    try {
      if (item.source === "local") {
        item.owner = state.account.address;
        item.price = 0;
        saveLocal();
        toast("Demo purchase successful! Item transferred to you", "success");
        closeDetail(); render(); return;
      }
      const res = await callContract("Buy", [item.id], price + "ugnot");
      toast("Purchase successful, transaction submitted", "success");
      $("#txHint").innerHTML = txMessage(res, "Transaction submitted, awaiting chain confirmation.");
      await loadChain(true);
      closeDetail();
    } catch (e) {
      toast(e.message || "Purchase failed", "error");
    }
  }

  async function doList(item) {
    const input = $("#listPrice");
    const value = Number(input && input.value);
    if (!(value > 0)) return toast("Please enter a valid price", "error");
    const ugnot = Math.round(value * 1_000_000);
    try {
      if (item.source === "local") {
        item.price = ugnot;
        saveLocal();
        toast("Demo listing successful", "success");
        closeDetail(); render(); return;
      }
      const res = await callContract("ListForSale", [item.id, String(ugnot)]);
      toast("Listed successfully", "success");
      $("#txHint").innerHTML = txMessage(res, "Listing transaction submitted.");
      await loadChain(true);
      closeDetail();
    } catch (e) {
      toast(e.message || "Listing failed", "error");
    }
  }

  async function doCancel(item) {
    try {
      if (item.source === "local") {
        item.price = 0;
        saveLocal();
        toast("Listing cancelled", "success");
        closeDetail(); render(); return;
      }
      const res = await callContract("CancelSale", [item.id]);
      toast("Listing cancelled", "success");
      $("#txHint").innerHTML = txMessage(res, "Cancellation transaction submitted.");
      await loadChain(true);
      closeDetail();
    } catch (e) {
      toast(e.message || "Cancellation failed", "error");
    }
  }

  async function doTransfer(item) {
    const input = $("#transferTo");
    const to = (input && input.value || "").trim();
    if (!/^g1[a-z0-9]{38,50}$/.test(to)) return toast("Please enter a valid Gno address (starts with g1)", "error");
    try {
      if (item.source === "local") {
        item.owner = to;
        item.price = 0;
        saveLocal();
        toast("Demo transfer successful", "success");
        closeDetail(); render(); return;
      }
      const res = await callContract("Transfer", [item.id, to]);
      toast("Transfer successful", "success");
      $("#txHint").innerHTML = txMessage(res, "Transfer transaction submitted.");
      await loadChain(true);
      closeDetail();
    } catch (e) {
      toast(e.message || "Transfer failed", "error");
    }
  }

  async function doMint(e) {
    e.preventDefault();
    const name = $("#mintName").value.trim();
    if (!name) return toast("Please enter an item name", "error");
    const demo = $("#demoMode").checked;
    const desc = $("#mintDesc").value.trim();
    const category = $("#mintCategory").value;
    const rarity = $("#mintRarity").value;
    const attrs = $("#mintAttrs").value.trim();
    const priceValue = Number($("#mintPrice").value || 0);
    const ugnot = priceValue > 0 ? Math.round(priceValue * 1_000_000) : 0;

    if (demo) {
      const id = "D-" + Date.now().toString(36).toUpperCase();
      const image = state.uploadDataUrl || SEED[0].thumb;
      state.localItems.unshift({
        id: id, name: name, description: desc,
        image: image, thumb: image, category: category, rarity: rarity,
        attributes: attrs, creator: state.account ? state.account.address : "Local creator",
        owner: state.account ? state.account.address : "Local creator",
        price: ugnot, source: "local", createdAt: Date.now()
      });
      saveLocal();
      toast("🎉 Minted! Item saved locally", "success");
      switchView("market");
      render();
      return;
    }

    const uri = $("#mintUri").value.trim();
    if (!/^(https?:\/\/|ipfs:\/\/)/i.test(uri)) {
      return toast("On-chain minting requires an https:// or ipfs:// image URL, or enable demo mode", "error");
    }
    if (!state.account) return toast("Please connect your Adena wallet", "error");
    try {
      const res = await callContract("Mint", [name, desc, uri, category, rarity, attrs || "none"]);
      const id = extractId(res);
      if (id && ugnot > 0) await callContract("ListForSale", [id, String(ugnot)]);
      toast("🎉 Minted! Transaction submitted", "success");
      await loadChain(true);
      switchView("market");
    } catch (e) {
      toast(e.message || "Minting failed", "error");
    }
  }

  /* ---------- events ---------- */

  function bindEvents() {
    $("#walletBtn").addEventListener("click", connectWallet);

    $$("[data-view]").forEach((btn) => {
      btn.addEventListener("click", (e) => { e.preventDefault(); switchView(btn.dataset.view); });
    });

    $("#filterChips").addEventListener("click", (e) => {
      const chip = e.target.closest(".chip");
      if (!chip) return;
      state.filter = chip.dataset.filter;
      $$(".chip").forEach((c) => c.classList.toggle("active", c === chip));
      render();
    });

    $("#searchInput").addEventListener("input", (e) => { state.search = e.target.value; render(); });
    $("#sortSelect").addEventListener("change", (e) => { state.sort = e.target.value; render(); });

    $("#grid").addEventListener("click", (e) => {
      const buy = e.target.closest("[data-buy]");
      const card = e.target.closest(".nft-card");
      if (!card) return;
      const item = allItems().find((x) => String(x.id) === String(card.dataset.id));
      if (!item) return;
      if (buy) { e.stopPropagation(); doBuy(item); return; }
      openDetail(item);
    });
    $("#mineGrid").addEventListener("click", (e) => {
      const card = e.target.closest(".nft-card");
      if (!card) return;
      const item = allItems().find((x) => String(x.id) === String(card.dataset.id));
      if (item) openDetail(item);
    });

    $("#detailModal").addEventListener("click", (e) => {
      if (e.target.hasAttribute("data-close")) { closeDetail(); return; }
      const btn = e.target.closest("[data-action]");
      if (!btn || !state.detail) return;
      const item = state.detail;
      const action = btn.dataset.action;
      if (action === "buy") doBuy(item);
      if (action === "list") doList(item);
      if (action === "cancel") doCancel(item);
      if (action === "transfer") doTransfer(item);
      if (action === "connect") connectWallet();
    });
    document.addEventListener("keydown", (e) => { if (e.key === "Escape") closeDetail(); });

    // Upload
    const zone = $("#uploadZone");
    const fileInput = $("#fileInput");
    zone.addEventListener("click", (e) => {
      if (e.target !== zone && !e.target.closest(".upload-placeholder")) return;
      fileInput.click();
    });
    zone.addEventListener("dragover", (e) => { e.preventDefault(); zone.style.borderColor = CFG ? "#ff6f5e" : ""; });
    zone.addEventListener("dragleave", () => { zone.style.borderColor = ""; });
    zone.addEventListener("drop", (e) => {
      e.preventDefault(); zone.style.borderColor = "";
      if (e.dataTransfer.files && e.dataTransfer.files[0]) handleFile(e.dataTransfer.files[0]);
    });
    fileInput.addEventListener("change", () => {
      if (fileInput.files && fileInput.files[0]) handleFile(fileInput.files[0]);
    });

    $("#mintForm").addEventListener("submit", doMint);
    $("#demoMode").addEventListener("change", (e) => {
      $("#ipfsHint").textContent = e.target.checked
        ? "💡 Demo mode: images stay in your browser. No wallet needed."
        : "💡 On-chain mode: connect Adena and provide an https:// or ipfs:// image URL.";
    });

    if (window.adena && window.adena.On) {
      try {
        window.adena.On("changedAccount", async () => {
          const res = await window.adena.GetAccount();
          if (res && res.status === "success" && res.data) {
            state.account = res.data;
            updateWalletUI(); render();
          }
        });
      } catch (e) { /* ignore wallet listener errors */ }
    }

    window.addEventListener("hashchange", () => {
      const view = location.hash.replace(/^#\/?/, "") || "market";
      if (["market", "create", "mine", "about"].indexOf(view) >= 0) switchView(view);
    });
  }

  function handleFile(file) {
    if (file.type.indexOf("image/") !== 0) return toast("Please select an image file", "error");
    const reader = new FileReader();
    reader.onload = () => {
      state.uploadDataUrl = reader.result;
      $("#uploadPreview").src = reader.result;
      $("#uploadPreview").hidden = false;
      $("#uploadPlaceholder").hidden = true;
      if (!$("#mintName").value.trim()) {
        $("#mintName").value = file.name.replace(/\.[^.]+$/, "").slice(0, 40);
      }
      toast("Image loaded for preview", "success");
    };
    reader.readAsDataURL(file);
  }

  /* ---------- init ---------- */

  async function init() {
    loadLocal();
    bindEvents();
    $("#realmLink").href = CFG.WEB + "/r/" + CFG.REALM;
    const view = location.hash.replace(/^#\/?/, "") || "market";
    switchView(["market", "create", "mine", "about"].indexOf(view) >= 0 ? view : "market");
    if (window.adena && window.adena.GetAccount) {
      try {
        const res = await window.adena.GetAccount();
        if (res && res.status === "success" && res.data && res.data.address) {
          state.account = res.data;
          updateWalletUI();
        }
      } catch (e) { /* not connected yet */ }
    }
    await loadChain(true);
  }

  init();
})();
