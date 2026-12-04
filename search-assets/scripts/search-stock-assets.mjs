#!/usr/bin/env node
/**
 * scripts/search-stock-assets.mjs
 *
 * Standalone global tool to search, curate, download, and format stock media assets (Photos & Videos)
 * from Pexels, Pixabay, Unsplash, and Wikimedia Commons.
 *
 * Can run standalone in any folder or within any video/Remotion/HyperFrames project.
 */

import fs from 'node:fs';
import path from 'node:path';
import { execFileSync } from 'node:child_process';
import {
  parseAssetCliArgs,
  parsePexelsPhotoResponse,
  parseUnsplashPhotoResponse,
  parsePixabayPhotoResponse,
  parseWikimediaResponse,
  parsePexelsVideoResponse,
  parsePixabayVideoResponse,
  filterAssetsByResolution,
  selectBestAsset,
} from './lib/stock-assets.mjs';
import { loadEnv } from './lib/env.mjs';

// Parse arguments
const opts = parseAssetCliArgs(process.argv.slice(2));

// Load environment variables across multi-tier hierarchy
loadEnv({ customEnv: opts.env, targetDir: opts.dest || opts.slug || opts.outDir });

const PEXELS_KEY = process.env.PEXELS_API_KEY || '';
const PIXABAY_KEY = process.env.PIXABAY_API_KEY || '';
const UNSPLASH_KEY = process.env.UNSPLASH_ACCESS_KEY || '';

/**
 * Fetch photos from Pexels API
 */
async function fetchPexelsPhotos(query, orientation = 'all', limit = 5) {
  if (!PEXELS_KEY) return [];
  try {
    let url = `https://api.pexels.com/v1/search?query=${encodeURIComponent(query)}&per_page=${limit}`;
    if (orientation !== 'all') {
      url += `&orientation=${orientation}`;
    }
    const res = await fetch(url, { headers: { Authorization: PEXELS_KEY } });
    if (!res.ok) return [];
    const data = await res.json();
    return parsePexelsPhotoResponse(data);
  } catch (err) {
    console.warn(`[StockAssets] Pexels photo search failed: ${err.message}`);
    return [];
  }
}

/**
 * Fetch photos from Unsplash API
 */
async function fetchUnsplashPhotos(query, orientation = 'all', limit = 5) {
  if (!UNSPLASH_KEY) return [];
  try {
    let url = `https://api.unsplash.com/search/photos?query=${encodeURIComponent(query)}&per_page=${limit}`;
    if (orientation === 'portrait') {
      url += `&orientation=portrait`;
    } else if (orientation === 'landscape') {
      url += `&orientation=landscape`;
    }
    const res = await fetch(url, {
      headers: {
        Authorization: `Client-ID ${UNSPLASH_KEY}`,
      },
    });
    if (!res.ok) {
      if (res.status === 401) {
        console.warn(`[StockAssets] Unsplash API: 401 Unauthorized (Access key is invalid or expired)`);
      } else {
        console.warn(`[StockAssets] Unsplash API error: HTTP ${res.status} ${res.statusText}`);
      }
      return [];
    }
    const data = await res.json();
    return parseUnsplashPhotoResponse(data);
  } catch (err) {
    console.warn(`[StockAssets] Unsplash photo search failed: ${err.message}`);
    return [];
  }
}

/**
 * Fetch photos / illustrations from Pixabay API with native server-side image_type constraint
 */
async function fetchPixabayPhotos(query, photoOnly = false, limit = 5) {
  if (!PIXABAY_KEY) return [];
  try {
    const safeLimit = Math.max(3, Math.min(200, limit));
    const imageType = photoOnly ? 'photo' : 'all';
    const url = `https://pixabay.com/api/?key=${PIXABAY_KEY}&q=${encodeURIComponent(query)}&image_type=${imageType}&per_page=${safeLimit}`;
    const res = await fetch(url);
    if (!res.ok) return [];
    const data = await res.json();
    return parsePixabayPhotoResponse(data);
  } catch (err) {
    console.warn(`[StockAssets] Pixabay photo search failed: ${err.message}`);
    return [];
  }
}

/**
 * Fetch scientific diagrams / illustrations from Wikimedia Commons API (Free, No API key needed)
 */
