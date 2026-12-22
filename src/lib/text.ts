import { marked } from 'marked';
import sanitize from 'sanitize-html';
import { posix } from 'node:path';
import type { Entry } from './catalog.ts';
import { db, base, url } from './data.ts';
import { download, fileKey, folderId } from './downloads.ts';

const ids = new Map(db.all.filter(e => !e.parent).map(e => [e.path, e.id]));

export function bodyHtml(entry: Entry) {
  const clean = entry.body.replace(/^# [^\r\n]+\r?\n+/, '');
  const raw = marked.parse(clean, { async: false });
  const dir = posix.dirname(entry.path);
  return sanitize(raw, {
    allowedTags: [...sanitize.defaults.allowedTags, 'img'],
    allowedAttributes: { a: ['href','title','download','rel','target'], img: ['src','alt','title','loading'] },
    allowedSchemes: ['https', 'http'], allowProtocolRelative: false,
    transformTags: {
      '*': (tagName, attribs) => {
        if (tagName !== 'a' && tagName !== 'img') return { tagName, attribs };
        const key = tagName === 'a' ? 'href' : 'src';
        const raw = attribs[key] || '';
        const safe: Record<string, string> = {};
        if (attribs.title) safe.title = attribs.title;
        if (tagName === 'img') {
          safe.alt = attribs.alt || '';
          safe.loading = 'lazy';
        }
        if (/^https?:\/\//i.test(raw)) {
          if (tagName === 'a') Object.assign(safe, { href: raw, target: '_blank', rel: 'noopener noreferrer' });
        } else if (raw.startsWith('#')) safe[key] = raw;
        else {
          let path = '';
          try { path = decodeURIComponent(raw.split(/[?#]/)[0]).replace(/\/$/, ''); } catch { /* проверяет валидатор */ }
          const target = ids.get(posix.join(dir, path));
          if (target) safe[key] = url(target);
          else if (entry.files.includes(path)) {
            safe[key] = download(base, fileKey(entry.id, path));
            if (tagName === 'a') safe.download = posix.basename(path);
          } else if (path === 'files' || path.startsWith('files/')) {
            safe[key] = path === 'files' ? '#files' : '#' + folderId(path);
          }
        }
        return { tagName, attribs: safe };
      },
    },
  });
}

export function searchTerms(e: Entry) {
  const text = [e.title, e.id, ...e.aliases, e.data.code, e.data.author, e.hint, ...e.meta, ...e.tags.map(db.title)];
  if (e.kind === 'subjects') text.push(...e.placements.flatMap(p => p.assessments ?? []));
  if (import.meta.env.DEV) text.push(e.body);
  return text.filter(Boolean).join(' ');
}
