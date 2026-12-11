// Print docs/presentation-live.html to a 16:9 PDF, one page per slide.
//
//   node tools/screenshots/deck_to_pdf.mjs
//
// Lives beside capture.mjs so that `playwright` resolves from this folder's
// node_modules.
import { chromium } from "playwright";
import { fileURLToPath } from "node:url";
import path from "node:path";

const here = path.dirname(fileURLToPath(import.meta.url));
const root = path.resolve(here, "..", "..");
const source = path.join(root, "docs", "presentation-live.html");
const target = path.join(root, "docs", "presentation-live.pdf");

const browser = await chromium.launch();
const page = await browser.newPage({
  viewport: { width: 1280, height: 720 },
  deviceScaleFactor: 2,
});

await page.goto("file:///" + source.replace(/\\/g, "/"), { waitUntil: "networkidle" });
await page.emulateMedia({ media: "print" });
await page.pdf({
  path: target,
  width: "1280px",
  height: "720px",
  printBackground: true,
  margin: { top: 0, right: 0, bottom: 0, left: 0 },
});

const slides = await page.locator("section.slide").count();
await browser.close();
console.log(`printed ${slides} slides -> ${path.relative(root, target)}`);
