#!/usr/bin/env node
/**
 * Export a fixed-canvas poster HTML document as a single-page PDF.
 * Requires the vendored Editable-Design Puppeteer Core dependency and Chromium.
 */
import { existsSync, mkdirSync, readFileSync } from 'node:fs';
import { dirname, resolve } from 'node:path';
import { pathToFileURL } from 'node:url';
import { launch } from '../vendor/editable-design/scripts/_browser.mjs';

const input = process.argv[2];
const output = process.argv[3];
if (!input) {
  console.error('usage: node scripts/export-poster-pdf.mjs PROJECT/index.html [PROJECT/out/poster.pdf]');
  process.exit(2);
}

const htmlPath = resolve(input);
if (!existsSync(htmlPath)) {
  console.error(`No poster HTML found: ${htmlPath}`);
  process.exit(2);
}
const projectDir = dirname(htmlPath);
const configPath = resolve(projectDir, 'poster.json');
if (!existsSync(configPath)) {
  console.error(`No poster.json found beside ${htmlPath}`);
  process.exit(2);
}
const config = JSON.parse(readFileSync(configPath, 'utf8'));
const width = Number(config?.canvas?.width);
const height = Number(config?.canvas?.height);
if (!Number.isInteger(width) || !Number.isInteger(height) || width < 1 || height < 1) {
  console.error('poster.json must declare positive integer canvas.width and canvas.height');
  process.exit(2);
}

const pdfPath = resolve(output || resolve(projectDir, 'out/poster.pdf'));
mkdirSync(dirname(pdfPath), { recursive: true });
const browser = await launch();
try {
  const page = await browser.newPage();
  await page.setViewport({ width, height, deviceScaleFactor: 1 });
  await page.goto(pathToFileURL(htmlPath).href, { waitUntil: 'networkidle0' });
  await page.evaluate(() => document.fonts.ready);
  await page.addStyleTag({
    content: `
      @page { size: ${width}px ${height}px; margin: 0; }
      html, body {
        width: ${width}px !important;
        height: ${height}px !important;
        margin: 0 !important;
        padding: 0 !important;
        overflow: hidden !important;
      }
      * { -webkit-print-color-adjust: exact !important; print-color-adjust: exact !important; }
    `,
  });
  await page.pdf({
    path: pdfPath,
    width: `${width}px`,
    height: `${height}px`,
    printBackground: true,
    preferCSSPageSize: true,
    margin: { top: 0, right: 0, bottom: 0, left: 0 },
  });
  const signature = readFileSync(pdfPath).subarray(0, 5).toString();
  if (signature !== '%PDF-') throw new Error('Browser did not produce a valid PDF file.');
  console.log(`pdf         ${pdfPath}  (canvas ${width}x${height})`);
} finally {
  await browser.close();
}
