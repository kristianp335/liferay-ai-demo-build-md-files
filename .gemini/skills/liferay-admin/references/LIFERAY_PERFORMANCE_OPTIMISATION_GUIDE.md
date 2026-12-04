# Lighthouse Performance for Liferay Pages

Lessons from taking a fragment-built Liferay site to 90+ Lighthouse scores. For server-side slowness (slow SQL, JVM, caches) use `GLOWROOT_PERFORMANCE_GUIDE.md` instead.

## LCP

- The hero fragment's LCP element was delayed by render-blocking stylesheets, not by its own size (about 5,800 ms of render delay). Put the hero's critical CSS in a `<style>` block inside the fragment HTML, with **hard-coded values** rather than theme token `var(--…)` lookups.
- Inline critical SVGs (logo, hero art) in the fragment HTML instead of external files or base64 data URLs.
- For a raster LCP image: `fetchpriority="high"`, `loading="eager"`, `decoding="async"`, and a sensibly sized file.

## CLS

- Give every image `width`/`height` or `aspect-ratio`, and reserve space for dynamic content with `min-height`. This took CLS from 0.36 to under 0.1.
- `contain: layout style` (or `layout style paint`) on major sections helped, but removing it everywhere at once caused regressions; apply it to specific containers and measure.

## JavaScript

- Remove `console.*` calls from production fragments.
- Replace polling loops (`setInterval` every 2 s for a mega menu) with `MutationObserver` or events. Keep unavoidable intervals at sane minimums (carousels ≥ 3 s, live data ≥ 15 s).
- Skip heavy initialization in the Page Editor (`has-edit-mode-menu`).

## Global CSS and JS Client Extensions

Load non-critical global JS asynchronously, at low priority, and keep it across SPA navigations:

```yaml
my-global-js:
  name: My Global JS
  type: globalJS
  url: js/global.js
  async: true
  data-senna-track: permanent
  fetchpriority: low
```

Use `font-display: swap` for web fonts, and prefer simple opacity transitions to complex animations.

## Measure

Run Lighthouse (mobile) before and after each change, on the live page signed out, and compare LCP, CLS and total blocking time rather than only the overall score.
