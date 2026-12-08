#!/usr/bin/env python3
"""
Dhaka Mart product scraper — read-only, polite.
Fetches https://dhakamart.fashion/sitemap.xml, takes ALL /product/ URLs,
fetches each product page and extracts the fields the saree app needs.

Fabric rule (hard): fabric is recorded ONLY if the product page itself
states it (a "Fabric:" label). Otherwise the field is empty. Never guessed.

Usage:
    python3 scrape_products.py
Output (same folder):
    products.json   — array of product objects
    categories.json — category name / slug / product count
    scrape_log.json — totals, failures, timestamp

Concurrency: max 5 parallel requests + a small pause per request.
User-Agent identifies the sync so the site owner can see who it is.
"""

import json
import re
import time
import html as htmlmod
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
from urllib.parse import urljoin

import requests

BASE = "https://dhakamart.fashion"
SITEMAP_URL = BASE + "/sitemap.xml"
UA = "DhakaMart-App-Data-Sync/1.0 (+https://dhakamart.fashion)"
MAX_WORKERS = 5
TIMEOUT = 20
RETRIES = 2

session = requests.Session()
session.headers.update({"User-Agent": UA})


def clean(text):
    """Strip tags/entities/extra whitespace from an HTML fragment."""
    if not text:
        return ""
    text = re.sub(r"<[^>]+>", " ", text)
    # Pages double-encode entities (e.g. &amp;amp;) — unescape until stable.
    prev = None
    while prev != text:
        prev = text
        text = htmlmod.unescape(text)
    return re.sub(r"\s+", " ", text).strip()


def fetch(url):
    """GET with retries. Returns text or None."""
    for attempt in range(RETRIES + 1):
        try:
            r = session.get(url, timeout=TIMEOUT)
            if r.status_code == 200:
                return r.text
            if r.status_code in (429, 500, 502, 503):
                time.sleep(2 * (attempt + 1))
                continue
            return None  # 404 etc: page really gone
        except requests.RequestException:
            time.sleep(1 * (attempt + 1))
    return None


def parse_product(url, page):
    """Extract fields from one product page's raw HTML."""
    slug = url.rstrip("/").split("/")[-1]

    # JSON-LD block is the most reliable source for name/price/image.
    ld = {}
    m = re.search(
        r'<script type="application/ld\+json">(.*?)</script>', page, re.S
    )
    if m:
        try:
            ld = json.loads(m.group(1))
        except json.JSONDecodeError:
            ld = {}

    name = ld.get("name") or ""
    if not name:
        h1 = re.search(r"<h1[^>]*>(.*?)</h1>", page, re.S | re.I)
        name = clean(h1.group(1)) if h1 else slug.replace("-", " ").title()

    offers = ld.get("offers") or {}
    price_raw = offers.get("price")
    try:
        price = int(float(price_raw)) if price_raw not in (None, "") else None
    except (TypeError, ValueError):
        price = None

    image = ""
    imgs = ld.get("image") or []
    if imgs:
        image = imgs[0]
    if not image:
        og = re.search(
            r'<meta property="og:image" content="([^"]+)"', page, re.I
        )
        image = og.group(1) if og else ""
    image = image.replace("dhakamart.fashion//", "dhakamart.fashion/")

    # Visible SKU (DM-...) shown on the page; JSON-LD sku is only a number.
    sku = ""
    sm = re.search(r"SKU:\s*(DM-[A-Za-z0-9-]+)", page)
    if sm:
        sku = sm.group(1)
    elif ld.get("sku"):
        sku = str(ld["sku"])

    # Tag code + barcode, as printed on the page.
    tags = ""
    tm = re.search(r"Tags:\s*([A-Za-z0-9]+)", page)
    if tm:
        tags = tm.group(1)
    barcode = ""
    bm = re.search(r"Barcode:\s*([A-Za-z0-9]+)", page)
    if bm:
        barcode = bm.group(1)

    # Colour from the variant selector.
    colour = ""
    cm = re.search(r'name="variant_1"[^>]*value="([^"]+)"', page)
    if cm:
        colour = cm.group(1)

    # Fabric ONLY if the page states it under a "Fabric:" label.
    # The value sits inside the next <span>; if the markup differs,
    # take the plain text and cut it at the next label (Care:/Blouse:/...).
    fabric = ""
    fm = re.search(r"Fabric:(.{0,300})", page, re.S)
    if fm:
        chunk = fm.group(1)
        sm = re.search(r"<span[^>]*>([^<]{1,60})</span>", chunk)
        if sm:
            fabric = clean(sm.group(1))
        else:
            txt = clean(chunk)
            for stop in ("Care:", "Blouse:", "Saree Length:", "Delivery", "Wash"):
                if stop in txt:
                    txt = txt.split(stop)[0]
            fabric = txt.strip()
        if len(fabric) > 40:
            fabric = ""

    # Category from the breadcrumb nav ONLY (the page also links categories
    # in the header/footer — those must not be used). The LAST breadcrumb
    # link is the most specific category (the first is top-level "SAREE").
    category = ""
    category_slug = ""
    nav = re.search(r'<nav class="breadcrumb">(.*?)</nav>', page, re.S)
    crumbs = (
        re.findall(
            r'href="https?://dhakamart\.fashion/category/([a-z0-9-]+)"[^>]*>([^<]+)</a>',
            nav.group(1),
        )
        if nav
        else []
    )
    if crumbs:
        category_slug, category_raw = crumbs[-1]
        category = clean(category_raw)
    elif ld.get("category"):
        category = str(ld["category"])
        category_slug = category.lower().replace(" ", "-")

    # Stock: the raw HTML always prints the pre-JavaScript default
    # ("OUT OF STOCK"), so it is NOT a real signal. Real stock comes from
    # the site's own endpoint, GET /get-stock?variant_1=&product_id=
    # (product_id is the numeric schema sku). Set here, resolved by the
    # caller in scrape_one(); "unknown" until then.
    stock = "unknown"

    description = clean(ld.get("description") or "")[:500]

    # Numeric internal product id (schema sku) — needed for the stock call.
    product_id = None
    sku_raw = ld.get("sku")
    if sku_raw is not None and str(sku_raw).isdigit():
        product_id = int(sku_raw)

    return {
        "name": name,
        "slug": slug,
        "url": url,
        "price_tk": price,
        "sku": sku,
        "product_id": product_id,
        "tags": tags,
        "barcode": barcode,
        "colour": colour,
        "fabric": fabric,
        "category": category,
        "category_slug": category_slug,
        "stock": stock,
        "image": image,
        "description": description,
    }


