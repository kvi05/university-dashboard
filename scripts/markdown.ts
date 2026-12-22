import { posix } from 'node:path';
import GithubSlugger from 'github-slugger';
import { marked, Parser, Renderer, TextRenderer } from 'marked';
import type { Card } from './cards.ts';

// Разбираем тот же Markdown, что и на сайте, включая ссылки по меткам.
// Пространство md- отделяет заголовки от служебных ID интерфейса.
export function markdown(body: string) {
  const tokens = marked.lexer(body.replace(/^# [^\r\n]+\r?\n+/, ''));
  const links: string[] = [];
  const anchors = new Set<string>();
  const slugger = new GithubSlugger();
  const parser = new Parser();
  const renderer = new Renderer();
  renderer.heading = function (token) {
    const title = parser.parseInline(token.tokens, new TextRenderer());
    const slug = slugger.slug(title);
    anchors.add(slug);
    return `<h${token.depth} id="md-${slug}">${this.parser.parseInline(token.tokens)}</h${token.depth}>\n`;
  };
  marked.walkTokens(tokens, token => {
    if (token.type === 'link' || token.type === 'image') links.push(token.href);
  });
  const html = marked.parser(tokens, { renderer });
  return { html, links, anchors };
}

function fragment(link: string) {
  const hash = link.indexOf('#');
  return hash < 0 ? '' : decodeURIComponent(link.slice(hash + 1));
}

export function headingLink(link: string) {
  const target = fragment(link);
  return target ? '#md-' + encodeURIComponent(target) : '';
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

  const documents = new Map(cards.map(card => [card.path, markdown(card.body)]));
  for (const card of cards) {
    const notes = Array.isArray(card.data.notes) ? card.data.notes : [];
    const parts = [documents.get(card.path)!, ...notes.map(n => markdown(typeof n?.text === 'string' ? n.text : ''))];
    for (const [index, part] of parts.entries()) {
      const location = card.path + (index ? `: notes[${index-1}].text` : '');
      for (const link of part.links) {
        if (/^(?:[a-z][a-z0-9+.-]*:|\/)/i.test(link)) continue;
        let file: string, anchor: string;
        try {
          file = decodeURIComponent(link.split(/[?#]/, 1)[0]);
          anchor = fragment(link);
        } catch {
          errors.push(`${location}: неверная кодировка пути в ссылке: ${link}`);
          continue;
        }
        const target = file ? posix.join(posix.dirname(card.path), file).replace(/\/$/, '') : card.path;
        const doc = file ? documents.get(target) : part;
        if (target === '..' || target.startsWith('../')) {
          warnings.push(`${location}: цель ссылки за пределами каталога данных не проверена: ${link}`);
        } else if (!paths.has(target)) {
          errors.push(`${location}: цель ссылки не найдена среди карточек и вложений: ${link}`);
        } else if (anchor && doc && !doc.anchors.has(anchor)) {
          errors.push(`${location}: якорь не найден: ${link}`);
        }
      }
    }
  }
}
