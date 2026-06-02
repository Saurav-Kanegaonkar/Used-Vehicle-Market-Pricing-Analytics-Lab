const path = require("path");
const { chromium } = require("../../Automotive-Revenue-Marketing-Intelligence-Lab/node_modules/playwright");

const baseUrl = process.argv[2] || "http://localhost:5187";
const outputDir = path.join(__dirname, "..", "docs", "images");

async function capture(page, tabName, fileName) {
  if (tabName) {
    await page.getByRole("button", { name: tabName, exact: true }).click();
  }
  await page.waitForTimeout(350);
  await page.screenshot({
    path: path.join(outputDir, fileName),
    fullPage: true,
  });
}

(async () => {
  const browser = await chromium.launch({ headless: true });
  const page = await browser.newPage({ viewport: { width: 1440, height: 1050 }, deviceScaleFactor: 1 });
  await page.goto(baseUrl, { waitUntil: "load" });
  await page.waitForSelector(".metric");
  await capture(page, null, "market-pulse.png");
  await capture(page, "Pricing review", "pricing-review.png");
  await capture(page, "Data quality", "data-quality-auction.png");
  await browser.close();
  console.log("Captured market-pulse.png, pricing-review.png, and data-quality-auction.png");
})();
