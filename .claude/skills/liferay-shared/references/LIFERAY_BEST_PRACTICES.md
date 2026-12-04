# Liferay Best Practices (All Skills)

Paths are relative to `.claude/skills/`; `rules/` means `liferay-shared/rules/`.

## Look Up Facts, Do Not Guess

Before using a constant, feature flag, page type, OAuth scope or client extension type, check the rule catalog in `liferay-shared/rules/`:

| Need | Card |
| --- | --- |
| Client extension `type` values and which may share a project | `client-extension-types.md` |
| Feature flag keys and defaults | `feature-flags-catalog.md` |
| What anonymous visitors can see | `guest-access.md` |
| Headless API base paths, flags, scopes | `headless-apis.md` |
| OAuth scope strings | `oauth-scopes.md` |
| Object action triggers and executors | `object-actions-catalog.md` |
| Page and template types | `page-types.md` |
| Site initializer tree format | `site-initializer-format.md` |

When the `liferay-mcp` server is connected, confirm endpoints and payloads against the live instance (`liferay-mcp/SKILL.md`).

A Site Initializer (`liferay-demo-site-initializer`) is opt-in only: build one only when the user asks for a packaged, repeatable site.

## Reuse Before Building

Check `.claude/` for a ready-made implementation first. `.claude/ef-header/` is a complete site header (navigation, mega menus, search, login, mobile menu) to copy and rebrand (`liferay-ui-fragments/references/LIFERAY_FRAGMENT_DEVELOPMENT_GUIDE.md` → "Reusing the Bundled Header").

## Workspace

Never rename the Liferay workspace root folder (usually `liferay` or similar, created by `blade init`). Gradle tooling expects its name and layout (`modules/`, `configs/`, `client-extensions/`).

## Fragments and Client Extensions Are Separate

- **Fragment collections** are zipped and imported at Site Builder → Page Fragments (`liferay-ui-fragments/references/LIFERAY_FRAGMENT_DEVELOPMENT_GUIDE.md`).
- **Client extensions** live in `client-extensions/` and deploy differently on a local bundle and on Liferay PaaS (`liferay-admin/references/LIFERAY_DEPLOYMENT_GUIDE.md`).
- Never put a client extension and a fragment collection in the same zip.

## Assets and Research

- Generate images and fragment thumbnails with the `generate-images` skill.
- For JavaScript-heavy sites where a plain web fetch misses content, capture the rendered DOM with the `playwright-scraper` skill.

## Localized Nested Web Content (FreeMarker)

Inside a Web Content template, `<@liferay_journal["journal-article"]>` renders the nested article in **its own** default language, not the visitor's. Pass the active locale so the language selector works:

```freemarker
<@liferay_journal["journal-article"]
    articleId = article.getArticleId()
    ddmTemplateKey = tpl
    groupId = article.getGroupId()
    languageId = locale.toString()
/>
```

`themeDisplay.getLanguageId()` works too.
