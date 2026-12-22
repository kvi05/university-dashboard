import { defineConfig } from 'astro/config';

export default defineConfig({
  site: process.env.SITE_URL || 'https://kvi05.github.io',
  base: process.env.SITE_BASE || '/',
  output: 'static',
  build: { format: 'directory' },
  vite: { server: { fs: { deny: ['**/content/**/files/**', '**/.local/**', '**/.env*', '**/.git/**'] } } },
});