async function fetchWikimediaPhotos(query, limit = 5) {
  try {
    const searchUrl = `https://commons.wikimedia.org/w/api.php?action=query&format=json&list=search&srsearch=${encodeURIComponent(query)}&srnamespace=6&srlimit=${limit}`;
    const searchRes = await fetch(searchUrl, {
      headers: { 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)' },
    });
    if (!searchRes.ok) return [];
    const searchData = await searchRes.json();
    const titles = searchData.query?.search?.map((s) => s.title);
    if (!titles || titles.length === 0) return [];

    const infoUrl = `https://commons.wikimedia.org/w/api.php?action=query&titles=${encodeURIComponent(titles.join('|'))}&prop=imageinfo&iiprop=url|size|mime&iiurlwidth=1200&format=json`;
    const infoRes = await fetch(infoUrl, {
      headers: { 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)' },
    });
    if (!infoRes.ok) return [];
    const infoData = await infoRes.json();
    return parseWikimediaResponse(infoData);
  } catch (err) {
    console.warn(`[StockAssets] Wikimedia search failed: ${err.message}`);
    return [];
  }
}

/**
 * Fetch videos from Pexels API with native server-side orientation
 */
async function fetchPexelsVideos(query, orientation = 'portrait', limit = 5) {
  if (!PEXELS_KEY) return [];
  try {
    const url = `https://api.pexels.com/v1/videos/search?query=${encodeURIComponent(query)}&orientation=${orientation}&per_page=${limit}`;
    const res = await fetch(url, { headers: { Authorization: PEXELS_KEY } });
    if (!res.ok) return [];
    const data = await res.json();
    return parsePexelsVideoResponse(data, orientation);
  } catch (err) {
    console.warn(`[StockAssets] Pexels video search failed: ${err.message}`);
    return [];
  }
}

/**
 * Fetch videos from Pixabay API
 */
async function fetchPixabayVideos(query, limit = 5) {
  if (!PIXABAY_KEY) return [];
  try {
    const safeLimit = Math.max(3, Math.min(200, limit * 2));
    const url = `https://pixabay.com/api/videos/?key=${PIXABAY_KEY}&q=${encodeURIComponent(query)}&per_page=${safeLimit}`;
    const res = await fetch(url);
    if (!res.ok) {
      console.warn(`[StockAssets] Pixabay video search error: HTTP ${res.status} ${res.statusText}`);
      return [];
    }
    const data = await res.json();
    return parsePixabayVideoResponse(data);
  } catch (err) {
    console.warn(`[StockAssets] Pixabay video search failed: ${err.message}`);
    return [];
  }
}

/**
 * Download file helper with proper user-agent
 */
async function downloadFile(url, destPath) {
  const dir = path.dirname(destPath);
  fs.mkdirSync(dir, { recursive: true });

  const res = await fetch(url, {
    headers: { 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)' },
  });
  if (!res.ok) {
    throw new Error(`Failed to download ${url}: HTTP ${res.status} ${res.statusText}`);
  }

  const arrayBuffer = await res.arrayBuffer();
  fs.writeFileSync(destPath, Buffer.from(arrayBuffer));
}

/**
 * Process downloaded photo: generate 120px blur thumbnail
 */
function processPhoto(photoPath, blurPath) {
  try {
    execFileSync('ffmpeg', ['-y', '-i', photoPath, '-vf', 'scale=120:-1', blurPath], { stdio: 'pipe' });
  } catch {
    try {
      execFileSync('convert', [photoPath, '-resize', '120x', blurPath], { stdio: 'pipe' });
    } catch (err) {
      console.warn(`[StockAssets] Notice: Could not generate blur thumbnail: ${err.message}`);
    }
  }
}

/**
 * Process downloaded video with FFmpeg: trim, mute, normalize to 1080x1920
 */
function processVideo(inputPath, outputPath, duration) {
  const dir = path.dirname(outputPath);
  fs.mkdirSync(dir, { recursive: true });

  const ffmpegArgs = [
    '-y',
    '-ss', '0',
    '-i', inputPath,
  ];

  if (duration && duration > 0) {
    ffmpegArgs.push('-t', String(duration));
  }

  ffmpegArgs.push(
    '-an', // Mute audio completely
    '-vf', 'scale=1080:1920:force_original_aspect_ratio=decrease,pad=1080:1920:(ow-iw)/2:(oh-ih)/2:color=black',
    '-c:v', 'libx264',
    '-preset', 'fast',
    '-crf', '22',
    '-pix_fmt', 'yuv420p',
    outputPath
  );

  try {
    execFileSync('ffmpeg', ffmpegArgs, { stdio: 'pipe' });
  } catch (err) {
    console.warn(`[StockAssets] FFmpeg processing failed: ${err.message}. Saving original video without transcoding.`);
    fs.copyFileSync(inputPath, outputPath);
  }
}

