#!/usr/bin/env node
/**
 * scripts/search-web-assets.mjs
 *
 * Search real-world product, news, UI, or location images via 9Router (/v1/search & /v1/web/fetch)
 * when stock libraries and Wikimedia Commons do not have the specific asset.
 */

import fs from 'node:fs';
import path from 'node:path';
import { execFileSync } from 'node:child_process';
import { loadEnv } from './lib/env.mjs';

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

loadEnv({ customEnv: typeof opts.env === 'string' ? opts.env : undefined, targetDir: opts.dest || opts.slug });

const NINEROUTER_URL = (process.env.NINEROUTER_URL || 'http://localhost:20128').replace(/\/+$/, '');
const NINEROUTER_KEY = process.env.NINEROUTER_KEY || '';
const USER_AGENT = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36';

function authHeaders(extra = {}) {
  const h = { ...extra };
  if (NINEROUTER_KEY) h.Authorization = `Bearer ${NINEROUTER_KEY}`;
  return h;
}

async function discoverWebModels() {
  try {
    const res = await fetch(`${NINEROUTER_URL}/v1/models/web`, { headers: authHeaders() });
    if (!res.ok) return { search: [], fetch: [] };
    const data = await res.json();
    const list = data.data || [];
    return {
      search: list.filter((m) => m.kind === 'webSearch').map((m) => m.id),
      fetch: list.filter((m) => m.kind === 'webFetch').map((m) => m.id),
    };
  } catch {
    return { search: [], fetch: [] };
  }
}

function pickPreferred(available, preferences) {
  for (const p of preferences) {
    if (available.includes(p)) return p;
  }
  return available[0] || null;
}

function extractImageUrlsFromText(text) {
  const urls = [];
  const mdRe = /!\[[^\]]*\]\((https?:\/\/[^\s)]+)\)/gi;
  let m;
  while ((m = mdRe.exec(text)) !== null) {
    urls.push(m[1]);
  }
  const rawRe = /https?:\/\/[^\s"'<>()]+\.(?:jpg|jpeg|png|webp)(?:\?[^\s"'<>()]*)?/gi;
  while ((m = rawRe.exec(text)) !== null) {
    urls.push(m[0]);
  }
  return urls;
}

function isLikelyJunkImageUrl(url) {
  return /(?:_tn\.|thumbnail|\/thumb\/|favicon|icon|logo|avatar|badge|sprite|emoji|\/s\d{2,3}\/|w\d{2,3}-h\d{2,3}|1x1|pixel|phone-ring|blank\.|spacer\.|\.svg(?:\?|$)|\.gif(?:\?|$))/i.test(
    url,
  );
}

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

async function searchWebImages(query, limit = 8, searchModelOverride = null, fetchModelOverride = null, deep = false) {
  const available = await discoverWebModels();
  const searchModel =
    searchModelOverride ||
    pickPreferred(available.search, ['serper/search', 'brave/search', 'tavily/search', 'exa/search']) ||
    'tavily/search';

  const providerArg = searchModel.replace(/\/search$/, '');
  const res = await fetch(`${NINEROUTER_URL}/v1/search`, {
    method: 'POST',
    headers: authHeaders({ 'Content-Type': 'application/json' }),
    signal: AbortSignal.timeout(45_000),
    body: JSON.stringify({ model: providerArg, query, max_results: Math.max(limit, 6) }),
  });

  if (!res.ok) {
    throw new Error(`9Router /v1/search HTTP ${res.status}: ${(await res.text()).slice(0, 300)}`);
  }

  const data = await res.json();
  const results = data.results || [];
  const seen = new Set();
  const candidates = [];

  const pushCandidate = (imageUrl, meta) => {
    if (!imageUrl || typeof imageUrl !== 'string' || !imageUrl.startsWith('http')) return;
    if (isLikelyJunkImageUrl(imageUrl)) return;
    if (seen.has(imageUrl)) return;
    seen.add(imageUrl);
    candidates.push({
      provider: `web:${data.provider || providerArg}`,
      type: 'photo',
      imageUrl,
      previewUrl: imageUrl,
      sourceUrl: meta.url || null,
      title: meta.title || null,
      snippet: meta.snippet ? meta.snippet.slice(0, 160) : null,
      attribution: `Image from ${meta.display_url || meta.url || 'web'}`,
    });
  };

  for (const r of results) {
    if (r.metadata?.image_url) pushCandidate(r.metadata.image_url, r);
    if (r.metadata?.thumbnail) pushCandidate(r.metadata.thumbnail, r);
    if (Array.isArray(r.images)) {
      for (const img of r.images) {
        pushCandidate(typeof img === 'string' ? img : img?.url, r);
      }
    }
    if (/\.(?:jpg|jpeg|png|webp)(?:\?|$)/i.test(r.url || '')) {
      pushCandidate(r.url, r);
    }
    for (const imgUrl of extractImageUrlsFromText(`${r.snippet || ''}\n${r.content || ''}`)) {
      pushCandidate(imgUrl, r);
    }
  }

  // Deep fetch top pages if requested or if direct search returned too few images
  if ((deep || candidates.length < limit) && results.length > 0) {
    const fetchModel =
      fetchModelOverride ||
      pickPreferred(available.fetch, ['tavily/fetch', 'firecrawl/fetch', 'exa/fetch']);
    if (fetchModel) {
      const fetchProvider = fetchModel.replace(/\/fetch$/, '');
      for (const r of results.slice(0, 5)) {
        if (candidates.length >= limit) break;
        if (!r.url) continue;
        try {
          const fr = await fetch(`${NINEROUTER_URL}/v1/web/fetch`, {
            method: 'POST',
            headers: authHeaders({ 'Content-Type': 'application/json' }),
            signal: AbortSignal.timeout(30_000),
            body: JSON.stringify({ model: fetchProvider, url: r.url, format: 'markdown', max_characters: 15000 }),
          });
          if (!fr.ok) continue;
          const fdata = await fr.json();
          const text = fdata.data?.content?.text || fdata.content?.text || '';
          for (const imgUrl of extractImageUrlsFromText(text)) {
            pushCandidate(imgUrl, r);
            if (candidates.length >= limit) break;
          }
        } catch {
          // Ignore single page fetch failure
        }
      }
    }
  }

  return candidates.slice(0, limit);
}

