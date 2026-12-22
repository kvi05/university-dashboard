import { posix } from 'node:path';
import type { Card } from './cards.ts';

// Только явные Markdown-ссылки и изображения в тексте карточек. Код в примерах пропускаем.
function* destinations(body: string) {
  let fence: string | undefined;
  for (const line of body.split(/\r?\n/)) {
    const marker = /^ {0,3}(`{3,}|~{3,})(.*)$/.exec(line);
    if (fence) {
      if (marker && marker[1].startsWith(fence) && !marker[2].trim()) fence = undefined;
      continue;
    }
    if (marker) {
      fence = marker[1];
      continue;
    }
    const text = line.replace(/(`+).*?\1/g, '');
    for (const match of text.matchAll(/\]\(\s*(?:<([^>]+)>|((?:[^\s()\\]|\\.|\([^()]*\))+))(?:\s+["'][^"']*["'])?\s*\)/g)) {
      yield (match[1] ?? match[2]).replace(/\\([()])/g, '$1');
    }
  }
}

export function checkMarkdown(cards: Card[], attachments: string[], errors: string[], warnings: string[]) {
  // Сравниваем с именами из каталога, чтобы проверка регистра работала и под Windows.
  const paths = new Set([...cards.map(card => card.path), ...attachments]);
  for (const path of [...paths]) {
    let parent = posix.dirname(path);
    while (!paths.has(parent)) {
      paths.add(parent);
      parent = posix.dirname(parent);
    }
  }

  for (const card of cards) {
    for (const link of destinations(card.body)) {
      const file = link.split(/[?#]/, 1)[0];
      if (!file || /^(?:[a-z][a-z0-9+.-]*:|\/)/i.test(file)) continue;
      let decoded: string;
      try {
        decoded = decodeURIComponent(file);
      } catch {
        errors.push(`${card.path}: неверная кодировка пути в ссылке: ${link}`);
        continue;
      }
      const target = posix.join(posix.dirname(card.path), decoded).replace(/\/$/, '');
      if (target === '..' || target.startsWith('../')) {
        warnings.push(`${card.path}: цель ссылки за пределами каталога данных не проверена: ${link}`);
      } else if (!paths.has(target)) {
        errors.push(`${card.path}: цель ссылки не найдена среди карточек и вложений: ${link}`);
      }
    }
  }
}
