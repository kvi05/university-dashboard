import { validateContent } from '../../scripts/materials.ts';
import { makeCatalog } from './catalog.ts';

const result = await validateContent('content');
if (result.errors.length) throw new Error(result.errors.join('\n'));
export const db = makeCatalog(result.cards, result.materials);
export const base = import.meta.env.BASE_URL.replace(/\/?$/, '/');
export const url = (id: string) => `${base}card/${id}/`;
export const repo = 'https://github.com/' + (process.env.GITHUB_REPOSITORY || 'kvi05/university-dashboard');
export const source = (path: string) => `${repo}/blob/main/content/${path.split('/').map(encodeURIComponent).join('/')}`;