def fetch_stock(product_id, colour):
    """Live stock from the site's own endpoint. Returns in_stock /
    out_of_stock / unknown (unknown = endpoint failed or no product id)."""
    if not product_id:
        return "unknown"
    url = f"{BASE}/get-stock"
    params = {"variant_1": colour or "", "product_id": product_id}
    for attempt in range(RETRIES + 1):
        try:
            r = session.get(url, params=params, timeout=TIMEOUT)
            if r.status_code == 200:
                data = r.json()
                return "in_stock" if data.get("success") in (True, "true", 1) else "out_of_stock"
            time.sleep(1 * (attempt + 1))
        except requests.RequestException:
            time.sleep(1 * (attempt + 1))
    return "unknown"


def scrape_one(url):
    time.sleep(0.1)  # polite pause
    page = fetch(url)
    if page is None:
        return None, url
    try:
        product = parse_product(url, page)
    except Exception as exc:  # noqa: BLE001 - one bad page must not kill the run
        return None, f"{url} :: {exc}"
    # Real stock via the site's own endpoint (fast, same polite session).
    product["stock"] = fetch_stock(product.get("product_id"), product.get("colour"))
    return product, None


def main():
    started = datetime.now(timezone.utc).isoformat()
    print(f"[{started}] Fetching sitemap ...")
    sitemap = fetch(SITEMAP_URL)
    if not sitemap:
        raise SystemExit("ERROR: could not fetch sitemap.xml")

    urls = sorted(
        set(re.findall(r"<loc>(https://dhakamart\.fashion/product/[^<]+)</loc>", sitemap))
    )
    print(f"Sitemap product URLs: {len(urls)}")

    products, failures = [], []
    done = 0
    with ThreadPoolExecutor(max_workers=MAX_WORKERS) as pool:
        futures = {pool.submit(scrape_one, u): u for u in urls}
        for fut in as_completed(futures):
            product, failed = fut.result()
            done += 1
            if product:
                products.append(product)
            else:
                failures.append(failed)
            if done % 100 == 0:
                print(f"  ... {done}/{len(urls)} done, "
                      f"{len(products)} ok, {len(failures)} failed")

    # Keep sitemap order.
    order = {u: i for i, u in enumerate(urls)}
    products.sort(key=lambda p: order.get(p["url"], 99999))

    # Category roll-up from what was actually scraped.
    cats = {}
    for p in products:
        key = p["category_slug"] or "uncategorised"
        c = cats.setdefault(
            key, {"name": p["category"] or key, "slug": key, "product_count": 0}
        )
        c["product_count"] += 1
    categories = sorted(cats.values(), key=lambda c: -c["product_count"])

    finished = datetime.now(timezone.utc).isoformat()
    with open("products.json", "w", encoding="utf-8") as f:
        json.dump(products, f, ensure_ascii=False, indent=2)
    with open("categories.json", "w", encoding="utf-8") as f:
        json.dump(categories, f, ensure_ascii=False, indent=2)
    log = {
        "started_at": started,
        "finished_at": finished,
        "sitemap_product_urls": len(urls),
        "scraped_ok": len(products),
        "failed": len(failures),
        "failed_urls": failures[:50],
        "categories_found": len(categories),
    }
    with open("scrape_log.json", "w", encoding="utf-8") as f:
        json.dump(log, f, ensure_ascii=False, indent=2)

    print(f"DONE: {len(products)} products scraped, {len(failures)} failed, "
          f"{len(categories)} categories.")
    print("Wrote products.json, categories.json, scrape_log.json")


if __name__ == "__main__":
    main()
