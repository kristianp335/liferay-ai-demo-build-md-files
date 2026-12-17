# Procedural Hero Animation Guide (Pure-Code WebGL2 / Canvas / SVG)

Generate crisp, 60fps, interactive hero visuals directly inside a Liferay Fragment (`index.html`, `index.css`, `index.js`, `configuration.json`) with **zero external libraries, zero video weight, and $0 API cost**.

---

## 1. Choosing the Right Technique

| Technique | Best For | Typical Complexity |
| --- | --- | --- |
| **WebGL2 / GLSL Fragment Shader** | Stripe-style flowing liquid gradient meshes, aurora waves, glass refraction, organic noise fields | Small `<canvas>` + ~40–80 lines of GLSL; GPU-accelerated 60fps at 4K |
| **HTML5 2D Canvas** | Interactive particle constellations, neural/network graphs, data streams, orbital rings, radar/telemetry grids | Smooth mouse parallax & hover physics; automatic DPR scaling |
| **Inline SVG + CSS / SMIL** | Architectural blueprints, isometric product diagrams, glowing circuit traces, morphing waves, animated UI wireframes | Resolution-independent, tiny footprint, easy CSS token styling |

---

## 2. Mandatory Liferay Fragment Rules

1. **Read Liferay Style Book tokens at runtime (never hardcode brand hex):**
   ```js
   const styles = getComputedStyle(fragmentElement);
   const primary = styles.getPropertyValue('--primary').trim() || '#0b5fff';
   const secondary = styles.getPropertyValue('--secondary').trim() || '#6b6c7e';
   const info = styles.getPropertyValue('--info').trim() || '#2e5aac';
   const dark = styles.getPropertyValue('--dark').trim() || '#272833';
   ```
2. **Scope everything to `fragmentElement`:** Never use `document.querySelector` or global IDs — the fragment may be duplicated on a page.
3. **Respect `prefers-reduced-motion`:** Render a single static frame and skip `requestAnimationFrame` when the visitor prefers reduced motion.
4. **Pause off-screen:** Use `IntersectionObserver` to stop the `requestAnimationFrame` loop when the hero scrolls out of view, and clean up `ResizeObserver` / listeners cleanly.
5. **Respect Page Editor (`layoutMode === 'edit'`):** Render a calm static frame (or low-CPU preview) in Page Editor so dragging fragments stays snappy, and never trap pointer events (`pointer-events: none` on the background canvas; track pointer on the hero wrapper).
6. **Expose marketer controls in `configuration.json`:** Let SEs and marketers tune `animationSpeed` (`select`: Slow / Normal / Fast), `motionIntensity` (`select`: Subtle / Medium / Bold), and `pauseAnimation` (`checkbox`) live in Page Editor.

---

## 3. Liferay Fragment Blueprint (WebGL2 / Canvas Hero)

### `index.html`

```html
<section class="hero-motion-section" data-speed="${configuration.animationSpeed}" data-paused="${configuration.pauseAnimation?c}">
  <canvas class="hero-motion-canvas" aria-hidden="true"></canvas>
  <div class="hero-motion-scrim" aria-hidden="true"></div>
  <div class="container position-relative hero-motion-content">
    <h1 data-lfr-editable-id="hero-title" data-lfr-editable-type="text">
      Built for Modern Digital Experiences
    </h1>
    <p class="lead" data-lfr-editable-id="hero-subtitle" data-lfr-editable-type="rich-text">
      Deliver fast, personalized portals without sacrificing performance.
    </p>
    <a class="btn btn-primary btn-lg" href="#" data-lfr-editable-id="hero-cta" data-lfr-editable-type="link">
      Explore Platform
    </a>
  </div>
</section>
```

### `index.css`

