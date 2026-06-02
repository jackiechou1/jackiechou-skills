import fs from 'node:fs/promises';
import path from 'node:path';
import process from 'node:process';
import { chromium } from 'playwright';

function usage() {
  console.error('Usage: node scripts/render_cards.mjs <input.html> [output_dir]');
}

function pad(num) {
  return String(num).padStart(2, '0');
}

async function exists(p) {
  try {
    await fs.access(p);
    return true;
  } catch {
    return false;
  }
}

async function main() {
  const [, , inputArg, outputArg] = process.argv;
  if (!inputArg) {
    usage();
    process.exit(1);
  }

  const inputPath = path.resolve(inputArg);
  if (!(await exists(inputPath))) {
    console.error(`[render_cards] Input HTML not found: ${inputPath}`);
    process.exit(1);
  }

  const outputDir = outputArg
    ? path.resolve(outputArg)
    : path.join(path.dirname(inputPath), 'png');

  await fs.mkdir(outputDir, { recursive: true });

  const browser = await chromium.launch({ headless: true });
  const context = await browser.newContext({
    viewport: { width: 1600, height: 1400 },
    deviceScaleFactor: 3,
    colorScheme: 'light'
  });

  const page = await context.newPage();
  const fileUrl = `file://${inputPath}`;

  try {
    await page.goto(fileUrl, { waitUntil: 'networkidle' });
    await page.evaluate(async () => {
      if (document.fonts?.ready) {
        await document.fonts.ready;
      }
    });
    await page.waitForTimeout(300);

    const cardCount = await page.locator('.xhs-canvas').count();
    if (cardCount === 0) {
      throw new Error('No .xhs-canvas elements found in the HTML.');
    }

    const outputs = [];

    for (let i = 0; i < cardCount; i += 1) {
      const locator = page.locator('.xhs-canvas').nth(i);
      await locator.scrollIntoViewIfNeeded();
      const box = await locator.boundingBox();
      if (!box) {
        throw new Error(`Could not resolve bounding box for card ${i + 1}.`);
      }

      const outputPath = path.join(outputDir, `card_${pad(i + 1)}.png`);
      await page.screenshot({
        path: outputPath,
        clip: {
          x: Math.max(0, box.x),
          y: Math.max(0, box.y),
          width: box.width,
          height: box.height
        },
        animations: 'disabled'
      });
      outputs.push(outputPath);
    }

    const manifest = {
      input: inputPath,
      output_dir: outputDir,
      exported_at: new Date().toISOString(),
      image_count: outputs.length,
      files: outputs
    };

    await fs.writeFile(
      path.join(outputDir, 'manifest.json'),
      JSON.stringify(manifest, null, 2),
      'utf8'
    );

    console.log(JSON.stringify(manifest, null, 2));
  } catch (error) {
    console.error('[render_cards] Failed:', error.message);
    console.error('If Chromium is missing, run: npx playwright install chromium');
    process.exitCode = 1;
  } finally {
    await context.close();
    await browser.close();
  }
}

main();
