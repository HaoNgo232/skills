/**
 * Pure parsing and selection functions for stock assets (Photos & Videos)
 */

export function parseAssetCliArgs(args) {
  const options = {};

  for (let i = 0; i < args.length; i++) {
    const arg = args[i];
    if (arg.startsWith('--')) {
      const key = arg.slice(2);
      const val = args[i + 1] && !args[i + 1].startsWith('--') ? args[++i] : 'true';

      if (key === 'type' && (val === 'photo' || val === 'video')) {
        options.type = val;
      } else if (key === 'query') {
        options.query = val;
      } else if (key === 'queries') {
        options.queries = val;
      } else if (key === 'slug') {
        options.slug = val;
      } else if (key === 'name') {
        options.name = val;
      } else if (key === 'dest' || key === 'out') {
        options.dest = val;
      } else if (key === 'out-dir') {
        options.outDir = val;
      } else if (key === 'provider' && ['pexels', 'unsplash', 'pixabay', 'wikimedia', 'auto'].includes(val)) {
        options.provider = val;
      } else if (key === 'orientation' && ['portrait', 'landscape', 'all'].includes(val)) {
        options.orientation = val;
      } else if (key === 'duration') {
        options.duration = Number(val) || 5;
      } else if (key === 'limit') {
        options.limit = Number(val) || 5;
      } else if (key === 'id') {
        options.id = val;
      } else if (key === 'download-url') {
        options.downloadUrl = val;
      } else if (key === 'attribution') {
        options.attribution = val;
      } else if (key === 'env') {
        options.env = val;
      } else if (key === 'no-blur') {
        options.noBlur = true;
      } else if (key === 'preview') {
        options.preview = true;
      } else if (key === 'preview-dir') {
        options.previewDir = val;
      } else if (key === 'strict-orientation') {
        options.strictOrientation = true;
      } else if (key === 'photo-only') {
        options.photoOnly = true;
      } else if (key === 'min-width') {
        options.minWidth = Number(val) || 0;
      } else if (key === 'min-height') {
        options.minHeight = Number(val) || 0;
      }
    }
  }

  return {
    type: options.type || 'photo',
    query: options.query || '',
    queries: options.queries || '',
    slug: options.slug,
    name: options.name,
    dest: options.dest,
    outDir: options.outDir,
    provider: options.provider || 'auto',
    orientation: options.orientation || (options.type === 'video' ? 'portrait' : 'all'),
    strictOrientation: Boolean(options.strictOrientation),
    duration: options.duration || 5,
    limit: options.limit || 5,
    id: options.id,
    downloadUrl: options.downloadUrl,
    attribution: options.attribution,
    env: options.env,
    noBlur: Boolean(options.noBlur),
    preview: Boolean(options.preview),
    previewDir: options.previewDir,
    photoOnly: Boolean(options.photoOnly),
    minWidth: Number(options.minWidth) || 0,
    minHeight: Number(options.minHeight) || 0,
  };
}

export function parsePexelsPhotoResponse(data) {
  if (!data || !Array.isArray(data.photos)) return [];

  return data.photos
    .map((p) => {
      const src = p.src || {};
      const downloadUrl = src.large2x || src.original || src.large || src.medium;
      if (!downloadUrl) return null;

      return {
        provider: 'pexels',
        type: 'photo',
        id: p.id,
        downloadUrl,
        previewUrl: src.medium || src.small,
        width: p.width,
        height: p.height,
        creator: p.photographer || 'Pexels Photographer',
        creatorUrl: p.photographer_url || null,
        pageUrl: p.url,
        attribution: `Photo by ${p.photographer || 'Pexels Photographer'} on Pexels (${p.url})`,
      };
    })
    .filter(Boolean);
}

export function parsePixabayPhotoResponse(data) {
  if (!data || !Array.isArray(data.hits)) return [];

  return data.hits
    .map((h) => {
      const downloadUrl = h.largeImageURL || h.webformatURL;
      if (!downloadUrl) return null;

      return {
        provider: 'pixabay',
        type: 'photo',
        id: h.id,
        downloadUrl,
        previewUrl: h.webformatURL || h.previewURL,
        title: h.tags,
        width: h.imageWidth,
        height: h.imageHeight,
        creator: h.user || 'Pixabay Creator',
        pageUrl: h.pageURL,
        attribution: `Image by ${h.user || 'Pixabay Creator'} from Pixabay (${h.pageURL})`,
      };
    })
    .filter(Boolean);
}

export function parseWikimediaResponse(data) {
  if (!data || !data.query || !data.query.pages) return [];

  const pages = Object.values(data.query.pages);
  const results = [];

  for (const page of pages) {
    const info = page.imageinfo?.[0];
    if (!info) continue;

    // Reject non-image mime types cleanly without regex drift
    if (info.mime && !info.mime.startsWith('image/')) continue;

    const downloadUrl = info.url || info.thumburl;
    if (!downloadUrl) continue;

    results.push({
      provider: 'wikimedia',
      type: 'photo',
      id: page.title,
      downloadUrl,
      previewUrl: info.thumburl || info.url,
      title: page.title,
      width: info.width || 0,
      height: info.height || 0,
      pageUrl: info.descriptionurl || info.descriptionshorturl,
      attribution: `Image from Wikimedia Commons: ${page.title}`,
    });
  }

  return results;
}

