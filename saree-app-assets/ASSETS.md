# Dhaka Mart — App Brand Assets (taken from the live website)

All files in this folder were downloaded from the live
**dhakamart.fashion** website on 2026-12-08. Nothing here was designed,
redrawn or invented — these are the site's own files, so the app uses
the exact same logo and images as the website.

Folder: `saree-app-assets/` (next to the Figma spec PDF).

## Logo & identity

| File | Size (px) | Size | Source URL on dhakamart.fashion | Used in the app for |
|---|---|---|---|---|
| `logo.png` | 551 × 73 | 14 KB | `posadmin/ecommerce_settings/Dhaka-Mart-Logo-for-Website1755425130.png` | Header logo, splash screen, About screen. (The site uses this same file in the header and footer — 4 times on the homepage.) |
| `sister-concern-logo.png` | 3414 × 331 | 50 KB | `posadmin/public/logo/20250506071437.png` | Sister-concern strip in the footer / About screen. (The site's "sister concern" logo; not the main Dhaka Mart logo.) |
| `favicon.jpg` | 3500 × 3500 | 1.1 MB | `posadmin/public/logo/20260505111224.jpg` | App icon base / share preview. **Resize before use** — 3500 px is far bigger than an app icon needs; export 512 × 512 and 192 × 192 versions from it. |
| `og-image.jpeg` | 424 × 402 | 26 KB | `dmmetalogo.jpeg` (site root) | Social / share preview image (the site's `og:image`). |

**Not found on the site:** a separate mobile/small logo. The site uses
the same `Dhaka-Mart-Logo-for-Website…png` everywhere (desktop header,
footer, mobile header), so the app does the same — one logo file, scaled
down on small screens. No separate mobile logo was invented.

## Hero video poster

| File | Size (px) | Size | Source | Used in the app for |
|---|---|---|---|---|
| `hero-video-thumbnail.jpg` | 1280 × 720 | 107 KB | YouTube thumbnail for the homepage hero video `4t-V3O0g6Lg` (`i.ytimg.com/vi/4t-V3O0g6Lg/maxresdefault.jpg`) | Poster image of home slider Slide 1 while the video loads, and the fallback image if the video fails (see addendum). |

## Home section images (the website's own section banners)

Each section on the website homepage has two images (a wide banner and a
square). Both are saved here so the app's section tiles match the site.

| File | Size (px) | Size | Website section | App use |
|---|---|---|---|---|
| `section-inspired-gadwal-1.webp` | 4500 × 2001 | 658 KB | Inspired Gadwal Saree | Section tile / banner |
| `section-inspired-gadwal-2.jpg` | 2500 × 2500 | 808 KB | Inspired Gadwal Saree | Section tile (square) |
| `section-kanchipuram-1.jpg` | 8178 × 3645 | 1.7 MB | Kanchipuram Saree | Section tile / banner — **downscale before use** |
| `section-kanchipuram-2.jpg` | 4089 × 4089 | 1.3 MB | Kanchipuram Saree | Section tile (square) — **downscale before use** |
| `section-bridal-heritage-1.jpg` | 3000 × 1334 | 143 KB | Bridal Heritage | Section tile / banner |
| `section-bridal-heritage-2.jpg` | 2200 × 2200 | 613 KB | Bridal Heritage | Section tile (square) |
| `section-boutique-paradise-1.jpg` | 3000 × 1334 | 152 KB | Boutique Paradise | Section tile / banner |
| `section-boutique-paradise-2.jpg` | 2200 × 2200 | 668 KB | Boutique Paradise | Section tile (square) |
| `section-ethnic-haven-1.jpg` | 4000 × 1779 | 605 KB | Ethnic Haven | Section tile / banner |
| `section-ethnic-haven-2.jpg` | 2200 × 2200 | 631 KB | Ethnic Haven | Section tile (square) |

## Category images (website category tiles, 600 × 900 each)

| File | Website category | App use |
|---|---|---|
| `category-kanchipuram.jpg` | Kanchipuram Saree | Category tile |
| `category-khaddi.jpg` | Khaddi Saree | Category tile |
| `category-new-in.jpg` | New In | Category tile |
| `category-party-wear.jpg` | Party Wear | Category tile |
| `category-lehenga.jpg` | Lehenga | Category tile |
| `category-dress.jpg` | Dress | Category tile |
| `category-traditional-collection.jpg` | Traditional Collection | Category tile |
| `category-inspired-gadwal.jpg` | Inspired Gadwal Saree | Category tile |

## Feature / trust icons (footer strip on the website)

| File | Size (px) | App use |
|---|---|---|
| `feature-worldwide-delivery.png` | 2000 × 2000 | "Worldwide Delivery" trust badge on Home / Product detail |
| `feature-premium-quality.png` | 2000 × 2000 | "Premium Quality" trust badge |
| `feature-quick-support.png` | 2000 × 2000 | "Quick Support" trust badge |
| `feature-secure-payment.png` | 2000 × 2000 | "Secure Payment" trust badge |

(Export small versions, e.g. 96 × 96, for the app — 2000 px is the
website's original.)

## Payment & store badges

| File | Size (px) | App use |
|---|---|---|
| `payment-logos.png` | 1000 × 132 | Payment methods strip on Checkout (bKash / Nagad / cards as shown on the site) |
| `payment-sslcommerz.png` | 4310 × 202 | SSLCommerz badge on Checkout — **downscale before use** |
| `badge-google-play.svg` | SVG (vector) | "Get it on Google Play" badge (About screen) |
| `badge-apple-store.svg` | SVG (vector) | "Download on the App Store" badge (About screen) |

## Not available on the site (not downloaded, not substituted)

- **Homepage slider image** — the homepage's slider image URL
  (`posadmin/slider/b4dterm1764244665.php`) returns HTTP 404, so there
  is no working slider image file to take. The hero on the website is
  the YouTube video, not an image slider.
- **Separate mobile logo** — see the note under "Logo & identity".
- **Product images** — those come from the API (`image` field of each
  product in `api/products.json`), not from this folder.

## Usage notes for the developer

1. **Downscale the big files** before shipping them in the app
   (marked above): section banners up to 8178 px wide and the 3500 px
   favicon will bloat the APK for no benefit. Resize to max 1600 px
   wide for banners, 512 px for the icon.
2. **Keep the logo as-is** — do not recolour, stretch or add effects.
   On the white neumorphism theme it sits on a white raised surface.
3. Re-download this folder after any website rebrand; the file names on
   the site contain timestamps and change when the site uploads new art.
