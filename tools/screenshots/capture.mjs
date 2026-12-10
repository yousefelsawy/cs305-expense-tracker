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

// Anything the browser complains about is part of the audit: a chart library
// warning or a hydration mismatch must not pass silently.
const consoleProblems = [];
page.on("console", (message) => {
  if (message.type() === "error") consoleProblems.push(message.text());
});
page.on("pageerror", (error) => consoleProblems.push(`pageerror: ${error.message}`));

async function shot(name, { fullPage = true } = {}) {
  // Park the cursor off-canvas first, otherwise a hover tooltip is baked into
  // the picture (Recharts keeps showing it while the pointer rests on a bar).
  await page.mouse.move(4, 4);
  await page.waitForTimeout(150);
  const path = resolve(OUT_DIR, `${name}.png`);
  // Dialogs are `position: fixed`: a full-page capture would stretch the
  // overlay only over the first viewport and show the page below it.
  await page.screenshot({ path, fullPage });
  console.log(`  ${name.padEnd(15)} -> docs/screenshots/${name}.png (${Math.round(statSync(path).size / 1024)} KB)`);
}

/** Navigate, then let React finish hydrating before anybody types. */
async function hardGoto(path) {
  await page.goto(`${BASE_URL}${path}`, { waitUntil: "domcontentloaded" });
  await page.waitForLoadState("load");
  await page.waitForTimeout(400);
}

async function signIn() {
  await hardGoto("/login");
  const form = page.locator('input[name="username"]');

  // Visiting /login while already signed in redirects to /dashboard (correct
  // app behaviour), so a previous target may have left us authenticated.
  if (await form.isVisible().catch(() => false)) {
    await form.fill(USERNAME);
    await page.fill('input[name="password"]', PASSWORD);
    await Promise.all([
      page.waitForURL("**/dashboard", { timeout: 20000 }),
      page.click('button[type="submit"]'),
    ]);
  } else {
    await page.waitForURL("**/dashboard", { timeout: 20000 });
  }

  // The dashboard fetches /api/summary/ after the redirect; wait for a real
  // number before taking the picture, otherwise we photograph a skeleton.
  await page.getByText("Spent this month").waitFor({ timeout: 20000 });
  await page.waitForTimeout(250);
}

try {
  for (const target of wanted) {
    if (target === "login") {
      await hardGoto("/login");
      await page.getByRole("heading", { name: "Welcome back" }).waitFor();
      await shot("login");
    } else if (target === "register") {
      await hardGoto("/register");
      await page.getByRole("heading", { name: "Create your account" }).waitFor();
      await shot("register");
    } else if (target === "dashboard") {
      await signIn();
      await shot("dashboard");
    } else if (target === "dashboard-empty") {
      // Six months back is before the seeded data, so this exercises the
      // "nothing recorded" branch (and the chart-less layout).
      await signIn();
      for (let step = 0; step < 6; step += 1) {
        await page.getByLabel("Previous month").click();
      }
      await page.getByText("Nothing recorded").waitFor({ timeout: 20000 });
      await shot("dashboard-empty");
    } else if (target === "expenses") {
      await signIn();
      await page.goto(`${BASE_URL}/expenses`, { waitUntil: "domcontentloaded" });
      await page.waitForLoadState("load");
      await page.waitForTimeout(600);
      await page.getByRole("table").waitFor({ timeout: 20000 });
      await shot("expenses");
    } else if (target === "expenses-form") {
      await signIn();
      await page.goto(`${BASE_URL}/expenses`, { waitUntil: "domcontentloaded" });
      await page.waitForLoadState("load");
      await page.waitForTimeout(600);
      await page.getByRole("button", { name: /Add expense/ }).first().click();
      await page.getByRole("dialog").waitFor({ timeout: 20000 });
      await page.waitForTimeout(200);
      await shot("expenses-form", { fullPage: false });
    } else if (target === "categories") {
      await signIn();
      await page.goto(`${BASE_URL}/categories`, { waitUntil: "domcontentloaded" });
      await page.waitForLoadState("load");
      await page.getByRole("listitem").first().waitFor({ timeout: 20000 });
      await page.waitForTimeout(200);
      await shot("categories");
    } else if (target === "categories-form") {
      await signIn();
      await page.goto(`${BASE_URL}/categories`, { waitUntil: "domcontentloaded" });
      await page.waitForLoadState("load");
      await page.getByRole("button", { name: /New category/ }).click();
      await page.getByRole("dialog").waitFor({ timeout: 20000 });
      await page.waitForTimeout(200);
      await shot("categories-form", { fullPage: false });
    } else {
      throw new Error(
        `Unknown target "${target}". Use: login, register, dashboard, dashboard-empty, expenses, expenses-form, categories, categories-form.`,
      );
    }
  }

  if (consoleProblems.length) {
    console.log("\nBrowser console errors:");
    for (const problem of consoleProblems) console.log(`  - ${problem}`);
    process.exitCode = 1;
  } else {
    console.log("\nNo browser console errors.");
  }
} catch (error) {
  console.error(`\nScreenshot failed: ${error.message}`);
  console.error("Is the app running on", BASE_URL, "and the Django API on port 8000?");
  process.exitCode = 1;
} finally {
  await browser.close();
}