/**
 * Resolve target destination path based on CLI options
 */
function resolveDestination(opts, fileExt, isVideo = false) {
  const cwd = process.cwd();

  // 1. Direct file or folder specified via --dest or --out
  if (opts.dest) {
    const resolved = path.resolve(cwd, opts.dest);
    // If ends with extension or looks like a file name
    if (path.extname(resolved)) {
      return {
        filePath: resolved,
        dirPath: path.dirname(resolved),
        baseName: path.basename(resolved, path.extname(resolved)),
      };
    }
    // Is directory
    const baseName = opts.name || `asset_${Date.now()}`;
    const fileName = `${baseName}.${fileExt}`;
    return {
      filePath: path.join(resolved, fileName),
      dirPath: resolved,
      baseName,
    };
  }

  // 2. Slug specified (Remotion / HyperFrames project structure)
  if (opts.slug) {
    const hasPublicDir = fs.existsSync(path.join(cwd, 'public'));
    const slugBaseDir = hasPublicDir ? path.join(cwd, 'public', opts.slug) : path.join(cwd, opts.slug);
    const targetDir = isVideo ? path.join(slugBaseDir, 'scenes') : slugBaseDir;
    const baseName = opts.name || `asset_${Date.now()}`;
    const fileName = `${baseName}.${fileExt}`;
    return {
      filePath: path.join(targetDir, fileName),
      dirPath: targetDir,
      baseName,
    };
  }

  // 3. Out-dir or fallback
  const targetDir = opts.outDir ? path.resolve(cwd, opts.outDir) : path.join(cwd, 'assets');
  const baseName = opts.name || `asset_${Date.now()}`;
  const fileName = `${baseName}.${fileExt}`;
  return {
    filePath: path.join(targetDir, fileName),
    dirPath: targetDir,
    baseName,
  };
}

