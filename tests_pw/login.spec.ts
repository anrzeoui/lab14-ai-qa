import { test, expect } from '@playwright/test';
import { pathToFileURL } from 'url';
import path from 'path';

// demo файлыг file:// URL болгоно (зам дахь зай, кирилл үсгийг зөв кодлоно)
const pageUrl = (name: string) => pathToFileURL(path.resolve(__dirname, '..', name)).href;

// Аль хуудсыг шалгахаа орчны хувьсагчаар сольно:
//   DEMO=demo-v2.html npx playwright test
const DEMO = process.env.DEMO ?? 'demo-v1.html';

test(`id локатор — ${DEMO}`, async ({ page }) => {
  await page.goto(pageUrl(DEMO));
  await page.locator('#loginBtn').click();
});

// Ажил 3: self-healing — AI (Claude Opus 5.5)-д demo-v2.html-ийн DOM-ыг өгч эвдэрсэн
// #loginBtn-ийн оронд санал болгуулсан локатор (prompts/ajil3.md). Энэ засвар нь
// зөвхөн v2-ын DOM-д зориулагдсан тул хуудсыг demo-v2.html гэж тогтмол заав.
test('self-healing локатор (AI санал) — demo-v2.html', async ({ page }) => {
  await page.goto(pageUrl('demo-v2.html'));
  await page.locator('form.auth-form button[type="submit"]').click();
});

// Ажил 3: 2 дахь AI (ChatGPT)-ийн self-healing санал (prompts/ajil3.md) — v2-д зориулсан.
//   npx playwright test -g ChatGPT
test('self-healing локатор (ChatGPT санал) — demo-v2.html', async ({ page }) => {
  await page.goto(pageUrl('demo-v2.html'));
  await page.getByRole('button', { name: 'Нэвтрэх', exact: true }).click();
});

// Ажил 3: семантик локатор — хэрэглэгчийн харж буй үүрэг + нэрээр хайна.
//   npx playwright test -g семантик                      (v1)
//   DEMO=demo-v2.html npx playwright test -g семантик    (v2)
test(`семантик локатор — ${DEMO}`, async ({ page }) => {
  await page.goto(pageUrl(DEMO));
  await page.getByRole('button', { name: 'Нэвтрэх' }).click();
});