function resolveDest(url = '') {
  const cwd = process.cwd();
  if (opts.dest || opts.out) {
    const resolved = path.resolve(cwd, opts.dest || opts.out);
    if (path.extname(resolved)) return resolved;
    const extMatch = url.match(/\.(png|jpg|jpeg|webp)/i);
    const ext = extMatch ? extMatch[1].toLowerCase() : 'jpg';
    const base = opts.name || `web_${Date.now()}`;
    return path.join(resolved, `${base}.${ext}`);
  }
  const extMatch = url.match(/\.(png|jpg|jpeg|webp)/i);
  const ext = extMatch ? extMatch[1].toLowerCase() : 'jpg';
  const fileName = opts.name ? `${opts.name}.${ext}` : `web_${Date.now()}.${ext}`;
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

async function main() {
  if (opts.help || opts.h || (!opts.search && !opts.query && !opts.download)) {
    console.log(`Usage:
  node scripts/search-web-assets.mjs --search "<query>" [options]
  node scripts/search-web-assets.mjs --download "<image-url>" --dest <path> [options]

Options:
  --search, --query <text>  Web query (product, event, UI, local landmark)
  --model, --search-model <id>  9Router webSearch model (auto-discovers from /v1/models/web)
  --fetch-model <id>            9Router webFetch model for --deep extraction
  --deep                        Fetch top result pages to extract embedded image URLs
  --min-width <px>              Minimum width in --preview-dir (default: 800, 0 to disable)
  --limit <num>                 Max image candidates (default: 6)
  --preview-dir <dir>       Batch-download candidate images into <dir> for visual inspection
  --download <url>          Download chosen image URL
  --dest, --out <path>      Destination path
  --slug <slug>             Remotion slug (saves to public/<slug>/real_images/)
  --name <name>             Output file base name
  --no-blur                 Skip 120px blur thumbnail generation
  --preview                 Skip blur thumbnail (lightweight check)
  --env <path>              Custom .env path`);
    process.exit(opts.help || opts.h ? 0 : 1);
  }

  if (opts.download) {
    const destPath = resolveDest(opts.download);
    await downloadImage(opts.download, destPath);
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
    console.log(JSON.stringify({ status: 'ready', type: 'web', path: destPath, blurPath, sourceUrl: opts.download }, null, 2));
    return;
  }

  const query = opts.search || opts.query;
  const limit = Number(opts.limit) || 6;
  const minWidth = opts['min-width'] !== undefined ? Number(opts['min-width']) : 800;
  const modelOverride =
    typeof opts.model === 'string'
      ? opts.model
      : typeof opts['search-model'] === 'string'
        ? opts['search-model']
        : null;
  const candidates = await searchWebImages(
    query,
    limit,
    modelOverride,
    typeof opts['fetch-model'] === 'string' ? opts['fetch-model'] : null,
    Boolean(opts.deep),
  );

  if (opts['preview-dir']) {
    const previewRoot = path.resolve(process.cwd(), opts['preview-dir']);
    fs.mkdirSync(previewRoot, { recursive: true });
    const saved = [];
    for (let i = 0; i < candidates.length; i++) {
      const c = candidates[i];
      const extMatch = c.imageUrl.match(/\.(png|jpg|jpeg|webp)/i);
      const ext = extMatch ? extMatch[1].toLowerCase() : 'jpg';
      const outFile = path.join(previewRoot, `${String(i + 1).padStart(2, '0')}_web.${ext}`);
      try {
        await downloadImage(c.imageUrl, outFile);
        const dims = probeImageSize(outFile);
        if (minWidth > 0 && dims && dims.width > 0 && dims.width < minWidth) {
          fs.unlinkSync(outFile);
          continue;
        }
        saved.push({
          index: saved.length + 1,
          imageUrl: c.imageUrl,
          sourceUrl: c.sourceUrl,
          title: c.title,
          ...dims,
          previewPath: outFile,
        });
      } catch (e) {
        // Skip broken/hotlink-blocked preview
      }
    }
    console.log(JSON.stringify({ status: 'ready', type: 'preview-batch', count: saved.length, previews: saved }, null, 2));
    return;
  }

  console.log(JSON.stringify(candidates, null, 2));
}

main().catch((err) => {
  console.error(`[WebAssets] Fatal error: ${err.message}`);
  process.exit(1);
});