export function parsePexelsVideoResponse(data, preferredOrientation = 'portrait') {
  if (!data || !Array.isArray(data.videos)) return [];

  return data.videos
    .map((v) => {
      const files = v.video_files || [];
      const sorted = [...files].sort((a, b) => (b.width || 0) - (a.width || 0));

      const targetFile =
        sorted.find((f) => f.width === 1080 && f.height === 1920) ||
        sorted.find((f) => (preferredOrientation === 'portrait' ? (f.height || 0) > (f.width || 0) : true)) ||
        sorted.find((f) => f.quality === 'hd' && f.file_type === 'video/mp4') ||
        sorted[0];

      if (!targetFile?.link) return null;

      return {
        provider: 'pexels',
        type: 'video',
        id: v.id,
        downloadUrl: targetFile.link,
        previewUrl: v.image,
        width: targetFile.width || v.width,
        height: targetFile.height || v.height,
        duration: v.duration,
        creator: v.user?.name || 'Pexels Videographer',
        creatorUrl: v.user?.url || null,
        pageUrl: v.url,
        attribution: `Video by ${v.user?.name || 'Pexels Videographer'} on Pexels (${v.url})`,
      };
    })
    .filter(Boolean);
}

export function parsePixabayVideoResponse(data) {
  if (!data || !Array.isArray(data.hits)) return [];

  return data.hits
    .map((h) => {
      const v = h.videos?.large || h.videos?.medium || h.videos?.small || h.videos?.tiny;
      if (!v?.url) return null;

      const width = v.width || h.videos?.medium?.width || h.videos?.small?.width || 0;
      const height = v.height || h.videos?.medium?.height || h.videos?.small?.height || 0;
      const previewUrl = h.videos?.medium?.thumbnail || h.videos?.small?.thumbnail || h.userImageURL || undefined;

      return {
        provider: 'pixabay',
        type: 'video',
        id: h.id,
        downloadUrl: v.url,
        previewUrl,
        title: h.tags,
        width,
        height,
        duration: h.duration,
        creator: h.user || 'Pixabay Videographer',
        pageUrl: h.pageURL,
        attribution: `Video by ${h.user || 'Pixabay Videographer'} from Pixabay (${h.pageURL})`,
      };
    })
    .filter(Boolean);
}

export function parseUnsplashPhotoResponse(data) {
  if (!data || !Array.isArray(data.results)) return [];

  return data.results
    .map((p) => {
      const urls = p.urls || {};
      const downloadUrl = urls.regular || urls.full || urls.small || urls.raw;
      if (!downloadUrl) return null;

      const title = p.description || p.alt_description || undefined;
      const creator = p.user?.name || 'Unsplash Photographer';
      const pageUrl = p.links?.html || null;

      return {
        provider: 'unsplash',
        type: 'photo',
        id: p.id,
        downloadUrl,
        previewUrl: urls.small || urls.thumb,
        title,
        width: p.width,
        height: p.height,
        creator,
        creatorUrl: p.user?.links?.html || null,
        pageUrl,
        attribution: `Photo by ${creator} on Unsplash (${pageUrl || 'https://unsplash.com'})`,
      };
    })
    .filter(Boolean);
}

export function filterAssetsByResolution(assets, minWidth = 0, minHeight = 0) {
  if (!assets || assets.length === 0) return [];
  if (minWidth <= 0 && minHeight <= 0) return assets;

  const filtered = assets.filter((a) => {
    const w = a.width || 0;
    const h = a.height || 0;
    if (minWidth > 0 && w > 0 && w < minWidth) return false;
    if (minHeight > 0 && h > 0 && h < minHeight) return false;
    return true;
  });

  // If filtering was too strict and eliminated everything, fallback to original to prevent hard stop
  return filtered.length > 0 ? filtered : assets;
}

export function selectBestAsset(assets, preferredProvider = 'auto', targetId = undefined, minWidth = 0, minHeight = 0) {
  if (!assets || assets.length === 0) return null;

  const candidatePool = filterAssetsByResolution(assets, minWidth, minHeight);

  if (targetId !== undefined && targetId !== null && targetId !== '') {
    const matched = candidatePool.find((a) => String(a.id) === String(targetId));
    if (matched) return matched;
  }

  if (preferredProvider !== 'auto') {
    const matched = candidatePool.find((a) => a.provider === preferredProvider);
    if (matched) return matched;
  }

  return (
    candidatePool.find((a) => a.provider === 'pexels') ||
    candidatePool.find((a) => a.provider === 'unsplash') ||
    candidatePool.find((a) => a.provider === 'pixabay') ||
    candidatePool[0]
  );
}
