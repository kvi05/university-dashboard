import { expect, test } from '@playwright/test';

test('внутренние ссылки всех карточек и якоря открываются с префиксом сайта', async ({ page }) => {
  await page.goto('./');
  const problems = await page.evaluate(async () => {
    const root = location.pathname;
    const pages = new Map<string, Set<string>>();
    const pending = new Set([root]);
    const downloads = new Set<string>();
    const anchors: [string, string, string][] = [];
    const failures: string[] = [];
    for (const path of pending) {
      const response = await fetch(path);
      if (!response.ok) {
        failures.push(path + ' → ' + response.status);
        continue;
      }
      const doc = new DOMParser().parseFromString(await response.text(), 'text/html');
      const ids = [...doc.querySelectorAll('[id]')].map(e => e.id);
      if (new Set(ids).size !== ids.length) failures.push(path + ' → повтор ID');
      pages.set(path, new Set(ids));
      for (const a of doc.querySelectorAll('a')) {
        const href = a.getAttribute('href');
        if (!href) {
          failures.push(path + ' → пустая ссылка ' + a.textContent);
          continue;
        }
        const url = new URL(href, response.url);
        if (url.origin !== location.origin) continue;
        if (!url.pathname.startsWith(root)) failures.push(path + ' → ' + href);
        else if (url.pathname.startsWith(root + 'downloads/')) downloads.add(url.pathname);
        else if (url.pathname.endsWith('/')) {
          pending.add(url.pathname);
          if (url.hash) anchors.push([path, url.pathname, decodeURIComponent(url.hash.slice(1))]);
        }
      }
    }
    for (const [from, to, id] of anchors) {
      if (!pages.get(to)?.has(id)) failures.push(from + ' → ' + to + '#' + id);
    }
    const paths = [...downloads];
    for (let i = 0; i < paths.length; i += 8) {
      await Promise.all(paths.slice(i, i + 8).map(async path => {
        const response = await fetch(path, { method: 'HEAD' });
        if (!response.ok) failures.push(path + ' → ' + response.status);
      }));
    }
    if (pages.size < document.querySelectorAll('.entry').length + 1) failures.push('Обойдены не все карточки');
    return failures;
  });
  expect(problems).toEqual([]);
});
