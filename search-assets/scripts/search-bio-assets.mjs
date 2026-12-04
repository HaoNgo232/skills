#!/usr/bin/env node
/**
 * scripts/search-bio-assets.mjs
 *
 * Search real-world field photos of plants, weeds, crops, insects, and pests
 * via iNaturalist API and GBIF Occurrence API (free, no API key required).
 */

import fs from 'node:fs';
import path from 'node:path';
import { execFileSync } from 'node:child_process';

const args = process.argv.slice(2);
const opts = {};
for (let i = 0; i < args.length; i++) {
  const a = args[i];
  if (a.startsWith('--')) {
    const key = a.slice(2);
    const val = args[i + 1] && !args[i + 1].startsWith('--') ? args[++i] : true;
    opts[key] = val;
  }
}

const USER_AGENT = 'search-assets-bio/1.0 (https://github.com/antigravity-skills)';

function probeImageSize(filePath) {
  try {
    const out = execFileSync(
      'ffprobe',
      ['-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height', '-of', 'json', filePath],
      { stdio: 'pipe' },
    ).toString();
    const parsed = JSON.parse(out);
    const s = parsed.streams?.[0];
    return s ? { width: Number(s.width) || 0, height: Number(s.height) || 0 } : null;
  } catch {
    return null;
  }
}

function generateBlur(srcPath, blurPath) {
  execFileSync('ffmpeg', [
    '-y',
    '-loglevel',
    'error',
    '-i',
    srcPath,
    '-vf',
    'scale=120:-1,boxblur=10:1',
    '-q:v',
    '5',
    blurPath,
  ]);
}

async function fetchJson(url) {
  const res = await fetch(url, {
    headers: { 'User-Agent': USER_AGENT, Accept: 'application/json' },
    signal: AbortSignal.timeout(15_000),
  });
  if (!res.ok) throw new Error(`HTTP ${res.status} for ${url}`);
  return res.json();
}

async function searchINaturalist(taxon, context, quality, limit) {
  const base = 'https://api.inaturalist.org/v1/observations';
  const buildUrl = (withContext) => {
    const u = new URL(base);
    u.searchParams.set('taxon_name', taxon);
    u.searchParams.set('photos', 'true');
    if (quality === 'research') u.searchParams.set('quality_grade', 'research');
    if (withContext && context) u.searchParams.set('q', context);
    u.searchParams.set('per_page', String(Math.max(limit * 2, 10)));
    return u.toString();
  };

  const results = [];
  const seen = new Set();

  const collect = (obsList, matchedContext) => {
    for (const obs of obsList || []) {
      if (results.length >= limit) break;
      const photo = obs.photos?.[0];
      if (!photo?.url) continue;
      const imageUrl = photo.url.replace(/\/(square|thumb|small|medium)\./i, '/large.');
      if (seen.has(imageUrl)) continue;
      seen.add(imageUrl);
      results.push({
        provider: 'inaturalist',
        id: obs.id,
        taxon: obs.taxon?.name || taxon,
        commonName: obs.taxon?.preferred_common_name || null,
        qualityGrade: obs.quality_grade,
        matchedContext,
        place: obs.place_guess || null,
        description: obs.description ? obs.description.slice(0, 160) : null,
        imageUrl,
        sourceUrl: obs.uri || `https://www.inaturalist.org/observations/${obs.id}`,
        license: photo.license_code || 'CC',
        attribution: `${obs.user?.login || 'iNaturalist observer'} (${photo.license_code || 'CC'})`,
      });
    }
  };

  if (context) {
    try {
      const ctxData = await fetchJson(buildUrl(true));
      collect(ctxData.results, true);
    } catch {
      // Fall through to general taxon query
    }
  }

  if (results.length < limit) {
    const genData = await fetchJson(buildUrl(false));
    collect(genData.results, false);
  }

  return results;
}

async function searchGBIF(taxon, limit) {
  const u = new URL('https://api.gbif.org/v1/occurrence/search');
  u.searchParams.set('scientificName', taxon);
  u.searchParams.set('mediaType', 'StillImage');
  u.searchParams.set('limit', String(Math.max(limit * 2, 10)));

  const data = await fetchJson(u.toString());
  const results = [];
  const seen = new Set();

  for (const rec of data.results || []) {
    if (results.length >= limit) break;
    const img = (rec.media || []).find((m) => m.type === 'StillImage' && m.identifier);
    if (!img) continue;
    const imageUrl = img.identifier;
    if (seen.has(imageUrl)) continue;
    seen.add(imageUrl);
    results.push({
      provider: 'gbif',
      id: rec.key,
      taxon: rec.species || rec.scientificName || taxon,
      commonName: null,
      qualityGrade: rec.basisOfRecord || 'OBSERVATION',
      matchedContext: false,
      place: [rec.locality, rec.country].filter(Boolean).join(', ') || null,
      description: rec.occurrenceRemarks ? rec.occurrenceRemarks.slice(0, 160) : null,
      imageUrl,
      sourceUrl: `https://www.gbif.org/occurrence/${rec.key}`,
      license: rec.license || img.license || 'CC',
      attribution: img.rightsHolder || rec.recordedBy || 'GBIF contributor',
    });
  }

  return results;
}

