# DHAKA MART — SAREE SHOPPING APP: MASTER PROMPT

> **How to use this prompt:** Copy this whole file and paste it to an AI agent that has a **Kotlin + Rust Android toolchain and GitHub access** (the same kind of agent that builds the user's other Android apps — Movie House, Vellum — with GitHub Actions auto-release). **Do NOT use AI Studio for this prompt** — AI Studio is web-only, it cannot build Kotlin/Rust and cannot produce an APK; it will silently turn the app into a React website instead. Attach the data files listed in the **Data** section at the end (the Excel file, the images folder, and `api/products.json`). Then ask the agent to build the app exactly as described below. Do not let the agent invent products, prices, fabrics or policies — everything it shows must come from the attached data files.

---

## 1. APP PURPOSE

Build a complete mobile shopping app for **Dhaka Mart** (dhakamart.fashion) — a fashion brand in Bangladesh selling **sarees, bridal wear and women's ethnic wear**.

- **Who it is for:** Women in Bangladesh buying sarees for weddings, festivals, parties and daily wear; gift buyers; and existing Dhaka Mart customers who today order through Facebook/WhatsApp or visit an outlet. First-time online shoppers must be able to buy as a **guest, without an account**.
- **What success looks like:** A customer finds a saree in under 60 seconds from the home screen; completes checkout in under 3 minutes; can re-order a past saree in two taps; and can reach the shop by phone or WhatsApp from any screen. Success is measured by completed orders, not by downloads.
- **Business facts (verified from the live website, 8 December 2026):**
  - Categories: Saree, Bridal, Party Saree, Kanchipuram, Katan, Jamdani, Georgette, Kashmiri Kani, Bridal Dupatta, Dress, New In, Sale up to 40% off.
  - Example product: Magenta Soft Silk Kanchipuram Saree — Tk 3,650 — SKU DM-KS-MSS-31 — In Stock.
  - Price range on the live site: roughly Tk 1,050 – Tk 15,900.
  - Three outlets: Dhanmondi (Rupayan ZR Plaza, House-46, Satmosjid Road, phone 01794561702), Mirpur 1 (2/9 Bardhanbari, Dhaka-1216, phone 01958344155), Uttara (16 Garibe Nawaz Avenue, Sector 11, phone 01980505556). Hotline 01958-344155. Email mail@dhakamart.fashion.
  - Delivery: Inside Dhaka 2–3 days, Outside Dhaka 2–4 days, International 7 days.
  - Languages: English first; Bangla where it matters for trust (delivery, payment, help screens), with an English/Bangla switch in Account.
  - Payment (to confirm with the shop — do NOT hard-code as final): bKash, Nagad, Cash on Delivery.

---

## 2. TECH STACK — KOTLIN UI + RUST CORE (ANDROID APK, GITHUB AUTO-RELEASE)

**This is a hard requirement: the app is a native Android app built in Kotlin + Rust. Do not use React, React Native, Flutter, Dioxus, Swift, or JavaScript for the app. Do not turn it into a website.**

- **UI / app:** **Kotlin + Jetpack Compose.** Build the whole interface in Compose — all 32 screens, bottom navigation, product cards, checkout flow. Shared Kotlin models for everything — `Product`, `Category`, `CartItem`, `Order`, `Address`, `Outlet` — defined once and used by every screen, so the app can never disagree with itself about a product, a price, or an order.
- **Rust core:** a **Rust library crate** compiled with cargo-ndk and called from Kotlin through **JNI** — the same pattern as the user's Vellum keyboard (`libvellum_core.so`): the Rust core owns the product catalogue loading, search scoring, price formatting and order validation, so the logic is fast, shared and testable in Rust. Kotlin owns the UI only; all catalogue/search rules live in Rust.
- **Backend API / data:** **Rust — Axum + Tokio + serde_json** serves the catalogue as JSON when online (`GET /products`, `GET /products/{sku}`, `GET /categories`, `GET /search?q=`, `POST /orders`, `GET /orders/{id}`, `GET /outlets`). The app ALSO bundles `api/products.json` locally, so the catalogue works offline and syncs from the API when online. A sync job (Rust `reqwest`, or the existing Python scraper) re-reads the live dhakamart.fashion product pages and updates the product JSON — it must never invent a product, price, fabric or SKU: every field comes from the live page or is left blank.
- **Platform:** **Android first (APK)** from this one codebase. All UI is mobile-first for a **390 × 844 px** phone frame. Application ID: `com.dhakamart.sareeapp`. `minSdk 26`, `targetSdk 34`, AGP 8.x, Kotlin 1.9.x.
- **Styling:** Implement the light-red neumorphism theme below (Section 5) as Compose theme constants — colour tokens, shadow tokens and radius tokens defined once in code (e.g. a `Theme.kt` object) and reused by every component. No hard-coded colours inside individual screens.
- **State:** Cart, wishlist, orders and addresses are Kotlin state (Compose `StateFlow` / ViewModel), persisted on the device (DataStore). Guest checkout works with no account; logged-in checkout pre-fills the saved address.

### 2.1 GitHub Actions — build the APK and release it (hard requirement, same as the user's other apps)

- **Repo:** `sakiburrahman263967/dhaka-mart-saree-app`, branch `main`.
- **Workflow:** `.github/workflows/android.yml` — on every push to `main`: set up JDK 17, Android SDK, Rust toolchain + `cargo-ndk`; run `./gradlew assembleDebug`; upload the `arm64-v8a` APK as a build artefact; then **auto-create a GitHub Release** (tag `v1.0.N`, auto-incremented) with the APK attached, so the user can download and install it straight from GitHub. This is exactly how the user's Movie House (`house` repo) and Vellum apps release their APKs — copy that workflow pattern, do not invent a new one.
- **Signing:** debug-signed APK from CI (fresh key each run) — the release notes must say "uninstall the old APK first if install fails".
- **Do not** commit `local.properties`, `*.keystore`, or the `build/` output. Do not break the workflow file's existing steps when editing it.

## 3. INFORMATION ARCHITECTURE — ALL 32 SCREENS

Build every screen below. Every screen has one job; no screen does two jobs. Bottom navigation (5 tabs, on every main screen): **Home · Categories · Search · Wishlist · Account**. Cart is a top-bar icon with a count badge, not a tab.

### Onboarding
1. **Splash** — Deep classic red Dhaka Mart logo on a white raised surface, small tagline "Luxury Fashion & Lifestyle" in charcoal, thin gold loading bar. Auto-advances in 2 seconds.
2. **Onboarding 1** — "Sarees for every occasion" — swipeable intro, Skip (top-right).
3. **Onboarding 2** — "Order online, pay your way" — bKash / Nagad / COD.
4. **Onboarding 3** — "Visit our outlets" — Dhanmondi, Mirpur, Uttara. Button: Start Shopping.

### Auth
5. **Login** — Phone number + password, or continue with OTP.
6. **Register** — Name, phone, password. Creates the account.
7. **OTP verification** — 6-digit code sent by SMS; resend timer.
8. **Forgot password** — Reset by phone + OTP.

### Home
9. **Home** — Hero banner, categories, New In, Festive Edit, best sellers, outlets strip (see Section 6.3 for the top-to-bottom layout).

### Shop / Category
10. **Category list** — All categories: Saree, Bridal, Party Saree, Kanchipuram, Katan, Jamdani, Georgette, Kashmiri Kani, Bridal Dupatta, Dress, New In, Sale.
11. **Category grid** — Product grid for one category, with sort, filter and result count (e.g. "128 products").
12. **Filter sheet** — Bottom sheet: price range, colour, fabric, occasion, work, size, type.
13. **Sort sheet** — Newest, price low to high, price high to low, most popular.

### Product
14. **Product detail** — Photos, price, colour, stock, size/quantity, Add to Cart, Buy Now (see Section 6.5).
15. **Image gallery / zoom** — Full-screen photos, swipe, pinch to zoom.
16. **Reviews** — Customer reviews and ratings for one product.

### Search
17. **Search** — Search box, recent searches, popular searches, live suggestions as you type.
18. **Search results** — Grid of matching products, with a "no results" empty state.

### Cart
19. **Cart** — Items, quantity +/−, remove, subtotal, delivery note, Checkout button.

### Checkout
20. **Address form** — Name, phone, address, city/district, delivery area.
21. **Delivery options** — Inside Dhaka (2–3 days), Outside Dhaka (2–4 days), International (7 days).
22. **Payment** — bKash, Nagad, Cash on Delivery. Shows the total before confirming.
23. **Order success** — Order number, expected delivery, "Track order" and "Continue shopping".

### Orders
24. **Order list** — All orders with status chips: Processing, Shipped, Delivered, Returned.
25. **Order tracking** — Timeline: Ordered → Packed → Shipped → Out for delivery → Delivered.
26. **Order detail** — Items, price breakdown, address, invoice/download.
27. **Return / exchange request** — Pick an item, pick a reason, submit. Shows return policy summary.

### Wishlist / Account
28. **Wishlist** — Saved products, move to cart, remove.
29. **Account** — Profile, orders, addresses, wishlist, notifications, settings, logout.
30. **Profile edit + Addresses** — Edit name/phone; add, edit, delete saved addresses.

### Outlets / Support
31. **Outlets list + outlet detail** — Three outlets with address, phone, Call, Directions (map), hours (to confirm).
32. **Help / FAQ + Contact + About + Settings + Language** — Help centre, delivery/return/payment FAQs, hotline + WhatsApp, About Dhaka Mart, app settings, English/Bangla switch. (Grouped as one area; draw as separate small screens.)

---

## 4. USER FLOWS (BUILD AND LINK ALL 7)

1. **Browse to buy (the main flow).** Home → tap a category tile (e.g. Kanchipuram) → Category grid → tap a product → Product detail → choose colour/quantity → Add to Cart → Cart → Checkout → Address → Delivery → Payment (bKash/Nagad/COD) → Order success → Order tracking.
2. **Search to buy.** Tap Search tab → type "kanchipuram" → live suggestions appear → tap a suggestion → Search results → tap a product → Product detail → Buy Now → Address → Payment → Order success.
3. **Wishlist to buy.** Product detail → tap heart → saved. Later: Wishlist tab → tap the product → Move to cart → Cart → Checkout.
4. **Reorder.** Account → Orders → tap a past delivered order → Order detail → "Buy again" → Cart (items added) → Checkout.
5. **Return / exchange.** Account → Orders → delivered order → "Return / Exchange" → pick item + reason → submit → confirmation screen with request number. (To confirm with the shop: return window and who pays return delivery.)
6. **Outlet visit.** Home → Outlets strip → Outlets list → tap Mirpur 1 → outlet detail → Call (01958-344155) or Directions (opens Google Maps). No purchase needed.
7. **Guest vs logged-in checkout.** Guest: Cart → Checkout → enter name, phone, address → pay → order success (no account created; order tracked by order number + phone). Logged-in: same steps, but address and details are pre-filled from the saved profile.

---

## 5. UI THEME — LIGHT-RED NEUMORPHISM, OLD CLASSIC VIBE (FULL DESIGN SYSTEM)

**Look and feel:** light-red neumorphism with an old-classic vibe — soft, warm, calm, like a classic red saree with a thin gold border. The whole app is light red / near-red, cards and surfaces are the same colour as the background, and depth comes only from soft shadows, never from borders or coloured fills. Deep classic red and gold are accents — button text, prices, icons, badges, thin rules — never large flat fills. Headings use a classic serif (Playfair Display) for the old-classic feel; body text stays clean and readable. No bright neon colours, no hard outlines.

### 5.1 Colour palette (exact tokens — implement as constants in `Theme.kt`)

| Token | Hex | Use |
|---|---|---|
| Background / Surface | `#FBEDEA` | App background AND all cards, sheets, buttons, nav — same light-red colour everywhere. A card is visible only because of its soft shadow, never because of a border or a different fill. |
| Shadow — Light | `#FFF6F4` | Light half of every neumorphic shadow (top-left). Also product-photo background. |
| Shadow — Dark | `#E3C4BE` | Dark half of every neumorphic shadow (bottom-right), red-tinted so the shadow feels warm, not grey. |
| Accent — Deep Classic Red | `#A31621` | Primary CTA text, price text, active icons, logo. Accent only — never a large fill. |
| Accent — Gold | `#C9A227` | Star ratings, NEW badge dot, thin banner edge, classic divider rules, logo accent. Sparingly. Never for body text. |
| Text — Charcoal | `#222222` | Headings and body text. |
| Text — Muted | `#555555` | Secondary text, captions, old prices (strikethrough). Dark enough to read on light red — never light grey. |
| Success — Green | `#1E7B34` | "In Stock", Delivered, success messages (text / small icon only). |
| Alert — Red | `#C62828` | "Out of Stock", errors, remove/delete (text / small icon only). |
| Sale — Orange | `#E65100` | Sale badge text only ("−40%"), bold, on a light-red raised chip. |

### 5.2 Typography — old classic vibe

| Style | Font (suggested) | Size / Weight | Use |
|---|---|---|---|
| Display / hero | Playfair Display Bold (classic serif — required for the old-classic vibe) | 28 sp / Bold | Onboarding headlines, hero banner text, screen titles. |
| Heading 1 | Playfair Display SemiBold | 20 sp / 600 | Screen titles (Home sections, Category name). |
| Heading 2 | Poppins SemiBold | 16 sp / 600 | Section titles, product name on detail page. |
| Body | Inter / Poppins Regular | 14 sp / 400 | Descriptions, list text. |
| Caption | Inter Regular | 12 sp / 400 | SKU, fabric, delivery notes, timestamps. |
| Price | Poppins Bold | 16–18 sp / 700 | Product price, always with "Tk" (e.g. Tk 3,650). |
| Button | Poppins SemiBold | 15 sp / 600 | Button labels, sentence case (never all caps). |

Bangla text (where used): Noto Sans Bengali, same sizes as the English style it replaces. Keep English product names in English even on Bangla screens. Minimum text size in the app is 12 sp.

### 5.3 Spacing, radius, shadows — the neumorphism rules

- Base spacing unit 8 px (8 / 16 / 24 px gaps). Screen side padding 16 px. Corner radius: cards 16–24 px, buttons and pills 24 px, bottom sheet 24 px on top corners, product images 16 px. Product images: aspect ratio 3:4 (portrait saree photo).
- **How a neumorphic shadow works:** every raised surface has TWO soft shadows and NO border — a dark shadow at bottom-right and a light shadow at top-left. A pressed / selected surface flips to INSET shadows (the surface looks pushed in).

| Shadow token | Effect (CSS) | Use |
|---|---|---|
| **Neu / Raised** | `6px 6px 12px #E3C4BE, -6px -6px 12px #FFF6F4` | Default state — product cards, buttons, chips, nav bar. |
| **Neu / Pressed** (inset) | `inset 4px 4px 8px #E3C4BE, inset -4px -4px 8px #FFF6F4` | Pressed / selected state — active bottom-nav pill, selected chip, pressed button, search bar. |
| **Neu / Small** | `3px 3px 6px #E3C4BE, -3px -3px 6px #FFF6F4` | Small elements — badges, steppers, icon buttons, toggles. |
| **Neu / Large** | `8px 8px 16px #E3C4BE, -8px -8px 16px #FFF6F4` | Hero banner, bottom sheets, order-success card. |

- **Rules:** never add a border to a neumorphic surface; never use a coloured fill on a card or button; a surface is raised OR inset, never both at once; the same token is used everywhere for the same state, so the whole app feels like one material.

### 5.4 Components — neumorphic versions

- **Buttons:** Primary — light-red raised surface (`Neu / Raised`), **deep classic red bold text**, radius 24 px, height 48 px, full width on checkout screens. Deep-red TEXT, not a red fill: a solid red block would break the soft light-red system and dominate the screen, while deep-red text on a raised light-red button still reads clearly as the main action — and on press it sinks in with `Neu / Pressed`, so the tap is always visible. Secondary — light-red raised surface, charcoal text. Ghost — text only, deep classic red, no shadow. Disabled — flat surface, grey text (#9AA0A6), no shadow.
- **Chips:** raised, radius 24 px; selected = `Neu / Pressed` inset + deep classic red bold text.
- **Badges:** small soft raised chips — NEW (light-red raised, small gold dot + charcoal text), Sale −40% (light-red raised, orange bold text), Out of Stock (flat chip, red text, button disabled).
- **Product card anatomy (top to bottom):** background `#FBEDEA` (same as the page), `Neu / Raised`, radius 20 px → photo (3:4, radius 16 px) → wishlist heart (top-right over photo, small light-red raised circle) → badge (top-left) → product name (2 lines max, charcoal) → fabric/colour line (muted #555555) → price (bold deep classic red) + old price struck through (if on sale) → small "In Stock" (green) or "Out of Stock" (red) line.
- **Bottom navigation:** light-red surface, 5 tabs with icon + label; active tab = inset pill (`Neu / Pressed`) + deep classic red icon and label; inactive tabs charcoal/grey icons.
- **Search bar:** inset (`Neu / Pressed`), radius 24 px, charcoal placeholder text.
- **Banners:** light-red raised surface (`Neu / Large`) with a 4 px gold left edge or a small gold icon — charcoal headline, no big colour blocks.
- **Empty states:** simple illustration or icon on a light-red raised circle, one-line message ("Your cart is empty"), one primary button ("Start shopping").
- **Loading:** skeleton shapes as soft INSET blocks in the shape of cards/images — never a blank light-red screen, never a spinner alone on a full page.

### 5.5 Contrast & accessibility — read this first

Neumorphism is low-contrast by nature: a card and its background are the same colour, so text and state must do the work. Rules: all body text is charcoal `#222222` and all secondary text is `#555555` or darker — **never light-grey text on light red**; minimum text size 12 sp; a pressed/selected state must ALWAYS change visibly (inset shadow AND deep-red text / heavier weight), never shadow alone; do not rely on a shadow to mark a boundary — active tabs, selected chips and the primary button must also differ in colour or weight; check every screen at low screen brightness and in sunlight — if a button or card disappears, darken the shadow (`#E3C4BE`) or add deep-red text, never add a border.

## 6. SCREEN-BY-SCREEN WIREFRAMES (12 KEY SCREENS — TOP TO BOTTOM)

Draw/build these first; the other 20 screens follow the same patterns. All screens: 16 px side padding, no content touches the screen edge.

### 6.1 Splash
Status bar → centred Dhaka Mart logo (deep classic red logo on a light-red raised surface) → small tagline "Luxury Fashion & Lifestyle" in charcoal → thin gold loading bar. Auto-advances in 2 seconds.

### 6.2 Onboarding (1 of 3)
Skip (top-right) → large illustration/photo → headline (28 sp) → one-line description → dot indicator (3 dots) → Next button (raised light-red, deep classic red text) → on screen 3 the button reads "Start Shopping".

### 6.3 Home
Status bar → top bar: logo left, search icon, wishlist icon, cart icon with count badge → hero banner (light-red raised banner, `Neu / Large`, 16 px margins, charcoal headline + small gold accent + "Shop Now" raised button with deep classic red text) → "Shop by Category" horizontal tiles (Saree, Bridal, Dress, New In) → "New In" product grid (2 columns) → "Festive Edit" banner → "Shop by Occasion" chips/cards (Wedding, Party, Festive) → "Best Sellers" horizontal product cards → "Visit Our Outlets" strip (3 outlet cards with Call button) → floating WhatsApp button (bottom-right) → bottom navigation.

### 6.4 Category grid (e.g. Kanchipuram)
Back arrow + category name + result count ("128 products") → search icon → Sort + Filter buttons row → 2-column product grid (product cards as in Section 5.4) → infinite scroll / "Load more".

### 6.5 Product detail — example: Magenta Soft Silk Kanchipuram Saree, Tk 3,650, SKU DM-KS-MSS-31
Back + share + heart icons over the photo → photo carousel with dots (tap = gallery/zoom) → badge "New" → product name → rating stars + review count → price Tk 3,650 (old price struck through if on sale) → colour selector (swatches) → stock line "In Stock" (green) → quantity stepper (− 1 +) → fabric/care details (Fabric, Blouse piece, Length — only facts from the product tag / Excel file) → delivery info (Inside Dhaka 2–3 days) → "Add to Cart" (raised, charcoal text) + "Buy Now" (raised, deep classic red bold text) sticky at the bottom → "You may also like" grid below.

### 6.6 Search
Search field (auto-focused, with clear ×) → "Recent searches" list with × to delete each → "Popular searches" chips (Kanchipuram, Bridal, Jamdani, Party Saree) → live suggestions appear under the field as you type (product names + small thumbnails).

### 6.7 Cart
Title "My Cart (3)" → item rows: thumbnail, name, colour, price, quantity stepper, remove × → promo code field (to confirm with the shop: which coupons run) → price summary (Subtotal, Delivery — to confirm, Total in Tk) → "Proceed to Checkout" (raised, deep classic red text) button → "Continue shopping" ghost button → empty state if no items.

### 6.8 Checkout — Address + Delivery + Payment (3 steps, one screen each or one scrolling screen)
Step indicator (1 Address → 2 Delivery → 3 Payment) → Address: name, phone, full address, city/district dropdown, "Save this address" toggle → Delivery: radio list — Inside Dhaka 2–3 days / Outside Dhaka 2–4 days / International 7 days (charge shown per option — to confirm) → Payment: radio list — bKash / Nagad / Cash on Delivery (to confirm), with the total in Tk shown above the "Place Order" button.

### 6.9 Order success + tracking
Success: green check, "Order placed!" → order number (large, copyable) → expected delivery date → buttons "Track Order" and "Continue Shopping". Tracking: order number + status timeline (Ordered → Packed → Shipped → Out for delivery → Delivered) with dates, delivery address, and "Call shop" button.

### 6.10 Wishlist
Title "My Wishlist" → grid of saved product cards → each card has "Move to Cart" button and remove × → empty state ("No favourites yet — tap the heart on any saree").

### 6.11 Outlets
Title "Our Outlets" → three outlet cards, each: outlet name, full address, phone, opening hours (to confirm), buttons "Call" and "Directions" → outlet detail adds a small map preview and the list of collections available there (to confirm).

### 6.12 Account
Profile header (name, phone, Edit) → menu rows: My Orders, My Addresses, My Wishlist, Notifications, Language (English / বাংলা), Help & FAQ, About Dhaka Mart, Settings, Logout → app version at the bottom. Hotline 01958-344155 and WhatsApp shown at the top of Help.

---

## 7. CONTENT & LANGUAGE RULES (HARD RULES — NEVER BREAK THESE)

- **Real data only.** Every product name, price, colour, fabric, SKU, tag/barcode and stock line in the app MUST come from the attached Excel file (`Dhaka-Mart-Products-Real-Data-2026-12-08.xlsx`). Never invent a product, a price, a fabric or a SKU. If the Excel file leaves Fabric blank for a product, the app shows NO fabric line for that product — it must not guess one.
- **Product naming:** Colour + fabric + type, exactly as the shop names them — e.g. "Magenta Soft Silk Kanchipuram Saree", "Purple Soft Silk Kanchipuram Saree", "Patola Saree".
- **Prices:** Always "Tk" + price with a comma (Tk 3,650). Show the old price struck through only when a real sale price applies.
- **Languages:** App UI in English first; Bangla where it matters for trust — delivery, payment and help screens, plus a language switch in Account. Product names stay in English everywhere.
- **No "Lorem ipsum" anywhere.** Every screen shows real content: real product names, real Tk prices, real outlet addresses.
- **Empty states and error states must be built:** empty cart, empty wishlist, no search results, no internet, order failed.

---

## 8. MVP vs PHASE 2

**MVP (ship first):** Onboarding, login/register/OTP, guest checkout; Home, categories, product detail, search + filters + sort; Cart, address, delivery, payment (bKash/Nagad/COD — to confirm); Orders list, tracking timeline, order detail; Wishlist, account, addresses, outlets + call/directions; Help/FAQ, contact (hotline + WhatsApp), About, language switch; Empty states, loading skeletons, error states; English UI + Bangla on delivery/payment/help screens.

**Phase 2 (later):** Live courier tracking with map; Push notifications for offers and order updates; Product videos on the detail page; Reviews with photos; ratings filter; Sale countdown timers and flash-sale section; Personalised recommendations ("You may also like" by history); AR try-on / saree drape preview (idea only — future); Loyalty points / referral rewards (idea only — future).

**Rule:** MVP must work end-to-end (browse → buy → track) before any Phase 2 feature is started.

---

## 9. OPEN QUESTIONS — TO CONFIRM WITH THE SHOP (DO NOT INVENT THESE)

1. Payment methods — are bKash, Nagad and COD all accepted in the app, and is there any online card payment?
2. Delivery charges per area (Inside Dhaka / Outside Dhaka / International).
3. Return/exchange window and who pays return delivery.
4. Which coupons/discounts run, and their rules.
5. Outlet opening hours.
6. Logo and brand assets (logo file, brand photos, hero images).
7. Minimum order value, if any.
8. Order tracking — manual status updates, or courier tracking link?

---

## 10. DATA (ATTACHED WITH THIS PROMPT)

The tool must use these files as its ONLY source of product truth:

1. **`Dhaka-Mart-Products-Real-Data-2026-12-08.xlsx`** — 59 real products read from LIVE dhakamart.fashion product pages on 8 December 2026. Sheet "Products" has: Product Name, Category, Colour, Fabric, Price (Tk), SKU, Tags / Barcode, Stock Status, Image URL, Product URL, Source / Checked. Sheet "Categories" has category counts from the sitemap. Sheet "Outlets" has the 3 outlets, hotline, email and delivery times. Sheet "Notes" explains the data rules and the 1 product left out (its live page returns HTTP 500).
   - How to use it: convert the "Products" sheet to JSON (one object per row, same field names) and serve it from the Rust backend as the catalogue. The FULL catalogue is `api/products.json` — 914 real products in 28 categories, scraped from the live sitemap (the Excel file is the verified 59-product subset with hand-checked fields). Use the "Image URL" values for product photos unless the local images below are provided instead. Use the "Outlets" sheet for the Outlets screens.
2. **`Dhaka-Mart-Saree-App-Images.zip`** (folder `saree-app-images/`) — the main product photos of the first 12 products in the Excel file, original filenames, downloaded from the live site. Use these as the product images for those 12 products; for the other products use their Image URL from the Excel file.
3. **Rule:** if a product field is blank in the Excel file, leave it blank in the app. Never fill a blank with a guess. Never add a product that is not in the Excel file.

**Now build the app: Kotlin + Jetpack Compose UI with a Rust core (JNI), Rust/Axum backend serving the product data as JSON, GitHub Actions auto-release of the arm64 APK on every push to main (Section 2.1), light-red neumorphism theme with old-classic vibe and the exact tokens in Section 5, all 32 screens, all 7 flows, MVP scope only.**
