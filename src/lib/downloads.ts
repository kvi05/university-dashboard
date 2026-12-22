import type { Entry } from './catalog.ts';

export const folderId = (path: string) => 'folder-' + encodeURIComponent(path).replaceAll('%', '_');
export function fileKey(id: string, file: string) {
  // Активные форматы из пользовательских работ не публикуются как страницы сайта.
  const path = file.replace(/^files\//, '');
  return `${id}/files/${path}${/\.(py|cpp|c|java|jpg|jpeg|gif|webp|png|pdf|zip|txt|docx|xlsx|pptx|7z)$/i.test(file) ? '' : '.download'}`;
}
export function archiveKey(id: string) { return `${id}/${id}.zip`; }
export function download(base: string, path: string) { return base + 'downloads/' + path.split('/').map(encodeURIComponent).join('/'); }

export function folderTree(entry: Entry) {
  const groups = new Map<string, string[]>();
  for (const file of entry.files) {
    const dir = file.substring(0, file.lastIndexOf('/'));
    const files = groups.get(dir) ?? [];
    files.push(file);
    groups.set(dir, files);
  }
  return [...groups.entries()].sort(([a],[b]) => a.localeCompare(b, 'ru', { numeric: true }));
}
