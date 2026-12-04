# Commerce Catalog API

Products, options, SKUs, specifications, categories and images over `/o/headless-commerce-admin-catalog/v1.0` (validated Dec 2025). B2B accounts, users and orders: `LIFERAY_HEADLESS_API_GUIDE.md`. Look up the catalog id, category ids and option ids on the target instance; never reuse ids from another environment.

## Rules That Avoid 404s

- **The ERC is the only reliable product identifier.** Set a unique `externalReferenceCode` when creating the product, and use `/products/by-externalReferenceCode/{ERC}` for every `PATCH`, `DELETE` and sub-resource call. The numeric-id forms return `404`.
- **Options are global.** Create them first with `POST /options` and keep the returned `id`; a product only links to them.
- **Specifications:** create global specifications with `POST /specifications` and `"facetable": true` (so the storefront can filter on them). Attach them by `PATCH`ing the product with a `productSpecifications` array — the nested `POST /productSpecifications` endpoint fails with `404`.
- **Images:** upload Base64 directly to the product with `POST /products/by-externalReferenceCode/{ERC}/images/by-base64`, always with `"neverExpire": true` (images without it disappear later). Uploading to Documents and Media and attaching by `fileEntryId` is unreliable.
- Do not copy older import scripts found in the workspace; they often use the nested specification POST or miss `facetable`.

## Product Copy

Write real copy for every product, in the import script or data file — never placeholders:

- `shortDescription`: a punchy marketing summary of about 50 words.
- `description`: a professional B2B description of about 500 words (benefits, capabilities, use cases) in basic HTML (`<p>`, `<ul>`, `<li>`, `<strong>`).

## Workflow

1. **Prerequisites:** vocabularies and categories (`/o/headless-admin-taxonomy/v1.0/taxonomy-vocabularies/{id}/taxonomy-categories`), global options, global specifications.
1. **Create the product:** `POST /products`

   ```json
   {
     "active": true,
     "catalogId": 12345,
     "description": {"en_US": "<p>~500 words of HTML</p>"},
     "externalReferenceCode": "PRODUCT-ERC-123",
     "name": {"en_US": "Example Product"},
     "productType": "simple",
     "shortDescription": {"en_US": "~50 word summary"}
   }
   ```

1. **Image:** generate it (`generate-images` skill), shrink it with Pillow, Base64 it, then:

   ```json
   {"attachment": "<base64>", "contentType": "image/jpeg", "neverExpire": true, "priority": 0, "title": {"en_US": "Main Image"}}
   ```

1. **Categories:** `PATCH /products/by-externalReferenceCode/{ERC}/categories` with `[{"id": <categoryId>}]`.
1. **Specifications:** `PATCH /products/by-externalReferenceCode/{ERC}` with `{"productSpecifications": [{"specificationKey": "print-speed", "value": {"en_US": "115 ppm"}}]}`.
1. **SKUs** — a single SKU: `PATCH` the product with `{"skus": [{"sku": "SKU-PRODUCT-ERC-123", "price": 100.0, "purchasable": true, "published": true}]}`.

## Variant SKUs

For variants (pack size, tray configuration), remove any base SKU first, then:

1. Attach the global option: `PATCH /products/by-externalReferenceCode/{ERC}` with
   `{"productOptions": [{"optionId": <global-option-id>, "name": {"en_US": "Paper Tray"}, "fieldType": "select", "required": true}]}`.
1. Add values to the **product option** it created: `POST /productOptions/{productOptionId}/productOptionValues` with `{"key": "2-trays", "name": {"en_US": "Standard"}}`.
1. Create each SKU: `POST /products/by-externalReferenceCode/{ERC}/skus` with
   `{"sku": "SKU-VARIANT-1", "price": 22000, "purchasable": true, "published": true, "skuOptions": [{"key": "paper-tray", "optionId": <productOptionId>, "optionValueId": <valueId>}]}`.

`optionId` in `skuOptions` is the **product option** id, not the global option id.

## Replacing Images

1. `GET /products/{productId}/images` — this read uses the internal `productId`, not the ERC.
1. `DELETE /attachment/{imageId}` for each, then pause briefly (~0.5 s) so the delete commits.
1. Upload again with `by-base64` (or `by-url`) and `"neverExpire": true`.
