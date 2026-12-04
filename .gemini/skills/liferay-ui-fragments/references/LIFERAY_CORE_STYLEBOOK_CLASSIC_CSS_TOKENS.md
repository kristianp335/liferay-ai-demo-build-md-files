# Classic Theme CSS Tokens

These CSS variables are **always defined** on any page using the Classic theme (or a theme based on it). Site administrators set their values through a **Style Book**, so reference them directly (`color: var(--primary);`) and never redefine them in fragment or global CSS.

Map your fragment's **color** variables to these tokens so the brand follows the style book. Handle layout, spacing and padding yourself rather than through the tokens.

```css
--my-fragment-accent: var(--primary);
```

The values below are the Classic defaults. Style book token names (the JSON keys) differ from these CSS variable names; see `THEME_AND_DESIGN_GUIDE.md` before writing a style book.

## Colors

| Token | Default |
| --- | --- |
| `--primary` | `#0b5fff` |
| `--secondary` | `#6b6c7e` |
| `--success` | `#287d3c` |
| `--info` | `#2e5aac` |
| `--warning` | `#b95000` |
| `--danger` | `#da1414` |
| `--light` / `--lighter` | `#f1f2f5` / `#f7f8f9` |
| `--dark` | `#272833` |
| `--white` / `--black` | `#fff` / `#000` |
| `--body-bg` / `--body-color` | `#fff` / `#1c1c24` |
| `--text-muted` | `#a7a9bc` |
| `--brand-color-1` … `--brand-color-4` | `#0b5fff`, `#6b6c7e`, `#2e5aac`, `#30313f` |
| `--gray-100` … `--gray-900` | `#f7f8f9`, `#f1f2f5`, `#e7e7ed`, `#cdced9`, `#a7a9bc`, `#6b6c7e`, `#495057`, `#393a4a`, `#272833` |
| `--gray-dark` | `#393a4a` |

## Buttons

| Token | Default |
| --- | --- |
| `--btn-primary-background-color` / `-border-color` / `-color` | `#0b5fff` / `#0b5fff` / `#fff` |
| `--btn-primary-hover-background-color` / `-hover-border-color` / `-hover-color` | `#0053f0` / `transparent` / `#fff` |
| `--btn-secondary-background-color` / `-border-color` / `-color` | `#fff` / `#cdced9` / `#6b6c7e` |
| `--btn-secondary-hover-background-color` / `-hover-border-color` / `-hover-color` | `#f7f8f9` / `#cdced9` / `#272833` |
| `--btn-outline-primary-color` / `-border-color` | `#0b5fff` / `#0b5fff` |
| `--btn-outline-primary-hover-background-color` / `-hover-border-color` / `-hover-color` | `#f0f5ff` / `#0b5fff` / `#0b5fff` |
| `--btn-outline-secondary-color` / `-border-color` | `#6b6c7e` / `#cdced9` |
| `--btn-outline-secondary-hover-background-color` / `-hover-border-color` / `-hover-color` | `rgba(39, 40, 51, 0.03)` / `transparent` / `#272833` |
| `--btn-link-color` / `--btn-link-hover-color` | `#0b5fff` / `#004ad7` |

## Typography

| Token | Default |
| --- | --- |
| `--font-family-base`, `--font-family-sans-serif` | system UI stack (`system-ui, -apple-system, 'Segoe UI', Roboto, …`) |
| `--font-family-monospace` | `SFMono-Regular, Menlo, Monaco, Consolas, …` |
| `--font-size-base` / `-sm` / `-lg` | `0.875rem` / `0.875rem` / `1.125rem` |
| `--h1-font-size` … `--h6-font-size` | `1.625rem`, `1.375rem`, `1.1875rem`, `1rem`, `0.875rem`, `0.8125rem` |
| `--display1-size` … `--display4-size` (weight `300`) | `6rem`, `5.5rem`, `4.5rem`, `3.5rem` |
| `--font-weight-lighter` / `-light` / `-normal` / `-semi-bold` / `-bold` / `-bolder` | `lighter` / `300` / `400` / `600` / `700` / `900` |
| `--lead-font-size` / `--lead-font-weight` | `1.25rem` / `300` |
| `--blockquote-font-size` | `1.25rem` |

## Layout and Effects

| Token | Default |
| --- | --- |
| `--spacer-0` … `--spacer-10` | `0`, `0.25rem`, `0.5rem`, `1rem`, `1.5rem`, `3rem`, `4.5rem`, `6rem`, `7.5rem`, `9rem`, `10rem` |
| `--container-max-sm` / `-md` / `-lg` / `-xl` | `540px` / `720px` / `960px` / `1248px` |
| `--border-radius-sm` / (base) / `-lg` / `-circle` / `--rounded-pill` | `0.1875rem` / `0.25rem` / `0.375rem` / `50%` / `50rem` |
| `--box-shadow-sm` / (base) / `-lg` | `0 .125rem .25rem rgba(0,0,0,.075)` / `0 .5rem 1rem rgba(0,0,0,.15)` / `0 1rem 3rem rgba(0,0,0,.175)` |
| `--transition-fade` / `--transition-collapse` | `opacity .15s linear` / `height .35s ease` |
| `--aspect-ratio-16-to-9` / `-4-to-3` / `-8-to-3` | `56.25%` / `75%` / `37.5%` |
