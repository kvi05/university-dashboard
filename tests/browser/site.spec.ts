import { test, expect, type Page } from '@playwright/test';
import { readFile } from 'node:fs/promises';
import { join } from 'node:path';
import { unzipSync } from 'fflate';

const group = 'group-ivtiibd-22-2025';
const plan = 'curriculum-ivt-ai-2024';
const material = 'material-aisd-blocks-6-12';
const folder = 'content/materials/subject-aisd/offering-aisd-gorshkov/' + material;
const subject = '[data-id="subject-aisd"]';

async function fits(page: Page) {
  await page.evaluate(() => document.fonts.ready);
  expect(await page.evaluate(() => document.documentElement.scrollWidth - innerWidth)).toBeLessThanOrEqual(1);
}

test.afterEach(async ({ page }) => {
  expect(await page.pageErrors()).toEqual([]);
});

test('поиск по сокращению и тексту через Pagefind, пустая выдача и избранное', async ({ page }) => {
  await page.goto('./');
  const search = page.locator('#query');
  const first = page.locator('.entry:visible').first();
  await search.fill('АиСД');
  await expect(first).toHaveAttribute('data-id', 'subject-aisd');
  await page.locator(subject + ' [data-save]').click();
  await search.fill('хеширование');
  await expect(page.locator('#entries')).not.toHaveAttribute('aria-busy', 'true');
  await expect(page.locator('#scope')).not.toContainText('недоступен');
  await expect(page.locator(subject)).toBeVisible();
  await search.fill('"qzxvjqzxvjk"');
  await expect(page.locator('#entries')).not.toHaveAttribute('aria-busy', 'true');
  await expect(page.locator('#empty')).toBeVisible();
  await page.goto('./?saved=1');
  await expect(page.locator('.entry:visible')).toHaveCount(1);
  await expect(first).toHaveAttribute('data-id', 'subject-aisd');
  await first.locator('[data-save]').click();
  await expect(page.locator('#empty')).toContainText('В избранном пока пусто');
  await fits(page);
});

test('выбор учебной группы и периода, смена семестра, возврат по URL', async ({ page }) => {
  await page.goto('./');
  await page.locator('[data-group-open]').click();
  await page.selectOption('#choose-group', group);
  await page.selectOption('#choose-period', '2025/2026-autumn');
  await page.locator('#group-form button[type=submit]').click();
  await expect(page.locator('#group-label')).toContainText('ИВТИИбд-22');
  const course = page.locator(subject);
  await expect(course).toContainText('3-й семестр · Экзамен');
  await expect(course).toContainText('Горшков');
  await fits(page);
  await page.locator('#filters').click();
  await page.selectOption('#criteria select[name=period]', '2024/2025-spring');
  await expect(course).toContainText('2-й семестр · Зачёт');
  await expect(course).not.toContainText('Горшков');
  await page.reload();
  await expect(course).toContainText('2-й семестр · Зачёт');
  await page.goto('card/' + group + '/');
  await page.locator('.term-links').getByText('5-й семестр', { exact: true }).click();
  await expect(page.locator('#criteria select[name=group]')).toHaveValue(group);
  await expect(page.locator('#criteria select[name=period]')).toHaveValue('2026/2027-autumn');
  await expect(course).toBeHidden();
  await expect(page.locator('.entry:visible').first()).toBeVisible();
});

test('план → предмет → проведение → материал, GitHub, ZIP и отдельный файл', async ({ page }) => {
  await page.goto('card/' + plan + '/');
  await fits(page);
  await page.locator('.terms a[aria-label="3-й семестр"]').click();
  await page.locator('.term:target a[href*="/subject-aisd/"]').click();
  await page.locator('.relation-group a[href*="/offering-aisd-gorshkov/"]').click();
  await expect(page.locator('.assignment').first()).toContainText('ИВТИИбд-22');
  await page.locator(`.relation-group a[href*="/${material}/"]`).click();
  await fits(page);
  const github = await page.getByRole('link', { name: 'Открыть на GitHub' }).getAttribute('href');
  expect(github).toBe(`https://github.com/${process.env.GITHUB_REPOSITORY || 'kvi05/university-dashboard'}/tree/main/${folder}/`);

  const zip = page.waitForEvent('download');
  await page.locator('.download-row a[download]').click();
  const archive = await zip;
  expect(archive.suggestedFilename()).toBe(material + '.zip');
  const files = unzipSync(await readFile(await archive.path()));
  const links = page.locator('#files a[download]');
  const names = await links.evaluateAll(nodes => nodes.map(a => decodeURIComponent((a as HTMLAnchorElement).pathname.split('/files/')[1])));
  expect(Object.keys(files).sort()).toEqual([...names].sort());
  for (const name of names) {
    expect(Buffer.from(files[name]).equals(await readFile(join(folder, 'files', name))), name).toBe(true);
  }
  const file = page.waitForEvent('download');
  await links.first().click();
  expect((await readFile(await (await file).path())).equals(files[names[0]])).toBe(true);
});

test('выборки по восьми периодам ИВТ содержат именно предметы соответствующих семестров', async ({ page }) => {
  await page.goto('card/' + plan + '/');
  const terms = await page.locator('.term[id^="planrev-ivt-ai-2024-r1-s"]').evaluateAll(sections =>
    sections.map(section => [...section.querySelectorAll<HTMLAnchorElement>('.discipline a:not(.unit)')]
      .map(link => link.pathname).sort()));
  const periods = [
    '2024/2025-autumn', '2024/2025-spring', '2025/2026-autumn', '2025/2026-spring',
    '2026/2027-autumn', '2026/2027-spring', '2027/2028-autumn', '2027/2028-spring',
  ];
  expect(terms).toHaveLength(periods.length);
  await page.goto('./?kind=subjects&group=' + group);
  await page.locator('#filters').click();
  for (const [i, expected] of terms.entries()) {
    const period = periods[i];
    await page.selectOption('#criteria select[name=period]', period);
    const actual = await page.locator('.entry:visible h3 a').evaluateAll(links =>
      links.map(a => (a as HTMLAnchorElement).pathname).sort());
    expect(actual, period).toEqual(expected);
  }
});
