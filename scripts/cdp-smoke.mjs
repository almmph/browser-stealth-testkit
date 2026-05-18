import { createRequire } from "node:module";
import { pathToFileURL } from "node:url";

const requireFromCwd = createRequire(pathToFileURL(`${process.cwd()}/package.json`));
const { chromium } = requireFromCwd("playwright-core");

const cdpUrl = process.argv[2];
if (!cdpUrl) {
  console.error("Usage: node scripts/cdp-smoke.mjs <cdp-url>");
  process.exit(2);
}

const browser = await chromium.connectOverCDP(cdpUrl);
const page = await browser.newPage();
await page.goto("about:blank");

const signals = await page.evaluate(() => ({
  webdriver: navigator.webdriver,
  userAgent: navigator.userAgent,
  plugins: navigator.plugins.length,
  chromeType: typeof window.chrome,
}));

await browser.close();

const failures = [];
if (signals.webdriver) failures.push("navigator.webdriver is true");
if (signals.userAgent.includes("HeadlessChrome")) failures.push("userAgent contains HeadlessChrome");
if (signals.plugins < 1) failures.push("navigator.plugins is empty");
if (signals.chromeType !== "object") failures.push("window.chrome is not an object");

console.log(JSON.stringify({ signals, failures }, null, 2));
if (failures.length) process.exit(1);
