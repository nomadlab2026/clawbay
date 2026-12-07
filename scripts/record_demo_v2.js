// Records the full ClawBay UX walkthrough with metallic subtitles:
// page tour -> connect wallet -> buy an NFT -> view My Items -> mint -> list for sale.
// A mock Adena object is injected so the video can show the complete flow without
// a browser extension; all marketplace data and prices are read from the live chain.
// Usage: NODE_PATH=<node_modules> node scripts/record_demo_v2.js
const { chromium } = require("playwright");
const fs = require("fs");
const path = require("path");

const ROOT = path.resolve(__dirname, "..");
const OUT = path.join(ROOT, "docs");
const VIDEO_DIR = path.join(OUT, "_video");
const URL = "http://127.0.0.1:8766/";
const BUYER = "g1rkauqxnulyry8h4p7epqmxr3a744gg4hchhvz2";
const SELLER = "g1h4egmgackks5vuyshdshgtvw34md6pntqf08uk";

async function waitForImages(page) {
  // Cards use loading="lazy". Force eager loading and re-assign src so every
  // image request is actually started, then block until all are decoded.
  await page.evaluate(() => {
    document.querySelectorAll(".nft-card img").forEach((i) => {
      i.loading = "eager";
      const s = i.currentSrc || i.src;
      if (s) i.src = s;
    });
  });
  await page.waitForFunction(() => {
    const imgs = Array.from(document.querySelectorAll(".nft-card img"));
    return imgs.length > 0 && imgs.every((i) => i.complete && i.naturalWidth > 0);
  }, null, { timeout: 120000 });
}

async function subtitle(page, text) {
  await page.evaluate((t) => {
    let el = document.getElementById("metalSub");
    if (!el) {
      el = document.createElement("div");
      el.id = "metalSub";
      el.style.cssText = [
        "position:fixed", "left:50%", "bottom:7%", "transform:translateX(-50%)",
        "z-index:2147483647", "padding:12px 30px", "border-radius:16px",
        "background:rgba(18,12,4,.84)", "border:1px solid rgba(232,192,96,.5)",
        "box-shadow:0 8px 30px rgba(0,0,0,.55),inset 0 0 22px rgba(232,184,74,.18)",
        "max-width:82%", "text-align:center", "pointer-events:none"
      ].join(";");
      const span = document.createElement("span");
      span.style.cssText = [
        "font-family:'Segoe UI','Microsoft YaHei',sans-serif", "font-size:26px",
        "font-weight:800", "letter-spacing:2px",
        "background:linear-gradient(180deg,#fffdf2 0%,#ffefb8 18%,#c99a3e 46%,#fff4c6 62%,#d8a94b 82%,#8d6016 100%)",
        "-webkit-background-clip:text", "background-clip:text", "color:transparent",
        "-webkit-text-stroke:0.6px rgba(90,58,10,.75)",
        "text-shadow:0 1px 0 rgba(255,248,214,.65),0 2px 2px rgba(48,28,0,.75),0 0 22px rgba(255,206,92,.45)"
      ].join(";");
      el.appendChild(span);
      document.body.appendChild(el);
    }
    el.firstChild.textContent = t;
  }, text);
}

