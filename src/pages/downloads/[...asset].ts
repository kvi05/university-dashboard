import type { APIRoute, GetStaticPaths } from 'astro';
import { readFile } from 'node:fs/promises';
import { join, dirname } from 'node:path';
import { zipSync } from 'fflate';
import { db } from '../../lib/data.ts';
import { fileKey, archiveKey, folderArchiveKey, folderTree } from '../../lib/downloads.ts';

export const getStaticPaths = (() => db.select('materials').flatMap(entry => {
  const directory = join('content', dirname(entry.path));
  const assets = entry.files.map(file => ({
    params: { asset: fileKey(entry.id, file) }, props: { directory, files: [file], zipped: false },
  }));
  if (entry.files.length > 1) assets.push({
    params: { asset: archiveKey(entry.id) }, props: { directory, files: entry.files, zipped: true },
  });
  for (const folder of folderTree(entry.files).children.values()) {
    const asset = folderArchiveKey(entry.id, folder, entry.files.length);
    if (!asset) continue;
    const files = entry.files.filter(file => file.startsWith(folder.path + '/'));
    assets.push({ params: { asset }, props: { directory, files, zipped: true } });
  }
  return assets;
})) satisfies GetStaticPaths;

export const GET: APIRoute = async ({ props }) => {
  const { directory, files, zipped } = props as { directory: string; files: string[]; zipped: boolean };
  if (!zipped) return new Response(new Uint8Array(await readFile(join(directory, files[0]))));
  const entries = Object.create(null) as Record<string, Uint8Array>;
  for (const file of files) entries[file.slice('files/'.length)] = await readFile(join(directory, file));
  return new Response(new Uint8Array(zipSync(entries, { level: 4 })), { headers: { 'Content-Type': 'application/zip' } });
};
