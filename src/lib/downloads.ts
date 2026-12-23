export const folderId = (path: string) => 'folder-' + encodeURIComponent(path).replaceAll('%', '_');
export function fileKey(id: string, file: string) {
  // Активные форматы из пользовательских работ не публикуются как страницы сайта.
  const path = file.replace(/^files\//, '');
  return `${id}/files/${path}${/\.(py|cpp|c|java|jpg|jpeg|gif|webp|png|pdf|zip|txt|docx|xlsx|pptx|7z)$/i.test(file) ? '' : '.download'}`;
}
export function archiveKey(id: string) { return `${id}/${id}.zip`; }
export function download(base: string, path: string) {
  // В пути URL плюс остаётся плюсом. Astro preview ищет файл с буквальным %2B, если его закодировать.
  return base + 'downloads/' + path.split('/').map(part => encodeURIComponent(part).replaceAll('%2B', '+')).join('/');
}

export interface Folder {
  path: string;
  name: string;
  children: Map<string, Folder>;
  files: string[];
  count: number;
}

function directory(path: string, name: string): Folder {
  return { path, name, children: new Map(), files: [], count: 0 };
}

export function folderTree(files: string[]) {
  const root = directory('files', 'Вложения');
  const order = new Intl.Collator('ru', { numeric: true });
  for (const file of [...files].sort(order.compare)) {
    let node = root;
    node.count++;
    for (const part of file.split('/').slice(1, -1)) {
      if (!node.children.has(part)) node.children.set(part, directory(node.path + '/' + part, part));
      node = node.children.get(part)!;
      node.count++;
    }
    node.files.push(file);
  }
  return root;
}

// Отдельный ZIP только у папки первого уровня, если он меньше полного комплекта.
export function folderArchiveKey(id: string, folder: Folder, total: number) {
  if (folder.count < 2 || folder.count === total || folder.path.split('/').length !== 2) return;
  return `${id}/folders/${folder.name}.zip`;
}