async function main() {
  // Direct download mode when explicit download-url is provided
  if (opts.downloadUrl && (opts.dest || (opts.slug && opts.name) || opts.name)) {
    if (opts.type === 'photo') {
      const extMatch = opts.downloadUrl.match(/\.(png|jpg|jpeg|webp)/i);
      const ext = extMatch ? extMatch[1].toLowerCase() : 'jpg';
      const dest = resolveDestination(opts, ext, false);
      const blurPath = path.join(dest.dirPath, `${dest.baseName}_blur.jpg`);

      console.log(`[StockAssets] Downloading photo directly from ${opts.downloadUrl} to ${dest.filePath}...`);
      await downloadFile(opts.downloadUrl, dest.filePath);

      if (!opts.noBlur && !opts.preview) {
        console.log(`[StockAssets] Generating 120px blur thumbnail to ${blurPath}...`);
        processPhoto(dest.filePath, blurPath);
      }

      console.log(`[StockAssets] Photo successfully prepared:`);
      console.log(JSON.stringify({
        status: 'ready',
        type: 'photo',
        path: dest.filePath,
        blurPath: !opts.noBlur && !opts.preview ? blurPath : null,
        attribution: opts.attribution || `Photo from ${opts.provider || 'stock'}`,
        provider: opts.provider || 'direct',
      }, null, 2));
      return;
    } else {
      // Video
      const dest = resolveDestination(opts, 'mp4', true);
      const rawTempPath = path.join(dest.dirPath, `temp_${Date.now()}.mp4`);

      console.log(`[StockAssets] Downloading raw video directly to temporary file...`);
      await downloadFile(opts.downloadUrl, rawTempPath);

      console.log(`[StockAssets] Processing video via FFmpeg (trim: ${opts.duration}s, mute, 1080x1920)...`);
      processVideo(rawTempPath, dest.filePath, opts.duration);

      if (fs.existsSync(rawTempPath)) {
        try { fs.unlinkSync(rawTempPath); } catch {}
      }

      console.log(`[StockAssets] Video successfully prepared:`);
      console.log(JSON.stringify({
        status: 'ready',
        type: 'video',
        path: dest.filePath,
        attribution: opts.attribution || `Video from ${opts.provider || 'stock'}`,
        provider: opts.provider || 'direct',
      }, null, 2));
      return;
    }
  }

  if (!opts.query && !opts.queries) {
    console.log(`Usage:
  node scripts/search-stock-assets.mjs --type <photo|video> --query "<keywords>" [options]

Core Options:
  --query "<q>"         Keywords to search (supports "q1 | q2 | q3" fallbacks)
  --queries "<q1 | q2>" Alternative/fallback queries (deduplicated, ordered)
  --dest <path>         Exact output file path or directory
  --slug <slug>         Remotion slug directory (saves into public/<slug>/ or <slug>/)
  --name <name>         Output file base name (without extension)
  --preview             Download lightweight thumbnail (~30KB) for fast agent vision inspection
  --preview-dir <dir>   Batch-download top candidate previews into <dir> for quick visual comparison
  --photo-only          Exclude illustrations/vectors at the API level (Pixabay)
  --min-width <px>      Filter out candidates narrower than threshold
  --min-height <px>     Filter out candidates shorter than threshold
  --duration <sec>      Trim duration for video in seconds (default: 5)
  --provider <name>     pexels | unsplash | pixabay | wikimedia | auto (default: auto)
  --orientation <dir>   portrait | landscape | all
  --strict-orientation  Drop candidates that do not match --orientation
  --limit <num>         Number of candidates to fetch (default: 5)
  --no-blur             Skip generating blur thumbnail
  --id <asset-id>       Select specific candidate by provider ID
  --download-url <url>  Direct download from known URL
`);
    process.exit(1);
  }

  const queryList = (opts.queries || opts.query)
    .split('|')
    .map((q) => q.trim())
    .filter(Boolean);

  console.log(`[StockAssets] Searching for ${opts.type}s with ${queryList.length} query(s): ${queryList.map((q) => `"${q}"`).join(' -> ')} (provider: ${opts.provider})`);

  const seenKeys = new Set();
  let candidates = [];

  for (const q of queryList) {
    const batch = [];
    if (opts.type === 'photo') {
      if (opts.provider === 'pexels' || opts.provider === 'auto') {
        batch.push(...(await fetchPexelsPhotos(q, opts.orientation, opts.limit)));
      }
      if (opts.provider === 'unsplash' || opts.provider === 'auto') {
        batch.push(...(await fetchUnsplashPhotos(q, opts.orientation, opts.limit)));
      }
      if (opts.provider === 'pixabay' || opts.provider === 'auto') {
        batch.push(...(await fetchPixabayPhotos(q, opts.photoOnly, opts.limit)));
      }
      if (opts.provider === 'wikimedia' || (opts.provider === 'auto' && batch.length === 0)) {
        batch.push(...(await fetchWikimediaPhotos(q, opts.limit)));
      }
    } else {
      if (opts.provider === 'pexels' || opts.provider === 'auto') {
        batch.push(...(await fetchPexelsVideos(q, opts.orientation, opts.limit)));
      }
      if (opts.provider === 'pixabay' || (opts.provider === 'auto' && batch.length === 0)) {
        batch.push(...(await fetchPixabayVideos(q, opts.limit)));
      }
    }

    for (const item of batch) {
      const key = `${item.provider}:${item.id || item.downloadUrl}`;
      if (!seenKeys.has(key)) {
        seenKeys.add(key);
        candidates.push({ ...item, matchedQuery: q });
      }
    }
  }

  if (candidates.length === 0) {
    console.warn(`[StockAssets] No ${opts.type}s found matching query: "${queryList.join(' | ')}".`);
    if (!PEXELS_KEY && !PIXABAY_KEY && !UNSPLASH_KEY) {
      console.warn(`[StockAssets] Note: Commercial API keys not set. Configure ~/.agents/.env for full stock access.`);
    }
    return;
  }

  // Filter candidates mathematically by resolution if requested
  if (opts.minWidth > 0 || opts.minHeight > 0) {
    candidates = filterAssetsByResolution(candidates, opts.minWidth, opts.minHeight);
  }

  // Enforce or prioritize true orientation
  if (opts.orientation === 'portrait' || opts.orientation === 'landscape') {
    const matchesOrientation = (c) => {
      if (!c.width || !c.height) return true;
      return opts.orientation === 'portrait' ? c.height >= c.width : c.width >= c.height;
    };
    if (opts.strictOrientation) {
      candidates = candidates.filter(matchesOrientation);
    } else {
      candidates.sort((a, b) => Number(matchesOrientation(b)) - Number(matchesOrientation(a)));
    }
  }

  if (opts.previewDir) {
    const previewRoot = path.resolve(process.cwd(), opts.previewDir);
    fs.mkdirSync(previewRoot, { recursive: true });
    const top = candidates.slice(0, opts.limit);
    const saved = [];
    for (let i = 0; i < top.length; i++) {
      const item = top[i];
      const previewUrl = item.previewUrl || item.downloadUrl;
      if (!previewUrl) continue;
      const extMatch = previewUrl.match(/\.(png|jpg|jpeg|webp)/i);
      const ext = extMatch ? extMatch[1].toLowerCase() : 'jpg';
      const safeId = String(item.id || i + 1).replace(/[^a-zA-Z0-9_-]/g, '_').slice(0, 32);
      const outFile = path.join(previewRoot, `${String(i + 1).padStart(2, '0')}_${item.provider}_${safeId}.${ext}`);
      try {
        await downloadFile(previewUrl, outFile);
        saved.push({ index: i + 1, provider: item.provider, id: item.id, matchedQuery: item.matchedQuery, width: item.width, height: item.height, previewPath: outFile });
      } catch (e) {
        console.warn(`[StockAssets] Preview download failed for ${item.provider}:${item.id}: ${e.message}`);
      }
    }
    console.log(JSON.stringify({ status: 'ready', type: 'preview-batch', count: saved.length, previews: saved }, null, 2));
    return;
  }

  const selected = selectBestAsset(candidates, opts.provider, opts.id, opts.minWidth, opts.minHeight);
  console.log(`[StockAssets] Found ${candidates.length} candidate(s). Selected match from ${selected.provider}: ${selected.downloadUrl}`);

  // If destination is requested (--dest, or --slug & --name, or --name)
  const shouldDownload = Boolean(opts.dest || (opts.slug && opts.name) || (opts.outDir && opts.name));

  if (shouldDownload) {
    // If agent requested preview mode, download the lightweight previewUrl (~30KB) instead of the full multi-megabyte file
    const targetDownloadUrl = (opts.preview && selected.previewUrl) ? selected.previewUrl : selected.downloadUrl;

    if (opts.type === 'photo' || opts.preview) {
      const extMatch = targetDownloadUrl.match(/\.(png|jpg|jpeg|webp)/i);
      const ext = extMatch ? extMatch[1].toLowerCase() : 'jpg';
      const dest = resolveDestination(opts, ext, false);
      const blurPath = path.join(dest.dirPath, `${dest.baseName}_blur.jpg`);

      const logMsg = opts.preview
        ? `[StockAssets] Downloading lightweight visual preview (~30KB) to ${dest.filePath}...`
        : `[StockAssets] Downloading full photo to ${dest.filePath}...`;
      console.log(logMsg);
      await downloadFile(targetDownloadUrl, dest.filePath);

      if (!opts.noBlur && !opts.preview) {
        console.log(`[StockAssets] Generating 120px blur thumbnail to ${blurPath}...`);
        processPhoto(dest.filePath, blurPath);
      }

      console.log(`[StockAssets] ${opts.preview ? 'Preview' : 'Photo'} successfully prepared:`);
      console.log(JSON.stringify({
        status: 'ready',
        type: opts.preview ? 'preview' : 'photo',
        path: dest.filePath,
        blurPath: (!opts.noBlur && !opts.preview) ? blurPath : null,
        attribution: selected.attribution,
        provider: selected.provider,
        id: selected.id,
      }, null, 2));
    } else {
      // Full Video Download & FFmpeg Processing
      const dest = resolveDestination(opts, 'mp4', true);
      const rawTempPath = path.join(dest.dirPath, `temp_${Date.now()}.mp4`);

      console.log(`[StockAssets] Downloading raw video to temporary file...`);
      await downloadFile(selected.downloadUrl, rawTempPath);

      console.log(`[StockAssets] Processing video via FFmpeg (trim: ${opts.duration}s, mute, 1080x1920)...`);
      processVideo(rawTempPath, dest.filePath, opts.duration);

      if (fs.existsSync(rawTempPath)) {
        try { fs.unlinkSync(rawTempPath); } catch {}
      }

      console.log(`[StockAssets] Video successfully prepared:`);
      console.log(JSON.stringify({
        status: 'ready',
        type: 'video',
        path: dest.filePath,
        attribution: selected.attribution,
        provider: selected.provider,
        id: selected.id,
      }, null, 2));
    }
  } else {
    // Just display candidate metadata list for agent inspection
    console.log(JSON.stringify(candidates, null, 2));
  }
}

main().catch((err) => {
  console.error(`[StockAssets] Fatal error: ${err.message}`);
  process.exit(1);
});