```css
.hero-motion-section {
  position: relative;
  overflow: hidden;
  min-height: 540px;
  display: flex;
  align-items: center;
  background-color: var(--dark);
  color: var(--white);
}

.hero-motion-canvas {
  position: absolute;
  inset: 0;
  width: 100%;
  height: 100%;
  pointer-events: none;
}

.hero-motion-scrim {
  position: absolute;
  inset: 0;
  background: linear-gradient(90deg, rgba(0, 0, 0, 0.55) 0%, rgba(0, 0, 0, 0.15) 100%);
  pointer-events: none;
}

.hero-motion-content {
  z-index: 1;
  max-width: 720px;
  padding: 4rem 1rem;
}
```

### `index.js` (Lifecycle & Performance Skeleton)

> **Always wrap fragment `index.js` in an IIFE `(() => { ... })();`** — Liferay DXP renders fragment JS without a wrapping function in some modes, so a top-level `return;` throws `Uncaught SyntaxError: Illegal return statement` and stops the entire script from running.

```js
(() => {
const section = fragmentElement.querySelector('.hero-motion-section');
const canvas = fragmentElement.querySelector('.hero-motion-canvas');
if (!section || !canvas) return;

const reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
const isPaused = section.dataset.paused === 'true' || reducedMotion || layoutMode === 'edit';
const speedMap = { slow: 0.4, normal: 1.0, fast: 1.8 };
const speed = speedMap[section.dataset.speed] || 1.0;

const styles = getComputedStyle(fragmentElement);
const palette = {
  primary: styles.getPropertyValue('--primary').trim() || '#0b5fff',
  secondary: styles.getPropertyValue('--secondary').trim() || '#6b6c7e',
  info: styles.getPropertyValue('--info').trim() || '#2e5aac',
  dark: styles.getPropertyValue('--dark').trim() || '#272833',
};

const ctx = canvas.getContext('2d'); // or canvas.getContext('webgl2') with 2D fallback
let width = 0;
let height = 0;
let rafId = null;
let visible = true;
let pointer = { x: 0.5, y: 0.5 };

function resize() {
  const dpr = Math.min(window.devicePixelRatio || 1, 2);
  width = section.clientWidth;
  height = section.clientHeight;
  canvas.width = Math.max(1, Math.floor(width * dpr));
  canvas.height = Math.max(1, Math.floor(height * dpr));
  ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
}

function drawFrame(t) {
  // Replace with your chosen procedural animation (mesh, particle network, waves, etc.)
  ctx.clearRect(0, 0, width, height);
}

function tick(now) {
  if (!visible) return;
  drawFrame((now * 0.001) * speed);
  if (!isPaused) {
    rafId = requestAnimationFrame(tick);
  }
}

resize();
drawFrame(0);

if (!isPaused) {
  section.addEventListener('pointermove', (e) => {
    const rect = section.getBoundingClientRect();
    pointer.x = (e.clientX - rect.left) / Math.max(1, rect.width);
    pointer.y = (e.clientY - rect.top) / Math.max(1, rect.height);
  });

  const ro = new ResizeObserver(resize);
  ro.observe(section);

  const io = new IntersectionObserver((entries) => {
    visible = entries[0]?.isIntersecting ?? true;
    if (visible && !rafId) {
      rafId = requestAnimationFrame(tick);
    } else if (!visible && rafId) {
      cancelAnimationFrame(rafId);
      rafId = null;
    }
  });
  io.observe(section);

  rafId = requestAnimationFrame(tick);
}
})();
```

---

## 4. Design Tips for "Wow-Factor" Demos

- **Keep motion calm and ambient:** Slow, fluid motion (`0.3–0.6x` speed) looks executive and never distracts from the hero headline.
- **Cap DPR at 2:** `Math.min(window.devicePixelRatio || 1, 2)` keeps GPU usage low on 4K/Retina laptops.
- **WebGL2 fallback:** When writing a GLSL shader, always include a clean CSS gradient background on `.hero-motion-section` in case WebGL2 is unavailable.
- **Verify visually:** Test both desktop and mobile viewports, and confirm `prefers-reduced-motion` renders a polished static frame.