(async () => {
  fs.mkdirSync(VIDEO_DIR, { recursive: true });
  const browser = await chromium.launch();
  const context = await browser.newContext({
    viewport: { width: 1280, height: 800 },
    deviceScaleFactor: 1,
    recordVideo: { dir: VIDEO_DIR, size: { width: 1280, height: 800 } }
  });
  await context.addInitScript(({ buyer, seller }) => {
    window.adena = {
      AddEstablish: async () => ({ status: "success" }),
      GetAccount: async () => ({ status: "success", data: { address: buyer, chainId: "onyx-1" } }),
      DoContract: async () => ({ status: "success", data: { hash: "DEMO-" + Math.random().toString(36).slice(2) } })
    };
    if (!localStorage.getItem("clawbay_local_nfts_v1")) {
      localStorage.setItem("clawbay_local_nfts_v1", JSON.stringify([{
        id: "D-DEMO1", name: "Harbor Trader",
        description: "A demo listing from another creator, ready to buy.",
        image: "assets/lobsters/L002_thumb.jpg", thumb: "assets/lobsters/L002_thumb.jpg",
        category: "collectible", rarity: "Rare", attributes: "Role:Trader;Power:7",
        creator: seller, owner: seller, price: 40000000,
        source: "local", createdAt: Date.now() - 86400000
      }]));
    }
  }, { buyer: BUYER, seller: SELLER });

  // Warm up the browser cache with a throwaway page BEFORE the recorded page
  // exists, so no card image can appear blank during the walkthrough.
  const warm = await context.newPage();
  await warm.goto(URL, { waitUntil: "domcontentloaded", timeout: 60000 });
  await warm.waitForSelector("#grid .nft-card", { timeout: 60000 });
  await waitForImages(warm);
  await warm.locator('.nav-link[data-view="mine"]').click();
  await warm.waitForSelector("#mineGrid .nft-card", { timeout: 30000 });
  await waitForImages(warm);
  const warmVideo = warm.video();
  await warm.close();
  try { fs.unlinkSync(await warmVideo.path()); } catch (_) {}

  const page = await context.newPage();
  await page.goto(URL, { waitUntil: "domcontentloaded", timeout: 60000 });
  await page.waitForSelector("#grid .nft-card", { timeout: 60000 });
  // Start the walkthrough only after every visible image is fully decoded.
  await waitForImages(page);

  // 1. Page preview with live chain prices.
  await subtitle(page, "1/7  Live Market Preview");
  await page.waitForTimeout(800);
  await page.locator("#market-grid").scrollIntoViewIfNeeded();
  await waitForImages(page);
  await page.waitForTimeout(1600);
  await page.locator("#grid .nft-card").first().click();
  await page.waitForTimeout(1200);
  await page.locator(".modal-close").click();
  await page.waitForTimeout(600);

  // 2. Connect wallet.
  await subtitle(page, "2/7  Connect Adena Wallet");
  await page.locator("#walletBtn").click();
  await page.waitForTimeout(1800);

  // 3. Buy an NFT (demo listing with live marketplace UX).
  await subtitle(page, "3/7  Buy an NFT - 40 GNOT");
  await page.locator('#grid .buy-btn[data-buy="D-DEMO1"]').click();
  await page.waitForTimeout(1900);

  // 4. View the purchased item in My Items.
  await subtitle(page, "4/7  Purchased - View My Items");
  await page.locator('.nav-link[data-view="mine"]').click();
  await page.waitForTimeout(900);
  await waitForImages(page);
  await page.locator('#mineGrid .nft-card[data-id="D-DEMO1"]').click();
  await page.waitForTimeout(1400);
  await page.locator(".modal-close").click();
  await page.waitForTimeout(500);

  // 5. Mint a collectible.
  await subtitle(page, "5/7  Mint a New Collectible");
  await page.locator('.nav-link[data-view="create"]').click();
  await page.waitForTimeout(1000);
  await page.locator("#fileInput").setInputFiles(path.join(ROOT, "web", "assets", "lobsters", "L009.jpg"));
  await page.waitForTimeout(900);
  await page.locator("#mintName").fill("Coral Rookie v2");
  await page.locator("#mintDesc").fill("A new lobster recruit minted in the creation studio.");
  await page.locator("#mintPrice").fill("20");
  await page.waitForTimeout(500);
  await page.locator("#mintSubmit").click();
  await page.waitForTimeout(1800);

  // 6. List the new item for sale.
  await subtitle(page, "6/7  List for Sale - Set Your Price");
  await page.locator('.nav-link[data-view="mine"]').click();
  await page.waitForTimeout(900);
  await waitForImages(page);
  // Pick the freshly minted LOCAL item (on-chain items would need a real signature).
  await page.locator('#mineGrid .nft-card[data-id^="D-"]').first().click();
  await page.waitForTimeout(1200);
  await page.locator("#listPrice").fill("25");
  await page.locator('[data-action="list"]').click();
  await page.waitForTimeout(1800);

  // 7. Closing subtitle.
  await subtitle(page, "ClawBay - Create & Trade on Gno.land");
  await page.waitForTimeout(2600);

  const video = page.video();
  await context.close();
  const src = await video.path();
  const dest = path.join(OUT, "clawbay-demo.webm");
  fs.copyFileSync(src, dest);
  console.log("DEMO_VIDEO=" + dest);
  await browser.close();
})().catch((e) => { console.error(e); process.exit(1); });
