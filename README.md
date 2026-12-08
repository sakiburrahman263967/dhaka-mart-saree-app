# Dhaka Mart Saree App

Saree shopping app for [Dhaka Mart](https://dhakamart.fashion) — Android-first,
light-red neumorphism theme, old-classic vibe (deep classic red + gold accents).

Built in Kotlin + Jetpack Compose with a Rust core (JNI). GitHub Actions builds
the arm64 APK and auto-releases it on every push to `main` — see the master
prompt, Section 2.1. **Do not build this in AI Studio** (web-only, cannot make an APK).

| Layer | Technology |
|---|---|
| App UI | Kotlin + Jetpack Compose, Rust core via JNI (Android APK) |
| API server | Rust + Axum (`api/`) — `cargo run` |
| Scraper | Python 3 (`api/scrape_products.py`) — the scraper stays Python; only the server is Rust |
| Data | Real products scraped from the live website — no invented products |

## Files

| File | What it is |
|---|---|
| `Dhaka-Mart-Saree-App-Master-Prompt.md` | Copy-paste master prompt: full app spec (32 screens, 7 flows, theme tokens, wireframes, MVP vs Phase 2). Paste into any AI tool. |
| `Dhaka-Mart-Saree-App-Addendum-Video-Slider-API.md` | Addendum: hero video as 1st slider, section images link to their sections, API contract. |
| `Dhaka-Mart-Saree-App-Figma-Spec-2026-12-08.pdf` | Figma spec (12 pages). |
| `Dhaka-Mart-Products-Real-Data-2026-12-08.xlsx` | 59 real products: name, category, colour, fabric, price, SKU, tag/barcode, stock, image + product links. |
| `saree-app-images/` | 12 real product photos (the images from the zip). |
| `saree-app-assets/` | Logo, favicon, banner, og-image, section + category images, payment logos — all from dhakamart.fashion. |
| `api/` | Rust API server + scraper + `products.json` / `categories.json`. See `api/README.md`. |

## Quick start

```sh
cd api
cargo run        # API on http://localhost:3000
```

## Notes

- Home hero video (YouTube) is the 1st slider: autoplay, muted, loop; tap for sound/fullscreen.
- Section tiles (Category, Occasion, Best Seller, New In) open their section on tap.
- One product (Magenta Viscose Silk Kashmiri Kani) returns HTTP 500 on the live site,
  so it is not in the Excel — see the Notes sheet.
- 7 products have no fabric listed on their page, so fabric is left blank — not guessed.
- Stock is "Add to Cart available" = In Stock; the page schema wrongly shows
  OutOfStock — verify with the shop.
