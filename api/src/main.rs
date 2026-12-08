//! Dhaka Mart product API — Rust (Axum) server.
//!
//! Serves the data scraped by `scrape_products.py` (`products.json`).
//! Zero business logic beyond filtering / pagination — the JSON files
//! are the source of truth. Re-run the scraper daily to refresh data.
//!
//! Run:   cargo run            (listens on http://localhost:3000)
//!        PORT=8080 cargo run
//!
//! Endpoints:
//!   GET /api/health                 -> { status, products, updated_at }
//!   GET /api/categories             -> { data: [ { name, slug, product_count } ] }
//!   GET /api/products               -> paginated list
//!       ?category=<slug>  filter by category slug
//!       ?search=<text>    match against name / sku / tags / colour
//!       ?page=1           page number (default 1)
//!       ?limit=20         items per page (default 20, max 100)
//!   GET /api/products/:slug         -> single product or 404

use axum::{
    extract::{Path, Query, State},
    http::StatusCode,
    response::IntoResponse,
    routing::get,
    Json, Router,
};
use serde::{Deserialize, Serialize};
use std::{env, fs, net::SocketAddr, path::PathBuf, sync::Arc};
use tower_http::cors::{Any, CorsLayer};

// ---------------------------------------------------------------------------
// Data types — field names match the scraper's products.json exactly.
// ---------------------------------------------------------------------------

