---
name: liferay-ui-fragments
description: Expert guidance for building, styling, and configuring Liferay fragments. Focuses on HTML/CSS/JS, styling with CSS tokens, and making content editable.
---

# Liferay UI Fragments

Always read **[LIFERAY_FRAGMENT_DEVELOPMENT_GUIDE.md](references/LIFERAY_FRAGMENT_DEVELOPMENT_GUIDE.md)** and **[LIFERAY_CORE_STYLEBOOK_CLASSIC_CSS_TOKENS.md](references/LIFERAY_CORE_STYLEBOOK_CLASSIC_CSS_TOKENS.md)** before writing any fragment CSS.

> **Mandatory Style Book Rule:** Never hardcode brand hex colors in fragment CSS or inline brand SVG fills. Always map brand, button, link, text, and surface colors to Liferay Classic Style Book CSS tokens (`var(--primary)`, `var(--secondary)`, `var(--info)`, `var(--btn-primary-background-color)`, `var(--dark)`, `var(--light)`, `var(--white)`, etc.) and never redefine those token variables in fragment CSS. Create/apply (or document) the matching site Style Book so the entire brand can be changed live from Design → Style Books.

Then read only what the task needs:

| Task | Read |
| --- | --- |
| Adding `configuration.json` fields | [FRAGMENT_LFR_CONFIGURATION_TYPES.md](references/FRAGMENT_LFR_CONFIGURATION_TYPES.md) |
| Making content editable, drop zones | [FRAGMENT_LFR_EDITABLE_TYPES.md](references/FRAGMENT_LFR_EDITABLE_TYPES.md) |
| Colors and brand tokens | [LIFERAY_CORE_STYLEBOOK_CLASSIC_CSS_TOKENS.md](references/LIFERAY_CORE_STYLEBOOK_CLASSIC_CSS_TOKENS.md) |
| A form that saves to an Object | [MANAGE_FORM_CONTAINERS_GUIDE.md](references/MANAGE_FORM_CONTAINERS_GUIDE.md) |
| A custom form input fragment | [LIFERAY_FORM_FRAGMENT_GUIDE.md](references/LIFERAY_FORM_FRAGMENT_GUIDE.md) |
| themeCSS, style books, master pages, site wide fonts | [THEME_AND_DESIGN_GUIDE.md](references/THEME_AND_DESIGN_GUIDE.md) |
| A site header | Copy `.agents/ef-header/` (see the development guide → "Reusing the Bundled Header") |
| Animated hero backgrounds (WebGL2/Canvas/SVG or Veo 3.1 video heroes) | the `generate-hero-motion` skill |
