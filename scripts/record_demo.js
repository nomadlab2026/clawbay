// Records a short demo of the ClawBay marketplace with Playwright.
// Usage: NODE_PATH=<node_modules> node scripts/record_demo.js
const { chromium } = require("playwright");
const fs = require("fs");
const path = require("path");

const ROOT = path.resolve(__dirname, "..");
const OUT = path.join(ROOT, "docs");
const VIDEO_DIR = path.join(OUT, "_video");

(async () => {
  fs.mkdirSync(VIDEO_DIR, { recursive: true });
  const browser = await chromium.launch();
  const context = await browser.newContext({
    viewport: { width: 1280, height: 800 },
    deviceScaleFactor: 1,
    recordVideo: { dir: VIDEO_DIR, size: { width: 1280, height: 800 } }
  });
  const page = await context.newPage();

  await page.goto("http://127.0.0.1:8766/", { waitUntil: "networkidle" });
  await page.waitForTimeout(2500);

  // Browse the live market.
  await page.locator("#market-grid").scrollIntoViewIfNeeded();
  await page.waitForTimeout(1200);
  await page.locator(".nft-card").first().click();
  await page.waitForTimeout(1800);
  await page.locator(".modal-close").click();
  await page.waitForTimeout(600);

  // Filter game items.
  await page.locator('.chip[data-filter="game-item"]').click();
  await page.waitForTimeout(1400);
  await page.locator('.chip[data-filter="all"]').click();
  await page.waitForTimeout(800);

  // Create a demo NFT from an uploaded lobster image.
  await page.locator('.nav-link[data-view="create"]').click();
  await page.waitForTimeout(1200);
  await page.locator("#fileInput").setInputFiles(
    path.join(ROOT, "web", "assets", "lobsters", "L009.jpg")
  );
  await page.waitForTimeout(1000);
  await page.locator("#mintName").fill("Coral Rookie");
  await page.locator("#mintDesc").fill("A new lobster recruit minted live in the demo.");
  await page.locator("#mintPrice").fill("0.8");
  await page.waitForTimeout(600);
  await page.locator("#mintSubmit").click();
  await page.waitForTimeout(1500);

  // Show the freshly minted item in the market.
  await page.locator("#market-grid").scrollIntoViewIfNeeded();
  await page.waitForTimeout(1400);
  await page.locator(".nft-card").first().click();
  await page.waitForTimeout(1600);
  await page.locator(".modal-close").click();

  // About page with the on-chain link.
  await page.locator('.nav-link[data-view="about"]').click();
  await page.waitForTimeout(1200);

  const video = page.video();
  await context.close();
  const src = await video.path();
  const dest = path.join(OUT, "clawbay-demo.webm");
  fs.copyFileSync(src, dest);
  console.log("DEMO_VIDEO=" + dest);
  await browser.close();
})().catch((e) => { console.error(e); process.exit(1); });
