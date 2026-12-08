# Dhaka Mart Saree App — Addendum: Home Video Slider, Section Deep-Links, API Integration & Rust Stack

Addendum to the Figma spec (`Dhaka-Mart-Saree-App-Figma-Spec-2026-12-08.pdf`).
Everything here is verified against the live website on 2026-12-08.
Nothing is invented — anything not verifiable is marked "to confirm".

---

## 1. Home hero slider — the website's video is Slide 1

The website homepage hero is an embedded YouTube video. The app's home
slider copies that exactly: **Slide 1 is the video, not an image.**

### 1.1 The real video (verified from the live homepage HTML)

| Item | Value |
|---|---|
| YouTube video ID | `4t-V3O0g6Lg` |
| Watch URL | `https://www.youtube.com/watch?v=4t-V3O0g6Lg` |
| Embed URL (same parameters as the website) | `https://www.youtube.com/embed/4t-V3O0g6Lg?autoplay=1&mute=1&loop=1&playlist=4t-V3O0g6Lg&controls=0&modestbranding=1&rel=0&showinfo=0&playsinline=1&fs=0&disablekb=1&iv_load_policy=3&cc_load_policy=0` |
| Channel | `@DhakaMartFashion` (`https://www.youtube.com/@DhakaMartFashion`) |
| Poster / thumbnail (downloaded) | `saree-app-assets/hero-video-thumbnail.jpg` (1280 × 720, from `i.ytimg.com/vi/4t-V3O0g6Lg/maxresdefault.jpg`) |

### 1.2 Behaviour of Slide 1

- **Autoplay, muted, loop** — exactly like the website (`autoplay=1&mute=1&loop=1`).
- **Tap the video** → unmutes and opens the player with sound, with
  fullscreen available. Tapping again (or closing) returns to the muted
  inline loop.
- **Pause when scrolled away** — the video pauses as soon as the hero
  slider leaves the viewport (or another tab is opened), and resumes
  muted when it comes back. It must never keep playing audio in the
  background.
- **Data saver:** on mobile data (not Wi-Fi) the video does NOT autoplay;
  it shows the poster image with a play button instead. The user taps to
  play. (To confirm with the shop whether they want this rule.)
- **Slide indicator:** dots under the slider; the video slide's dot is
  the same as the others — no special treatment in the UI.

### 1.3 Slides 2+ — collection banners (images)

After the video slide, the slider continues with image banners. Each
banner has a title + one CTA button, and tapping it opens the matching
category screen (same deep-link rules as §2).

| Slide | Title | CTA | Image file (in `saree-app-assets/`) | Opens |
|---|---|---|---|---|
| 2 | Sale — up to 40% off | Shop Sale | `section-bridal-heritage-1.jpg` (or a sale banner supplied by the shop — to confirm) | Sale listing (see §2 note) |
| 3 | New In | Shop New | `category-new-in.jpg` | `/category/new-in` |
| 4 | Bridal Heritage | Shop Bridal | `section-bridal-heritage-1.jpg` | `/category/bridal` |
| 5 | Kanchipuram Saree | Shop Now | `section-kanchipuram-1.jpg` | `/category/kanchipuram-saree` |

Notes:

- The website advertises "Sale up to 40% off" in its header/nav, but
  there is **no verified sale category URL** on the site — the sale slide
  needs a target from the shop (a sale category, a filtered product list
  with discounted prices, or a sale landing page). **To confirm.**
- Banner images are the website's own section/category images. If the
  shop supplies new campaign banners, swap the files — the slider reads
  them from the app's asset bundle, not from a URL.

### 1.4 Video fallback

If the YouTube embed fails to load (no internet, YouTube blocked, or the
video is removed):

1. Show `hero-video-thumbnail.jpg` as a still hero image in Slide 1.
2. Show a small "Tap to retry" button on the image.
3. If the video itself has been removed/privated on YouTube, the slide
   falls back permanently to the still image until the next app update
   (the video ID is a remote-config value — see §3.5).

---

## 2. Section tiles — every home section is an image, and tapping it goes to that section

Home screen sections are image tiles (the website's own section and
category images from `saree-app-assets/`). **Tapping a tile always
navigates** — no tile is decorative.

### 2.1 Deep-link route table

App routes use the same slugs as the website's category URLs, so a tile
and the website always agree.

