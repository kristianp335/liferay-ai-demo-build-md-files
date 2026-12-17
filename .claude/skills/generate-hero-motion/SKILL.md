---
name: generate-hero-motion
description: Create impressive hero background videos and computer-generated hero animations for Liferay DXP pages using only Google tools (zero 3rd-party services) — pure-code WebGL2/Canvas/SVG interactive animations (zero API cost) and Nano Banana + Google Veo 3.1 looping hero videos (needs GEMINI_API_KEY). Use when asked for animated heroes, video heroes, Stripe/Apple-style background motion, flowing shaders, particle/data-flow canvases, or cinematic hero loops.
---

# Generate Hero Motion (Google-Only)

Pick the approach by visual style (and always state the choice so the user can override for cost vs. visual impact):

| Hero Visual Style | Recommended Approach | Cost / Keys | Reference |
| --- | --- | --- | --- |
| Abstract, fintech, SaaS, AI/data-flow, flowing gradient mesh, glowing wireframes, interactive particle field, animated SVG diagrams | **Pure-code WebGL2 / HTML5 Canvas / inline SVG** written directly into a Liferay Fragment | **$0** (no API key, zero external libs) | [PROCEDURAL_HERO_ANIMATION_GUIDE.md](references/PROCEDURAL_HERO_ANIMATION_GUIDE.md) |
| Photorealistic or cinematic footage (people, architecture, nature, physical products, aerials, macro shots) | **Google `models/gemini-omni-1.2-flash`** (`client.interactions.create`, `v1beta`, `response_modalities=['video']`) — or Veo 3.1 where enabled | Requires `GEMINI_API_KEY` + `google-genai` | [VEO_HERO_VIDEO_GUIDE.md](references/VEO_HERO_VIDEO_GUIDE.md) |

## Liferay Fragment & Delivery Rules

- **Style Book aware:** Procedural animations MUST read brand colors from Liferay CSS tokens (`getComputedStyle(fragmentElement).getPropertyValue('--primary')`, `--secondary`, `--info`, `--dark`) rather than hardcoding hex colors.
- **Scoped & safe in Page Editor:** Scope all DOM queries to `fragmentElement`, pause animation loops with `IntersectionObserver` when off-screen, respect `prefers-reduced-motion: reduce`, and keep Page Editor edits lightweight (`layoutMode === 'edit'`).
- **Video delivery:** Primary — compress to muted web MP4 + WebP poster (`ffmpeg`) and upload to **Liferay Documents & Media** (configured via fragment `configuration.json` fields). Fallback — bundle a `< 3 MB` MP4 + poster in the fragment collection's `resources/` folder (`[resources:hero.mp4]`) for portable zips and Site Initializers.
- **Readability first:** Always place a dark/light contrast scrim over animated or video backgrounds so hero headings and CTAs meet WCAG AA contrast.
