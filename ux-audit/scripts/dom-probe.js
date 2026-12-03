(() => {
  const MAX_ITEMS = 15;
  const isMobile = window.innerWidth <= 480;
  const minTarget = isMobile ? 44 : 24;

  const locator = (el) => {
    const tag = el.tagName.toLowerCase();
    const id = el.id ? `#${el.id}` : '';
    const cls = typeof el.className === 'string'
      ? el.className.trim().split(/\s+/).filter(Boolean).slice(0, 2).map((c) => `.${c}`).join('')
      : '';
    const text = (el.innerText || el.getAttribute('aria-label') || '').trim().replace(/\s+/g, ' ').slice(0, 32);
    return `${tag}${id}${cls}${text ? ` "${text}"` : ''}`;
  };

  const isVisible = (el) => {
    if (!el || el.nodeType !== 1) return false;
    const style = getComputedStyle(el);
    if (style.display === 'none' || style.visibility === 'hidden' || parseFloat(style.opacity) === 0) return false;
    if (el.getAttribute('aria-hidden') === 'true') return false;
    const rect = el.getBoundingClientRect();
    if (rect.width < 1 || rect.height < 1) return false;
    if (rect.width <= 1 && rect.height <= 1 && style.overflow === 'hidden') return false;
    return true;
  };

  const parseRgb = (str) => {
    const m = str && str.match(/rgba?\((\d+),\s*(\d+),\s*(\d+)(?:,\s*([\d.]+))?\)/);
    if (!m) return null;
    return { r: +m[1], g: +m[2], b: +m[3], a: m[4] === undefined ? 1 : +m[4] };
  };

  const luminance = ({ r, g, b }) => {
    const toLin = (v) => {
      const s = v / 255;
      return s <= 0.03928 ? s / 12.92 : Math.pow((s + 0.055) / 1.055, 2.4);
    };
    return 0.2126 * toLin(r) + 0.7152 * toLin(g) + 0.0722 * toLin(b);
  };

  const contrastRatio = (c1, c2) => {
    const l1 = luminance(c1);
    const l2 = luminance(c2);
    return (Math.max(l1, l2) + 0.05) / (Math.min(l1, l2) + 0.05);
  };

  const getSolidBackground = (el) => {
    let cur = el;
    while (cur && cur.nodeType === 1) {
      const s = getComputedStyle(cur);
      if (s.backgroundImage && s.backgroundImage !== 'none') return null;
      if (s.backdropFilter && s.backdropFilter !== 'none') return null;
      const bg = parseRgb(s.backgroundColor);
      if (bg && bg.a >= 0.99) return bg;
      if (bg && bg.a > 0 && bg.a < 0.99) return null;
      cur = cur.parentElement;
    }
    return { r: 255, g: 255, b: 255, a: 1 };
  };

  const overflowElements = [];
  const smallTapTargets = [];
  const brokenImages = [];
  const unlabeledControls = [];
  const contrastIssues = [];

  const vw = document.documentElement.clientWidth;

  for (const el of document.querySelectorAll('*')) {
    if (!isVisible(el)) continue;
    const rect = el.getBoundingClientRect();
    const style = getComputedStyle(el);

    if (rect.right > vw + 2 && overflowElements.length < MAX_ITEMS) {
      overflowElements.push({ el: locator(el), right: Math.round(rect.right), viewportWidth: vw });
    }

    if (el.tagName === 'IMG' && el.complete && el.naturalWidth === 0 && brokenImages.length < MAX_ITEMS) {
      brokenImages.push({ el: locator(el), src: el.getAttribute('src') || '' });
    }

    const isInteractive = el.matches('a[href], button, input:not([type="hidden"]), select, textarea, [role="button"], [role="link"]');
    if (isInteractive) {
      const isInlineLink = el.tagName === 'A' && style.display === 'inline';
      if (!isInlineLink && (rect.width < minTarget || rect.height < minTarget) && smallTapTargets.length < MAX_ITEMS) {
        smallTapTargets.push({ el: locator(el), width: Math.round(rect.width), height: Math.round(rect.height), min: minTarget });
      }

      const hasLabel = Boolean(
        (el.innerText || '').trim() ||
        (el.getAttribute('aria-label') || '').trim() ||
        el.getAttribute('aria-labelledby') ||
        (el.getAttribute('title') || '').trim() ||
        (el.tagName === 'INPUT' && (el.getAttribute('placeholder') || el.labels?.length))
      );
      if (!hasLabel && unlabeledControls.length < MAX_ITEMS) {
        unlabeledControls.push({ el: locator(el) });
      }
    }

    const hasDirectText = Array.from(el.childNodes).some((n) => n.nodeType === 3 && n.textContent.trim().length > 0);
    if (hasDirectText && contrastIssues.length < MAX_ITEMS) {
      const fg = parseRgb(style.color);
      const bg = getSolidBackground(el);
      if (fg && fg.a >= 0.99 && bg) {
        const size = parseFloat(style.fontSize) || 16;
        const weight = parseInt(style.fontWeight, 10) || 400;
        const isLarge = size >= 24 || (size >= 18.66 && weight >= 700);
        const threshold = isLarge ? 3.0 : 4.5;
        const ratio = contrastRatio(fg, bg);
        if (ratio < threshold) {
          contrastIssues.push({ el: locator(el), ratio: Number(ratio.toFixed(2)), required: threshold, fontSize: Math.round(size) });
        }
      }
    }
  }

  return {
    viewport: {
      width: vw,
      height: window.innerHeight,
      scrollWidth: document.documentElement.scrollWidth,
      overflowX: document.documentElement.scrollWidth > vw + 1
    },
    summary: {
      overflowElements: overflowElements.length,
      smallTapTargets: smallTapTargets.length,
      brokenImages: brokenImages.length,
      unlabeledControls: unlabeledControls.length,
      contrastIssues: contrastIssues.length
    },
    overflowElements,
    smallTapTargets,
    brokenImages,
    unlabeledControls,
    contrastIssues
  };
})();
