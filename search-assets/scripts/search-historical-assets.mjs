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

export async function searchWikimedia(query, limit = 6) {
  const endpoint = new URL('https://commons.wikimedia.org/w/api.php');
  endpoint.search = new URLSearchParams({
    action: 'query',
    generator: 'search',
    gsrsearch: `${query} filetype:bitmap`,
    gsrnamespace: '6', // File namespace
    gsrlimit: String(limit),
    prop: 'imageinfo',
    iiprop: 'url|size|mime',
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
      // Filter out 3D model texture maps, normal maps, or stl renders
      const titleLower = p.title.toLowerCase();
      if (
        titleLower.includes('-normals') ||
        titleLower.includes('-occlusion') ||
        titleLower.includes('-diffuse') ||
        titleLower.includes('texture') ||
        titleLower.endsWith('.stl')
      ) {
        return false;
      }
      return true;
    })
    .map((p) => ({
      title: p.title,
      url: p.imageinfo[0].url,
      width: p.imageinfo[0].width,
      height: p.imageinfo[0].height,
      sizeBytes: p.imageinfo[0].size,
      mime: p.imageinfo[0].mime,
    }));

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

  if (opts.search) {
    console.log(`[HistoricalAsset] Searching Wikimedia Commons for: "${opts.search}"...`);
    const results = await searchWikimedia(opts.search, opts.limit ? Number(opts.limit) : 6);
    if (results.length === 0) {
      console.log('No suitable bitmap image files found.');
      return;
    }
    console.log(`Found ${results.length} candidate image(s):`);
    results.forEach((r, idx) => {
      console.log(`  [${idx + 1}] ${r.title} (${r.width}x${r.height}, ${(r.sizeBytes / 1024).toFixed(0)} KB)`);
      console.log(`      URL: ${r.url}`);
    });
  } else if (opts.download) {
    const destPath = resolveDest(opts, opts.download);
    console.log(`[HistoricalAsset] Downloading: ${opts.download} -> ${destPath}`);
    await downloadImage(opts.download, destPath);
  } else if (opts.auto) {
    console.log(`[HistoricalAsset] Auto-searching & downloading best image for: "${opts.auto}"...`);
    const results = await searchWikimedia(opts.auto, 4);
    if (results.length === 0) {
      throw new Error(`No image found for query: "${opts.auto}"`);
    }
    // Pick the highest resolution
    results.sort((a, b) => b.width * b.height - a.width * a.height);
    const best = results[0];
    const destPath = resolveDest(opts, best.url);
    console.log(`Selected best match: ${best.title} (${best.width}x${best.height})`);
    await downloadImage(best.url, destPath);
  } else {
    console.log(`Usage:
  node scripts/search-historical-assets.mjs --search "<query>" [--limit 5]
  node scripts/search-historical-assets.mjs --auto "<query>" --dest "<dest-path>"
  node scripts/search-historical-assets.mjs --download "<url>" --dest "<dest-path>"

Options:
  --search <query>    List historical photos from Wikimedia Commons
  --auto <query>      Find the highest-resolution match and download immediately
  --download <url>    Download a specific Wikimedia image URL or File: name
  --dest <path>       Destination file path (supports relative or absolute)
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
