#!/usr/bin/env node
/**
 * scripts/search-historical-assets.mjs
 *
 * Standalone global utility script to search and download authentic historical / public domain images
 * from Wikimedia Commons & Wikipedia API without being rate-limited or blocked.
 *
 * Requires NO API keys (100% free and open public domain).
 */

import fs from 'node:fs';
import path from 'node:path';

const USER_AGENT = 'VideoCreatorBot/1.0 (historical-asset-search; contact: project@remotion.video)';

function parseArgs() {
  const args = process.argv.slice(2);
  const options = {};
  for (let i = 0; i < args.length; i++) {
    if (args[i].startsWith('--')) {
      const key = args[i].slice(2);
      const val = args[i + 1] && !args[i + 1].startsWith('--') ? args[++i] : true;
      options[key] = val;
    }
  }
  return options;
}

export async function searchWikimedia(query, limit = 6, minWidth = 0, minHeight = 0) {
  const endpoint = new URL('https://commons.wikimedia.org/w/api.php');
  endpoint.search = new URLSearchParams({
    action: 'query',
    generator: 'search',
    gsrsearch: `${query} filetype:bitmap`,
    gsrnamespace: '6', // File namespace
    gsrlimit: String(Math.max(limit * 2, 8)),
    prop: 'imageinfo',
    iiprop: 'url|size|mime',
    iiurlwidth: '600', // Generate thumbnail preview url
    format: 'json',
  }).toString();

  const res = await fetch(endpoint, {
    headers: { 'User-Agent': USER_AGENT },
  });

  if (!res.ok) {
    throw new Error(`Wikimedia API error: ${res.status} ${res.statusText}`);
  }

  const data = await res.json();
  const pages = data.query?.pages ? Object.values(data.query.pages) : [];

  const results = pages
    .filter((p) => {
      const info = p.imageinfo?.[0];
      if (!info?.url) return false;
      // Native MIME validation: must be an image
      if (info.mime && !info.mime.startsWith('image/')) return false;

      const w = info.width || 0;
      const h = info.height || 0;
      if (minWidth > 0 && w > 0 && w < minWidth) return false;
      if (minHeight > 0 && h > 0 && h < minHeight) return false;

      return true;
    })
    .slice(0, limit)
    .map((p) => {
      const info = p.imageinfo[0];
      return {
        title: p.title,
        url: info.url,
        previewUrl: info.thumburl || info.url,
        width: info.width,
        height: info.height,
        sizeBytes: info.size,
        mime: info.mime,
        attribution: `Image from Wikimedia Commons: ${p.title}`,
      };
    });

  return results;
}

export async function downloadImage(url, destPath) {
  const destDir = path.dirname(destPath);
  if (!fs.existsSync(destDir)) {
    fs.mkdirSync(destDir, { recursive: true });
  }

  const res = await fetch(url, {
    headers: { 'User-Agent': USER_AGENT },
  });

  if (!res.ok) {
    throw new Error(`Failed to download ${url}: ${res.status} ${res.statusText}`);
  }

  const buffer = Buffer.from(await res.arrayBuffer());
  fs.writeFileSync(destPath, buffer);
  console.log(`[HistoricalAsset] Successfully downloaded (${(buffer.length / 1024).toFixed(1)} KB) -> ${destPath}`);
}

function resolveDest(opts, url = '') {
  const cwd = process.cwd();
  if (opts.dest || opts.out) {
    return path.resolve(cwd, opts.dest || opts.out);
  }

  const extMatch = url.match(/\.(png|jpg|jpeg|webp)/i);
  const ext = extMatch ? extMatch[1].toLowerCase() : 'jpg';
  const fileName = opts.name ? `${opts.name}.${ext}` : `historical_${Date.now()}.${ext}`;

  if (opts.slug) {
    const hasPublicDir = fs.existsSync(path.join(cwd, 'public'));
    const slugBaseDir = hasPublicDir ? path.join(cwd, 'public', opts.slug) : path.join(cwd, opts.slug);
    return path.join(slugBaseDir, 'real_images', fileName);
  }

  return path.join(cwd, 'assets', 'historical', fileName);
}

async function main() {
  const opts = parseArgs();
  const minWidth = Number(opts['min-width']) || 0;
  const minHeight = Number(opts['min-height']) || 0;
  const limit = opts.limit ? Number(opts.limit) : 6;
  const isPreview = Boolean(opts.preview);

  if (opts.search) {
    console.log(`[HistoricalAsset] Searching Wikimedia Commons for: "${opts.search}"...`);
    const results = await searchWikimedia(opts.search, limit, minWidth, minHeight);
    if (results.length === 0) {
      console.log('No suitable bitmap image files found.');
      return;
    }
    console.log(`Found ${results.length} candidate image(s):`);
    console.log(JSON.stringify(results, null, 2));
  } else if (opts.download) {
    const destPath = resolveDest(opts, opts.download);
    console.log(`[HistoricalAsset] Downloading: ${opts.download} -> ${destPath}`);
    await downloadImage(opts.download, destPath);
    console.log(JSON.stringify({
      status: 'ready',
      type: 'historical',
      path: destPath,
      attribution: `Image from Wikimedia Commons: ${path.basename(opts.download)}`,
    }, null, 2));
  } else if (opts.auto) {
    console.log(`[HistoricalAsset] Auto-searching best match for: "${opts.auto}"...`);
    const results = await searchWikimedia(opts.auto, 4, minWidth, minHeight);
    if (results.length === 0) {
      throw new Error(`No image found for query: "${opts.auto}"`);
    }
    // Highest resolution
    results.sort((a, b) => b.width * b.height - a.width * a.height);
    const best = results[0];
    const targetUrl = (isPreview && best.previewUrl) ? best.previewUrl : best.url;
    const destPath = resolveDest(opts, targetUrl);

    console.log(`Selected match: ${best.title} (${best.width}x${best.height})`);
    console.log(isPreview ? `Downloading visual preview (~30KB)...` : `Downloading full image...`);
    await downloadImage(targetUrl, destPath);

    console.log(JSON.stringify({
      status: 'ready',
      type: isPreview ? 'preview' : 'historical',
      path: destPath,
      title: best.title,
      attribution: best.attribution,
    }, null, 2));
  } else {
    console.log(`Usage:
  node scripts/search-historical-assets.mjs --search "<query>" [--limit 5] [--min-width 1000]
  node scripts/search-historical-assets.mjs --auto "<query>" --dest "<dest-path>" [--preview]
  node scripts/search-historical-assets.mjs --download "<url>" --dest "<dest-path>"

Options:
  --search <query>    List historical photos from Wikimedia Commons
  --auto <query>      Find top candidate and download
  --preview           Download lightweight thumbnail (~30KB) for visual inspection
  --download <url>    Download a specific Wikimedia image URL
  --min-width <px>    Minimum width filter
  --min-height <px>   Minimum height filter
  --dest <path>       Destination file path
  --slug <slug>       Video project slug (saves into public/<slug>/real_images/)
  --name <name>       File base name
`);
  }
}

if (process.argv[1] && (process.argv[1].endsWith('search-historical-assets.mjs') || process.argv[1].endsWith('search-historical.cmd'))) {
  main().catch((err) => {
    console.error(`[HistoricalAsset Error] ${err.message}`);
    process.exit(1);
  });
}
