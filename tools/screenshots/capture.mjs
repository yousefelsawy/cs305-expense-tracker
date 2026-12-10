/**
 * Headless screenshots of the running app.
 *
 *   node tools/screenshots/capture.mjs                 # login + dashboard
 *   node tools/screenshots/capture.mjs login dashboard # explicit targets
 *
 * Both servers must be running (Django :8000, Next :3000) and the demo data
 * seeded. Writes PNGs to docs/screenshots/, which are committed and used in
 * pull requests and the report.
 */
import { chromium } from "playwright";
import { mkdirSync, statSync } from "node:fs";
import { dirname, resolve } from "node:path";
import { fileURLToPath } from "node:url";

const ROOT = resolve(dirname(fileURLToPath(import.meta.url)), "../..");
const OUT_DIR = resolve(ROOT, "docs/screenshots");
const BASE_URL = process.env.APP_URL ?? "http://localhost:3000";
const USERNAME = process.env.DEMO_USER ?? "demo";
const PASSWORD = process.env.DEMO_PASS ?? "demo12345";

const wanted = process.argv.slice(2).length
  ? process.argv.slice(2)
  : ["login", "dashboard"];

mkdirSync(OUT_DIR, { recursive: true });

const browser = await chromium.launch();
const context = await browser.newContext({
  viewport: { width: 1280, height: 800 },
  deviceScaleFactor: 1,
});
const page = await context.newPage();

async function shot(name) {
  const path = resolve(OUT_DIR, `${name}.png`);
  await page.screenshot({ path, fullPage: true });
  console.log(`  ${name.padEnd(10)} -> docs/screenshots/${name}.png (${Math.round(statSync(path).size / 1024)} KB)`);
}

async function signIn() {
  await page.goto(`${BASE_URL}/login`, { waitUntil: "domcontentloaded" });
  await page.fill('input[name="username"]', USERNAME);
  await page.fill('input[name="password"]', PASSWORD);
  await Promise.all([
    page.waitForURL("**/dashboard", { timeout: 20000 }),
    page.click('button[type="submit"]'),
  ]);
  // The dashboard fetches /api/summary/ after the redirect; wait for a real
  // number before taking the picture, otherwise we photograph a skeleton.
  await page.getByText("Spent this month").waitFor({ timeout: 20000 });
  await page.waitForTimeout(250);
}

try {
  for (const target of wanted) {
    if (target === "login") {
      await page.goto(`${BASE_URL}/login`, { waitUntil: "domcontentloaded" });
      await page.getByRole("heading", { name: "Welcome back" }).waitFor();
      await shot("login");
    } else if (target === "register") {
      await page.goto(`${BASE_URL}/register`, { waitUntil: "domcontentloaded" });
      await page.getByRole("heading", { name: "Create your account" }).waitFor();
      await shot("register");
    } else if (target === "dashboard") {
      await signIn();
      await shot("dashboard");
    } else {
      throw new Error(
        `Unknown target "${target}". Use: login, register, dashboard.`,
      );
    }
  }
} catch (error) {
  console.error(`\nScreenshot failed: ${error.message}`);
  console.error("Is the app running on", BASE_URL, "and the Django API on port 8000?");
  process.exitCode = 1;
} finally {
  await browser.close();
}