#[derive(Debug, Clone, Serialize, Deserialize)]
struct Product {
    name: String,
    slug: String,
    url: String,
    #[serde(default)]
    price_tk: Option<i64>,
    #[serde(default)]
    sku: String,
    /// Numeric internal product id (schema sku) — used for live stock checks.
    #[serde(default)]
    product_id: Option<i64>,
    #[serde(default)]
    tags: String,
    #[serde(default)]
    barcode: String,
    #[serde(default)]
    colour: String,
    /// Filled ONLY when the product page itself states a fabric.
    /// Empty string otherwise — never guessed.
    #[serde(default)]
    fabric: String,
    #[serde(default)]
    category: String,
    #[serde(default)]
    category_slug: String,
    #[serde(default)]
    stock: String,
    #[serde(default)]
    image: String,
    #[serde(default)]
    description: String,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
struct Category {
    name: String,
    slug: String,
    product_count: usize,
}

#[derive(Debug, Clone, Serialize)]
struct ListMeta {
    total: usize,
    page: usize,
    limit: usize,
    pages: usize,
}

#[derive(Debug, Clone, Serialize)]
struct ListResponse<T> {
    data: Vec<T>,
    meta: ListMeta,
}

#[derive(Debug, Deserialize)]
struct ListQuery {
    category: Option<String>,
    search: Option<String>,
    page: Option<usize>,
    limit: Option<usize>,
}

#[derive(Debug, Clone)]
struct AppState {
    products: Vec<Product>,
    categories: Vec<Category>,
    /// ISO timestamp of the last successful scrape (from scrape_log.json).
    updated_at: Option<String>,
    scraped_ok: usize,
    failed: usize,
}

// ---------------------------------------------------------------------------
// Loading — files live next to the binary / in the working directory.
// Missing files are NOT fatal: the API still starts and serves empty lists.
// ---------------------------------------------------------------------------

fn data_dir() -> PathBuf {
    if let Ok(dir) = env::var("DATA_DIR") {
        return PathBuf::from(dir);
    }
    // Prefer the directory the binary was started from, then the exe dir.
    let cwd = env::current_dir().unwrap_or_else(|_| PathBuf::from("."));
    if cwd.join("products.json").exists() {
        return cwd;
    }
    if let Ok(exe) = env::current_exe() {
        if let Some(dir) = exe.parent() {
            // cargo run -> target/debug ; the JSON lives in api/
            let api_dir = dir.join("../../");
            if api_dir.join("products.json").exists() {
                return api_dir;
            }
            return dir.to_path_buf();
        }
    }
    cwd
}

fn load_json<T: for<'de> Deserialize<'de>>(path: &PathBuf, what: &str) -> Option<T> {
    match fs::read_to_string(path) {
        Ok(text) => match serde_json::from_str(&text) {
            Ok(v) => Some(v),
            Err(e) => {
                eprintln!("[api] could not parse {}: {}", what, e);
                None
            }
        },
        Err(e) => {
            eprintln!("[api] could not read {} ({}): {}", what, path.display(), e);
            None
        }
    }
}

fn load_state() -> AppState {
    let dir = data_dir();
    let products: Vec<Product> =
        load_json(&dir.join("products.json"), "products.json").unwrap_or_default();
    let categories: Vec<Category> =
        load_json(&dir.join("categories.json"), "categories.json").unwrap_or_default();
    let log: Option<serde_json::Value> =
        load_json(&dir.join("scrape_log.json"), "scrape_log.json");
    let updated_at = log
        .as_ref()
        .and_then(|l| l.get("finished_at"))
        .and_then(|v| v.as_str())
        .map(|s| s.to_string());
    let scraped_ok = log
        .as_ref()
        .and_then(|l| l.get("scraped_ok"))
        .and_then(|v| v.as_u64())
        .unwrap_or(products.len() as u64) as usize;
    let failed = log
        .as_ref()
        .and_then(|l| l.get("failed"))
        .and_then(|v| v.as_u64())
        .unwrap_or(0) as usize;
    println!(
        "[api] data dir: {} — {} products, {} categories",
        dir.display(),
        products.len(),
        categories.len()
    );
    AppState { products, categories, updated_at, scraped_ok, failed }
}

// ---------------------------------------------------------------------------
// Handlers
// ---------------------------------------------------------------------------

async fn health(State(state): State<Arc<AppState>>) -> impl IntoResponse {
    Json(serde_json::json!({
        "status": "ok",
        "products": state.products.len(),
        "categories": state.categories.len(),
        "updated_at": state.updated_at,
        "scraped_ok": state.scraped_ok,
        "failed": state.failed,
    }))
}

async fn list_categories(State(state): State<Arc<AppState>>) -> impl IntoResponse {
    Json(serde_json::json!({ "data": state.categories }))
}

async fn list_products(
    State(state): State<Arc<AppState>>,
    Query(q): Query<ListQuery>,
) -> impl IntoResponse {
    let page = q.page.unwrap_or(1).max(1);
    let limit = q.limit.unwrap_or(20).clamp(1, 100);

    let mut list: Vec<&Product> = state.products.iter().collect();

    if let Some(category) = q.category.as_ref().map(|c| c.to_lowercase()) {
        list.retain(|p| p.category_slug.to_lowercase() == category);
    }
    if let Some(search) = q.search.as_ref().map(|s| s.to_lowercase()) {
        let needle = search.trim();
        if !needle.is_empty() {
            list.retain(|p| {
                format!("{} {} {} {} {} {}", p.name, p.sku, p.tags, p.colour, p.category, p.fabric)
                    .to_lowercase()
                    .contains(needle)
            });
        }
    }

    let total = list.len();
    let pages = ((total + limit - 1) / limit).max(1);
    let page = page.min(pages);
    let start = (page - 1) * limit;
    let data: Vec<Product> = list
        .into_iter()
        .skip(start)
        .take(limit)
        .cloned()
        .collect();

    Json(ListResponse {
        data,
        meta: ListMeta { total, page, limit, pages },
    })
}

async fn get_product(
    State(state): State<Arc<AppState>>,
    Path(slug): Path<String>,
) -> impl IntoResponse {
    match state.products.iter().find(|p| p.slug == slug) {
        Some(product) => (StatusCode::OK, Json(serde_json::json!({ "data": product })))
            .into_response(),
        None => (
            StatusCode::NOT_FOUND,
            Json(serde_json::json!({
                "error": "product_not_found",
                "slug": slug,
            })),
        )
            .into_response(),
    }
}

async fn not_found() -> impl IntoResponse {
    (
        StatusCode::NOT_FOUND,
        Json(serde_json::json!({
            "error": "not_found",
            "hint": "Try GET /api/health, /api/categories or /api/products",
        })),
    )
}

// ---------------------------------------------------------------------------

#[tokio::main]
async fn main() {
    let state = Arc::new(load_state());
    let port: u16 = env::var("PORT")
        .ok()
        .and_then(|p| p.parse().ok())
        .unwrap_or(3000);

    let app = Router::new()
        .route("/api/health", get(health))
        .route("/api/categories", get(list_categories))
        .route("/api/products", get(list_products))
        .route("/api/products/:slug", get(get_product))
        .fallback(not_found)
        .layer(CorsLayer::new().allow_origin(Any))
        .with_state(state);

    let addr = SocketAddr::from(([0, 0, 0, 0], port));
    println!("[api] Dhaka Mart product API (Rust + Axum) on http://localhost:{}", port);
    let listener = tokio::net::TcpListener::bind(addr).await.unwrap();
    axum::serve(listener, app).await.unwrap();
}
