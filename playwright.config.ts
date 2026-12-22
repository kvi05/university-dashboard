import { defineConfig } from '@playwright/test';

const port = 4378;
const baseURL = new URL(process.env.SITE_BASE || '/', `http://127.0.0.1:${port}`).href.replace(/\/?$/, '/');

export default defineConfig({
  testDir: './tests/browser',
  forbidOnly: true,
  reporter: 'list',
  webServer: {
    command: `npm run preview -- --port ${port}`,
    url: baseURL,
    reuseExistingServer: false,
  },
  use: { baseURL, channel: process.env.PLAYWRIGHT_CHANNEL, locale: 'ru-RU' },
  projects: [
    { name: 'desktop', use: { viewport: { width: 1440, height: 900 } } },
    { name: 'mobile', testIgnore: '**/links.spec.ts', use: { viewport: { width: 360, height: 800 }, isMobile: true, hasTouch: true } },
  ],
});