| Home section / tile | Tile image | Target screen | App route | Website URL |
|---|---|---|---|---|
| Shop by Category — Saree | `category-kanchipuram.jpg`* | Category grid | `/category/saree` | `dhakamart.fashion/category/saree` |
| Kanchipuram | `section-kanchipuram-2.jpg` | Category grid | `/category/kanchipuram-saree` | `…/category/kanchipuram-saree` |
| Katan | (product image via API) | Category grid | `/category/katan-saree` | `…/category/katan-saree` |
| Jamdani | (product image via API) | Category grid | `/category/jamdani-saree` | `…/category/jamdani-saree` |
| Georgette | (product image via API) | Category grid | `/category/georgette-saree` | `…/category/georgette-saree` |
| Kashmiri Kani | (product image via API) | Category grid | `/category/kashmiri-kani-saree` | `…/category/kashmiri-kani-saree` |
| Khaddi | `category-khaddi.jpg` | Category grid | `/category/khaddi-saree` | `…/category/khaddi-saree` |
| Inspired Gadwal | `section-inspired-gadwal-2.jpg` | Category grid | `/category/inspired-gadwal-saree` | `…/category/inspired-gadwal-saree` |
| Bridal | `section-bridal-heritage-2.jpg` | Category grid | `/category/bridal` | `…/category/bridal` |
| Party Saree | `category-party-wear.jpg` | Category grid | `/category/party-saree` | `…/category/party-saree` |
| Bridal Dupatta | (product image via API) | Category grid | `/category/bridal-dupatta` | `…/category/bridal-dupatta` |
| Dress | `category-dress.jpg` | Category grid | `/category/dress` | `…/category/dress` |
| New In | `category-new-in.jpg` | Category grid | `/category/new-in` | `…/category/new-in` |
| Shop by Occasion — Wedding | `section-bridal-heritage-1.jpg` | Category grid | `/category/bridal` | `…/category/bridal` |
| Shop by Occasion — Party | `category-party-wear.jpg` | Category grid | `/category/party-saree` | `…/category/party-saree` |
| Best Sellers | (top product images via API) | Product list | `/best-sellers` (app-only; sorted by API order — see §3) | — |
| Festive Edit | `section-ethnic-haven-1.jpg` | Category grid | `/category/saree` + "Festive" filter (to confirm) | — |
| Boutique Paradise | `section-boutique-paradise-1.jpg` | Category grid | `/category/saree` (to confirm — no separate boutique category URL found) | — |
| Ethnic Haven | `section-ethnic-haven-2.jpg` | Category grid | `/category/saree` (to confirm) | — |
| Outlets | (outlet photo / map tile) | Outlets list | `/outlets` | `dhakamart.fashion/outlets` |

\* The website has no separate "Saree" category tile image; use a
Kanchipuram product image from the API for the Saree tile, or the
`category-kanchipuram.jpg` file as a placeholder until the shop supplies
one.

### 2.2 Slugs that must NOT be deep-linked (verified 2026-12-08)

These three category URLs **redirect to the homepage (302)** — they are
not real category pages, even though their images appear on the homepage:

- `/category/party-wear` → redirects to `/`
- `/category/lehenga` → redirects to `/`
- `/category/traditional-collection` → redirects to `/`

So: the "Party Wear" tile links to `/category/party-saree` (the real
party category), and the Lehenga / Traditional Collection tiles must
not be used until the shop confirms which live category they belong to.
**To confirm.**

### 2.3 Tile behaviour rules

- Every tile shows the section name on the image (white neumorphism
  chip at the bottom of the tile, dark text — never text burned into
  the image file).
- Tapping a tile opens the target screen with a loading skeleton, then
  the product grid from the API (`GET /api/products?category=<slug>`).
- If a category returns 0 products, the screen shows the empty state
  ("No products in this category yet") — never a blank screen.
- "Best Sellers" is app-only (no website URL): order = the order the
  products appear in the API response until real sales data exists.
  **To confirm** with the shop how Best Sellers should be chosen.

---

## 3. API integration for the app

The API is the Rust server in `api/` (`cargo run`, port 3000) serving
`products.json` — all 914 products scraped automatically from
dhakamart.fashion. Full API docs: `api/README.md`.

### 3.1 Which screen calls which endpoint

| Screen | Endpoint | Notes |
|---|---|---|
| Home (first load) | `GET /api/categories` + `GET /api/products?page=1&limit=20` | Categories for the tile row; products for Best Sellers / New In strips |
| Category grid | `GET /api/products?category=<slug>&page=N&limit=20` | Infinite scroll: next page when the user reaches the bottom |
| Search | `GET /api/products?search=<text>&page=N&limit=20` | Debounced (300 ms) as the user types; recent searches stored locally |
| Product detail | `GET /api/products/<slug>` | Single product: name, price, SKU, tags, colour, fabric, stock, image |
| Wishlist / Cart | Local only (stored on the phone) | Product data already cached from the list/detail calls |
| Outlets | Local (hardcoded from the website) | 3 outlets — Dhanmondi, Mirpur, Uttara (see Figma spec §7) |
| Pull-to-refresh (any list) | Same endpoint again, `page=1` | Replaces the cache for that list |

### 3.2 Pagination

- **20 products per page** (`limit=20`), the API default.
- The API returns `meta: { total, page, limit, pages }` — the app
  stops requesting when `page == pages`.
- Never request `limit=100` for normal scrolling; 100 is only for
  one-off jobs (e.g. building a local search index).

### 3.3 Offline cache rule

- Every successful API response is cached on the phone with a
  timestamp.
