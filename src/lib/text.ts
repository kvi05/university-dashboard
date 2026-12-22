import { headingLink, markdown } from '../../scripts/markdown.ts';
import sanitize from 'sanitize-html';
import { posix } from 'node:path';
import type { Entry } from './catalog.ts';
import { db, base, url } from './data.ts';
import { download, fileKey, folderId } from './downloads.ts';

const ids = new Map(db.all.filter(e => !e.parent).map(e => [e.path, e.id]));
const attachments = new Map<string, { href: string; download?: string }>();
for (const material of db.select('materials')) {
  const dir = posix.dirname(material.path);
  for (const file of material.files) {
    attachments.set(posix.join(dir, file), {
      href: download(base, fileKey(material.id, file)), download: posix.basename(file),
    });
    const parent = posix.dirname(file);
    for (let folder = parent; folder !== '.'; folder = posix.dirname(folder)) {
      const hash = folder === 'files' ? '#files' : '#' + folderId(parent);
      const path = posix.join(dir, folder);
      if (folder === parent || !attachments.has(path)) attachments.set(path, { href: url(material.id) + hash });
    }
  }
}

export function bodyHtml(entry: Entry) {
  const { html: raw } = markdown(entry.body);
  const dir = posix.dirname(entry.path);
  return sanitize(raw, {
    allowedTags: [...sanitize.defaults.allowedTags, 'img'],
    allowedAttributes: {
      a: ['href','title','download','rel','target'], img: ['src','alt','title','loading'],
      h1: ['id'], h2: ['id'], h3: ['id'], h4: ['id'], h5: ['id'], h6: ['id'],
    },
    allowedSchemes: ['https', 'http'], allowProtocolRelative: false,
    transformTags: {
      '*': (tagName, attribs) => {
        if (tagName !== 'a' && tagName !== 'img') {
          if (!attribs.id?.startsWith('md-')) delete attribs.id;
          return { tagName, attribs };
        }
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
        } else if (raw) {
          try {
            const path = posix.join(dir, decodeURIComponent(raw.split(/[?#]/)[0])).replace(/\/$/, '');
            const target = ids.get(path);
            const asset = attachments.get(path);
            if (raw.startsWith('#')) safe[key] = headingLink(raw);
            else if (target) safe[key] = url(target) + headingLink(raw);
            else if (asset) {
              safe[key] = asset.href;
              if (tagName === 'a' && asset.download) safe.download = asset.download;
            }
          } catch { /* Некорректный URL в HTML не выводим. */ }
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