function resolveDest(url = '') {
  const cwd = process.cwd();
  const extMatch = url.match(/\.(png|jpg|jpeg|webp)/i);
  const ext = extMatch ? extMatch[1].toLowerCase() : 'jpg';
  if (opts.dest || opts.out) {
    const resolved = path.resolve(cwd, opts.dest || opts.out);
    if (path.extname(resolved)) return resolved;
    const base = opts.name || `bio_${Date.now()}`;
    return path.join(resolved, `${base}.${ext}`);
  }
  const fileName = opts.name ? `${opts.name}.${ext}` : `bio_${Date.now()}.${ext}`;
  if (opts.slug) {
    const hasPublic = fs.existsSync(path.join(cwd, 'public'));
    const baseDir = hasPublic ? path.join(cwd, 'public', opts.slug) : path.join(cwd, opts.slug);
    return path.join(baseDir, 'real_images', fileName);
  }
  return path.join(cwd, 'assets', fileName);
}

async function downloadImage(url, destPath) {
  fs.mkdirSync(path.dirname(destPath), { recursive: true });
  const res = await fetch(url, {
    headers: { 'User-Agent': USER_AGENT },
    signal: AbortSignal.timeout(30_000),
  });
  if (!res.ok) throw new Error(`HTTP ${res.status} ${res.statusText}`);
  const buf = Buffer.from(await res.arrayBuffer());
  fs.writeFileSync(destPath, buf);
}

async function main() {
  if (opts.help || opts.h || (!opts.taxon && !opts.search && !opts.download)) {
    console.log(`Usage:
  node scripts/search-bio-assets.mjs --taxon "<scientific name>" [--context "<habitat/crop>"] [options]
  node scripts/search-bio-assets.mjs --download "<image-url>" --dest <path> [options]

Options:
  --taxon, --search <name>  Scientific taxon name (e.g. "Leptochloa chinensis")
  --context <words>         Context filter on iNaturalist (e.g. "rice", "paddy")
  --source <auto|inat|gbif> Provider preference (default: auto)
  --quality <research|any>  iNaturalist quality grade (default: research)
  --min-width <px>          Minimum image width in preview-dir (default: 600)
  --limit <num>             Max candidates (default: 6)
  --preview-dir <dir>       Batch-download candidates for visual inspection
  --download <url>          Download chosen image URL
  --dest, --out <path>      Destination path
  --slug <slug>             Remotion slug
  --name <name>             Output file base name
  --no-blur                 Skip 120px blur thumbnail`);
    process.exit(opts.help || opts.h ? 0 : 1);
  }

  if (opts.download) {
    const destPath = resolveDest(opts.download);
    await downloadImage(opts.download, destPath);
    const dims = probeImageSize(destPath);
    let blurPath = null;
    if (!opts['no-blur'] && !opts.preview) {
      const parsed = path.parse(destPath);
      blurPath = path.join(parsed.dir, `${parsed.name}_blur.jpg`);
      try {
        generateBlur(destPath, blurPath);
      } catch {
        blurPath = null;
      }
    }
    console.log(
      JSON.stringify({ status: 'ready', type: 'bio', path: destPath, blurPath, ...dims, sourceUrl: opts.download }, null, 2),
    );
    return;
  }

  const taxon = opts.taxon || opts.search;
  const context = typeof opts.context === 'string' ? opts.context : '';
  const source = opts.source || 'auto';
  const quality = opts.quality || 'research';
  const limit = Number(opts.limit) || 6;
  const minWidth = opts['min-width'] !== undefined ? Number(opts['min-width']) : 600;

  let candidates = [];
  if (source === 'auto' || source === 'inat') {
    candidates = await searchINaturalist(taxon, context, quality, limit);
  }
  if ((source === 'gbif' || (source === 'auto' && candidates.length < limit))) {
    const gbif = await searchGBIF(taxon, limit - candidates.length);
    const seen = new Set(candidates.map((c) => c.imageUrl));
    for (const item of gbif) {
      if (!seen.has(item.imageUrl)) candidates.push(item);
    }
  }

  if (opts['preview-dir']) {
    const previewRoot = path.resolve(process.cwd(), opts['preview-dir']);
    fs.mkdirSync(previewRoot, { recursive: true });
    const saved = [];
    for (let i = 0; i < candidates.length; i++) {
      const c = candidates[i];
      const extMatch = c.imageUrl.match(/\.(png|jpg|jpeg|webp)/i);
      const ext = extMatch ? extMatch[1].toLowerCase() : 'jpg';
      const outFile = path.join(previewRoot, `${String(i + 1).padStart(2, '0')}_${c.provider}.${ext}`);
      try {
        await downloadImage(c.imageUrl, outFile);
        const dims = probeImageSize(outFile);
        if (minWidth > 0 && dims && dims.width > 0 && dims.width < minWidth) {
          fs.unlinkSync(outFile);
          continue;
        }
        saved.push({
          index: saved.length + 1,
          provider: c.provider,
          taxon: c.taxon,
          matchedContext: c.matchedContext,
          place: c.place,
          description: c.description,
          ...dims,
          imageUrl: c.imageUrl,
          sourceUrl: c.sourceUrl,
          previewPath: outFile,
        });
      } catch {
        // Skip broken or blocked image
      }
    }
    console.log(JSON.stringify({ status: 'ready', type: 'preview-batch', count: saved.length, previews: saved }, null, 2));
    return;
  }

  console.log(JSON.stringify(candidates.slice(0, limit), null, 2));
}

main().catch((err) => {
  console.error(`[BioAssets] Fatal error: ${err.message}`);
  process.exit(1);
});