- **Offline / API down:** show the cached products with a small label
  under the header: "Updated 3 hours ago" (exact time from the cache
  timestamp) + a Retry button.
- **Cache older than 24 hours:** show the cached list AND a banner —
  "Prices may have changed. Connect to the internet to refresh."
- **No cache at all + no internet:** full empty state with Retry —
  never a crash, never a blank screen.

### 3.4 Image loading

- Product images are remote URLs from the API (`image` field) —
  **lazy-load** them: only the images on screen (plus one screenful
  ahead) are downloaded.
- While loading, show a soft neumorphism placeholder block (inset
  shadow, same background colour) — never a grey box or a broken-image
  icon.
- Failed image → show the Dhaka Mart logo tile (`logo.png`) as a
  fallback, not an error icon.
- Cache downloaded images on the phone so scrolling back is instant.

### 3.5 Remote config (values the app reads from the API, not hardcoded)

These should come from a tiny config endpoint (or a `config.json` next
to `products.json`) so the shop can change them without an app update:

- `hero_video_id` — currently `4t-V3O0g6Lg`
- `sale_enabled` + `sale_title` — currently "Sale — up to 40% off"
  (target still to confirm, §1.3)
- `api_base_url` — the deployed API address (development: localhost:3000)

If remote config is not built in v1, these values are constants in the
app code and change only with an app update — acceptable for v1, but
note it as a known limitation.

### 3.6 What happens when the API is down

1. Lists → cached data + "Updated X ago" + Retry (§3.3).
2. Product detail → cached product if it was opened before, else an
   error card with Retry.
3. Checkout → **blocked**: the app must re-check price and stock live
   before payment. If the API cannot be reached, checkout shows
   "Cannot confirm price & stock right now. Please try again." and does
   not take payment. Never sell on stale data.

---

## 4. Video fallback (summary)

| Situation | What the user sees |
|---|---|
| Normal | Slide 1: YouTube video, autoplay muted loop (§1.2) |
| Slow / mobile data | Poster image + play button; tap to play (§1.2) |
| YouTube fails to load | Poster image + "Tap to retry" (§1.4) |
| Video removed on YouTube | Poster image permanently, until the video ID is updated (§3.5) |

---

## 5. Tech stack — Rust (whole app in Rust)

Per the shop's instruction: **the whole app is built in Rust.**

| Layer | Technology | Notes |
|---|---|---|
| App UI (mobile) | **Rust — Dioxus mobile** | One Rust codebase for the UI; white neumorphism theme from the Figma spec (background `#F2F3F5`, `Neu/Raised` / `Neu/Pressed` shadows, maroon `#6B0F2B` accent text only, gold `#C9A227` sparingly) |
| API server | **Rust — Axum** (`api/`, `cargo run`, port 3000) | Serves `products.json` / `categories.json`; endpoints in `api/README.md` |
| Shared types | **Rust — serde structs** | The `Product` / `Category` structs in `api/src/main.rs` are the same shapes the Dioxus app decodes — one definition, two sides, no drift |
| Scraper | Python 3 + requests (`api/scrape_products.py`) | The scraper stays Python (it is a data job, not part of the app); it only writes the JSON files the Rust API reads |
| Data | `products.json` (914 products) + `categories.json` | Re-scraped daily; the Rust API loads them at start-up |
| Brand assets | `saree-app-assets/` | Real logo, section/category images, icons and the hero video thumbnail from the live website (see `ASSETS.md`) |

### 5.1 How the pieces fit together

```
dhakamart.fashion (live website)
        │  scrape_products.py (daily, read-only)
        ▼
products.json + categories.json
        │  cargo run  (Rust + Axum API, :3000)
        ▼
GET /api/products, /api/categories, /api/products/:slug
        │  Dioxus mobile app (Rust)
        ▼
White neumorphism UI — video slider, section tiles, checkout
```

### 5.2 What is NOT Rust

- The **scraper** stays Python — it is a scheduled data job, not app
  code, and rewriting it in Rust adds nothing.
- The **hero video** is a YouTube embed (`4t-V3O0g6Lg`) shown inside a
  web-view component — the video itself is not Rust code, only the
  player wrapper around it is.

---

## 6. Open questions (unchanged from the Figma spec, plus new ones)

1. Sale slide target — which category / filtered list should "Sale — up
   to 40% off" open? (No sale category URL exists on the site.)
2. Lehenga / Traditional Collection tiles — which live category do they
   belong to? (`/category/lehenga` and `/category/traditional-collection`
   redirect to the homepage.)
3. Best Sellers — how should the order be chosen (sales data, manual
   picks, or API order for v1)?
4. Festive Edit / Boutique Paradise / Ethnic Haven — which category or
   filter does each tile open?
5. Mobile-data video autoplay rule (§1.2) — autoplay on mobile data or
   poster + tap to play?
6. Payment methods, delivery charges, return window, outlet opening
   hours — as in the Figma spec, still to confirm.
