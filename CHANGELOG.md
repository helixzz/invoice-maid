# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/).

## [2.4.2] - 2026-12-23

### Improved

- **Resilient thermal-receipt QR decoding (`app/services/qr_receipt_decoder.py`, `backend/pyproject.toml`)**:
  - Added `zxing-cpp>=2.2.0` (with `try_rotate`, `try_downscale`, `try_invert`) as the primary decoder alongside `pyzbar` fallback.
  - Added EXIF orientation transpose, local background-division illumination flattening (for shadows/glare), multi-radius isotropic morphological closing (`close3` / `close5`), and horizontal/vertical directional closing passes to bridge 1–6 px vertical or horizontal thermal print-head dead-pixel lines.
  - Added VLM-guided `qr_bbox_1000` tight crop + 2×/3× bicubic upscale + heavy morphological repair (`close7` / `close9`) retry when a small or tilted square QR code fails full-frame decoding.

## [2.4.1] - 2026-11-28

### Changed

- **Comprehensive `README.md`, `AGENTS.md`, and `.env.example` refresh** to reflect the full v2.x architecture: Miri (米尔) Agent Loop (14 tools), Set-of-Mark Vision Browser Agent, WeChat Mini Program & thermal-line QR handling, multi-currency reimbursement packs, Warm Stationery Ledger WebUI, and complete configuration reference.
- **Replaced outdated v0.x/v1.x screenshots in `assets/screenshots/`** with fresh 1440×900 captures of the redesigned v2.4 Miri WebUI (Login, Ledger, 50/50 Verification Detail, Miri Workspace, Grouped Settings, AI Routing).

### Fixed

- **Fixed `update_invoice` agent tool to persist notes onto `Invoice.notes`** (matching the ORM column name) instead of a non-column attribute.

## [2.4.0] - 2026-11-28

### Added

- **Expanded Miri Agent toolset (`maid_agent.py`, 9 → 14 tools)** so Miri can directly execute everyday management tasks instead of asking the user to click manually in Web UI:
  - `cancel_claim_tasks` — cancel specific claim tasks by ID or batch-abandon all stuck tasks (`needs_attention` / `awaiting_profile` / `failed` / `queued`).
  - `update_invoice` — update a single invoice's reimbursement status, notes, tags, or category.
  - `save_invoice_profile` — create/update saved invoice header profiles and toggle the default profile directly from chat.
  - `delete_memory_rule` — remove outdated long-term memory rules.
  - `trigger_email_scan` — kick off an immediate background inbox scan on request.
- **Markdown → Telegram HTML rendering (`telegram_agent_bot.py`)**:
  - Converts LLM Markdown (`**bold**`, `` `code` ``, fenced code blocks, headings, bullets, links, `~~strike~~`) into clean Telegram HTML (`<b>`, `<code>`, `<pre>`, `<a>`, `<s>`) with automatic plain-text fallback, eliminating raw `**` / backticks and turning tax IDs / emails into native Telegram tap-to-copy chips.

## [2.3.3] - 2026-11-28

### Added

- **Thermal-receipt broken-line QR decoding repair (`qr_receipt_decoder.py`)**:
  - Added morphological `MinFilter(3)` dilation, half-scale resize + `MinFilter(3)`, and multi-threshold binarization passes so square QR codes printed with vertical thermal print-head dead-pixel lines (such as Sam's Club receipts) decode reliably.
- **URL-bound WeChat Mini Program detection (`claim_form_agent.py`, `vision_browser_agent.py`)**:
  - Recognizes standard-URL QR codes that open a WeChat Mini Program inside WeChat but render a `404 / 微信小程序` page in regular browsers (e.g. `samsclub.cn/invoice`), clearly explaining the WeChat restriction and attaching copyable header cards.
- **Unified Miri Telegram channel for scan summaries & alerts (`telegram_notifier.py`, `telegram_agent_bot.py`)**:
  - When `telegram_bot_token` is cleared, one-way scan summaries and alerts automatically send through Miri's own `telegram_agent_bot_token` without triggering a self-conflict, keeping all Invoice Maid notifications inside Miri's dedicated Telegram chat instead of the shared Hermes channel.

## [2.3.2] - 2026-11-27

### Added

- **WeChat Mini Program sunflower code (微信小程序码/太阳码) & Alipay code detection (`qr_receipt_decoder.py`, `maid_agent.py`)**:
  - Added `code_type` (`standard_qr`, `wechat_miniprogram_code`, `alipay_code`, `no_code`) to VLM receipt analysis so Miri explicitly identifies WeChat Mini Program codes instead of giving a generic "QR not found" error.
  - When a WeChat Mini Program code is detected, Miri clearly explains it is a WeChat-only Mini Program code, immediately attaches copyable saved invoice header cards (title, tax ID, email), and tracks the merchant/amount so incoming email invoices still auto-match and archive via heartbeat.
  - Added `PIL.ImageOps.autocontrast` preprocessing fallback to improve decoding of low-contrast standard square QR codes.

## [2.3.1] - 2026-11-27

### Added

- **Instant receipt acknowledgement & live step-by-step progress in Telegram**:
  - Immediately sends `typing` action and a live progress message (`📷 收到小票照片！米尔正在识别二维码和小票内容…`) upon receiving a photo so users never wait in silence.
  - Edits that single progress message in place as the agent transitions through QR decoding, profile selection (attaching the Inline Keyboard directly onto it), page loading, VLM visual analysis, form filling, and button clicking.
  - Also sends `typing` indicators immediately on regular text chat turns.

## [2.3.0] - 2026-11-27

### Added

- **Set-of-Mark Multimodal Vision Browser Agent (`app/services/vision_browser_agent.py`)**:
  - Replaces brittle hardcoded button-text matching as the primary browser controller for offline QR invoice claiming.
  - On each step (up to 6 turns), annotates all visible interactive controls (including H5 `<div>`/`<span>` pseudo-buttons and native inputs) with numeric badges `[1], [2], ...`, captures a live screenshot, and asks the configured Vision LLM (`auto/gemini-4-neon`) to visually understand any invoice portal (Chinese or international) and emit a structured action (`click`, `fill_and_click`, `done_submitted`, or `needs_attention`).
  - Automatically falls back to the deterministic engine if the Vision LLM is unavailable.

## [2.2.1] - 2026-11-27

### Fixed

- **Mobile H5 invoice buttons rendered as `<div>`/`<span>` (such as Meituan's `<div class="button-wrap">发送邮箱</div>`) were missed by `button:has-text(...)` / `a:has-text(...)` selectors.** Replaced tag-bound selectors in `claim_form_agent.py` with `_find_clickable_by_texts` (combining `button`/`a` matching with tag-agnostic visible `page.get_by_text(label, exact=True).last`) and preserved the detected `invoice_no` across multi-step navigation.

## [2.2.0] - 2026-11-27

### Added

- **Telegram now sends the real page screenshot (`sendPhoto`) whenever QR auto-claiming needs attention**, paired with detailed human-readable diagnostics instead of a generic error line.
- **Profile-selection Inline Keyboards in Telegram auto-collapse immediately after clicking** (`editMessageText` / `editMessageReplyMarkup`) and stamp the selected profile (or cancellation) right onto the original message so chat history clearly shows which receipts were already handled.
- **Multi-step smart QR claim agent (`app/services/claim_form_agent.py`)**:
  - Waits for SPA hydration and clicks entry / resend-email buttons (`发送邮箱`, `重发邮箱`, `立即开票`, `去开票`, `申请开票`) across up to 3 interactive steps instead of giving up when the landing page has no `<input>` fields yet.
  - Detects already-issued invoice pages (e.g. Meituan eInvoice), checks whether the extracted `invoice_no` is already archived in the database (immediately linking and completing if so), or clicks `发送邮箱` to resend the PDF to the profile's email.
  - Detects WeChat-only in-app authorization failures (e.g. `/fpwx/` + `获取用户信息异常`), quotes the real page message, lists the steps attempted, attaches a copyable profile header card, and optionally asks the VLM (`auto/gemini-4-neon`) to summarize screenshots with no readable DOM text.

## [2.1.2] - 2026-11-27

### Fixed

- **Backend CI `test_test_ai_connection_failure` passed `request=None` to `openai.APIConnectionError`, causing newer `openai` SDK versions to raise inside `__init__` and miss the `APIConnectionError` branches in `app/api/ai_settings.py`.** Supplied a real `httpx.Request` and asserted `error_type == "connection"`, restoring 100.00% coverage on CI.

## [2.1.1] - 2026-11-27

### Fixed

- **Backend CI `test_playwright_session_raises_when_playwright_missing` failed when `playwright` Python package was installed without Chromium binaries.** Fixed monkeypatch ordering (patch `_async_playwright = None` before constructing `PlaywrightSession`) and marked the `except ImportError` fallback in `playwright_session.py` with `# pragma: no cover` so 100% coverage holds both with and without `playwright` installed.
- **Frontend CI failed on `ubuntu-latest` (`ubuntu-26.04`) where Playwright 1.59.1 does not support `install --with-deps chromium`.** Pinned CI runners in `.github/workflows/ci.yml` to `ubuntu-24.04` and added `npm run test:run` (Vitest) ahead of `npm run build`.
- **Updated all 6 Playwright E2E specs (`21` tests)** to match the localized Chinese Miri v2.1.0 UI.

## [2.1.0] - 2026-11-27

### Theme

**Full WebUI visual & IA redesign — "Warm Stationery Ledger" featuring Miri (米尔).** Replaces the legacy Bootstrap-like slate/blue styling across every page with a bespoke warm cream-and-sage-mint stationery design system derived directly from the 2026 Miri avatar (`docs/VI-DESIGN-SYSTEM.md`), with concise Chinese copy free of verbose filler text.

### Changed

- **Brand & Design System (`frontend/tailwind.config.js`, `frontend/src/style.css`, `docs/VI-DESIGN-SYSTEM.md`)**:
  - Named the assistant **米尔 (Miri)** across Web UI and backend agent prompts.
  - Introduced semantic brand palettes (`cream-*`, `mint-*`, `ink-*`, `peach-*`, `cinnabar-*`), warm paper cards (`ledger-card`), serrated receipt dividers (`receipt-zig`, `receipt-dashed`), stamp-style reimbursement badges (`stamp-badge`), and `tabular-nums` monospaced numbers (`num-mono`).
- **Global Navigation & Companion Drawer (`AppLayout.vue`, `MaidChatDrawer.vue`)**:
  - Replaced the plain top navbar with a 236px warm stationery desktop sidebar, a slim sticky status header, and a 4-item mobile bottom navigation bar.
  - Restyled the floating Miri chat drawer with a soft mint-cream header, clean quick prompts, and inline QR claim profile selection.
- **Redesigned All Views**:
  - `LoginView.vue` / `RegisterView.vue` — dotted cream paper background with a dual-column stationery welcome card and serrated receipt edge.
  - `InvoiceListView.vue` — compact multi-currency ledger summary cards, collapsible monthly/category analytics drawer, index-tab Saved Views, clean 8-column table with right-aligned monospaced amounts & stamp badges, and a floating bottom batch-action dock.
  - `InvoiceDetailView.vue` — desktop 50/50 side-by-side verification workbench (sticky PDF preview on the left, warm receipt card with instant 1-click reimbursement stamp buttons on the right).
  - `InvoiceUploadView.vue` — warm paper dropzone with quick routing to `/maid` for offline QR receipts.
  - `MaidWorkspaceView.vue` — clean segmented tabs for claim tracking & memory rules with screenshot + CAPTCHA retry controls.
  - `SettingsView.vue` & panels — reorganized 6 crowded horizontal tabs into a clean 2-group vertical sidebar menu (`采集与开票` / `智能与通知`) with `?tab=` deep-linking.
  - `AdminView.vue`, `CategoryBadge.vue`, `MultiSelectChips.vue`, `ConfirmDialog.vue`, `Toast.vue`, `ScanProgressBar.vue` — harmonized with the Miri design system.

## [2.0.1] - 2026-11-27

### Changed

- **Refreshed 2026 Maid branding & transparent avatar assets**:
  - Removed exterior white corners from `assets/images/invoice-maid-2026.png` with anti-aliased edge smoothing & de-fringing so it renders cleanly on both light and dark surfaces (and as a Telegram Bot avatar).
  - Updated `assets/images/invoice-maid-icon.png` (512×512) and `frontend/public/favicon.png` (256×256) with the new transparent avatar.
  - Updated `MaidChatDrawer.vue` floating button and drawer header to display the new avatar icon.

## [2.0.0] - 2026-11-27

### Theme

**Invoice Maid evolves into a continuous Agent Loop assistant.** Adds an IM-agnostic tool-calling `MaidAgentRunner`, offline QR-code receipt photo auto-claiming (multi-profile selection + Playwright auto-fill/auto-submit + heartbeat email matching), long-term memory automation rules, a Web UI chat drawer & Maid Workspace, and a conflict-free independent Telegram Agent Bot listener.

### Added

- **Database & Migrations (`0023_v2_maid_agent_and_claims`)**:
  - `invoice_profiles` — multi-profile billing header store (company/personal title, tax ID, preferred invoice type, receiving email, phone, address, bank details, default toggle).
  - `maid_memories` — persistent long-term user rules automatically applied to newly ingested invoices (reimbursement status & tags) and injected into Maid conversations.
  - `invoice_claim_tasks` — state machine tracking offline QR-code invoice claiming (`awaiting_profile` → `filling` → `submitted` / `needs_attention` → `completed`).
  - `maid_messages` — persistent multi-session Agent conversation history.
- **IM-agnostic Agent Loop (`app/services/maid_agent.py`)**:
  - Multi-step tool-calling `MaidAgentRunner` powered by `AIService.chat_with_tools` across the configured Magpie/OpenAI fallback chain with circuit-breaker protection.
  - 9 tenant-scoped tools: `search_invoices`, `get_spend_summary`, `update_reimbursement`, `list_invoice_profiles`, `list_claim_tasks`, `select_claim_profile`, `retry_claim_task`, `list_memories`, and `save_memory_rule`.
  - Periodic `maid_heartbeat` APScheduler job (`MAID_HEARTBEAT_MINUTES=10`) that runs queued claim tasks, matches `submitted` claims against incoming invoices to close the loop automatically, and sends Telegram completion alerts.
- **Offline QR Receipt Auto-Claiming (`app/services/qr_receipt_decoder.py`, `app/services/claim_form_agent.py`)**:
  - Decodes QR URLs from receipt photos via Pillow + pyzbar (with grayscale fallback) and extracts merchant/amount metadata via VLM.
  - Single-profile users get immediate auto-fill & auto-submit; multi-profile users are prompted to choose a profile (via Web UI buttons or Telegram Inline Keyboard).
  - Auto-submits forms without confirmation prompts; escalates to `needs_attention` with a saved screenshot (or copyable header card for WeChat-only QR links) ONLY when encountering CAPTCHAs, WeChat-only restrictions, or unexpected form errors.
- **Conflict-free Independent Telegram Agent Bot (`app/services/telegram_agent_bot.py`)**:
  - Dedicated `telegram_agent_bot_token` + `telegram_agent_allowed_chat_ids` configuration in Settings.
  - Built-in conflict guard refuses to poll `getUpdates` (and returns HTTP 400 on save) if the agent token duplicates the shared one-way notification / Hermes Agent token, preventing Telegram `409 Conflict`.
- **APIs & Frontend**:
  - New routers: `/api/v1/profiles` and `/api/v1/maid/*` (`chat`, `history`, `memories`, `claims`, `heartbeat`).
  - New Web UI views & components: global floating `MaidChatDrawer.vue`, `/maid` `MaidWorkspaceView.vue`, Settings `InvoiceProfilesPanel.vue`, and independent Agent Bot config section in `NotificationSettingsPanel.vue`.

## [1.4.1] - 2026-11-27

### Fixed

- **HTML-escaped & semicolon-mangled presigned invoice download URLs returned 403.** Presigned S3/OSS links in HTML invoice emails (such as JD Cloud digital invoices containing `&amp;` or `?AWSAccessKeyId=...;Expires=...&Signature=...`) failed with HTTP 403 Forbidden because `_extract_urls` extracted raw HTML strings without `html.unescape` and left semicolon-mangled query separators intact. Both `_extract_urls` and `_download_linked_invoice` now normalize URLs via `_clean_extracted_url`.
- **Silent link-download failures left no audit trail.** When the LLM classified an email as an invoice and requested a link download (`should_download=True`), a failed download with no fallback attachments previously emitted zero `ExtractionLog` entries. It now logs `outcome="download_failed"` with `download_outcome="failed"` and the failing URL so operators can inspect it in Scan Operations.

## [1.4.0] - 2026-11-27

### Added

- **Multi-tier LLM routing, circuit breaker & independent embedding endpoint**:
  - Added ordered `LLM_FALLBACK_MODELS` chain (e.g. `auto/gemini-4-hydrogen` → `auto/gpt-6-luna` → `modelverse/deepseek-v4.1-flash-1017` → `auto/gemini-4-neon`), `LLM_VISION_MODEL`, and optional independent `LLM_EMBED_BASE_URL` / `LLM_EMBED_API_KEY` (works seamlessly with local routers such as Magpie that serve chat + vision without embeddings).
  - Eliminated the 9× retry storm (`AsyncOpenAI max_retries=2` × `instructor max_retries=3`) on upstream HTTP errors; upstream failures immediately fail over to the next model in the chain.
  - Added `LLMCircuitBreaker` that opens after sustained chain-level upstream failures, surfaces `llm_circuit_state` and `pending_retries` in `GET /api/v1/health` (marking status `degraded` when open), and auto-recovers after cooldown.
- **Persistent failed-email retry queue (DLQ) & watermark protection**:
  - Migration `0020_failed_emails_queue` adds `failed_emails` with exponential backoff (`5m → 15m → 45m → 2h → 6h`).
  - Email-level exceptions now persist an `ExtractionLog(outcome="error")` audit row and enqueue transient/LLM/hydrate failures for automatic retry on subsequent scans instead of silently dropping emails behind an advancing watermark.
  - Watermark advancement is held if unqueued systemic errors occur.
- **Outlook 429 Retry-After backoff & Tier-1 pre-hydration noise filter**:
  - Added `app/services/graph_http.py` (`graph_get_with_retry`) honoring HTTP `Retry-After` headers with exponential backoff for 429/503/504 across Outlook delta, folder, hydration, and attachment calls.
  - Failed Outlook hydrations no longer set `is_hydrated=True`; they record `_hydrate_error` and enter the retry queue.
  - Added `blocked_senders` (`classifier_blocked_senders`) plus built-in GitHub/GitLab CI and backup-alert pre-hydration filtering (`classify_metadata_preflight`), dramatically cutting unnecessary Graph hydrations and LLM token spend.
- **Telegram IM notifications**:
  - Added `app/services/telegram_notifier.py` and `/api/v1/settings/notifications` (Fernet-encrypted Bot Token, Chat ID, error-alert toggle with 15-minute cooldown, scan-summary toggle, and one-click test endpoint).
- **True multi-currency support**:
  - Migration `0021_invoice_currency` adds `invoices.currency` (backfilling existing `overseas_invoice` rows to `USD`), replaces hardcoded `overseas_invoice → USD` guesses across API/stats/exports with actual extracted & editable ISO-4217 currency codes.
- **Multimodal VLM fallback for image-only PDFs**:
  - Added PyMuPDF page rendering (`render_pdf_pages_to_base64_png`) and `AIService.extract_invoice_fields_from_images` so scanned/image-only PDFs without a text layer fall back to vision extraction (`extraction_method="vlm"`).
- **Reimbursement workflow closed loop**:
  - Migration `0022_invoice_reimbursement` adds `reimbursement_status`, `tags`, and `notes` to `invoices`.
  - Added filter parameters (`currency`, `reimbursement_status`, `tag`), `POST /api/v1/invoices/batch-reimbursement`, zero-dependency Excel export (`GET /api/v1/invoices/export?format=xlsx`), and `POST /api/v1/invoices/reimbursement-pack` (ZIP bundling Excel summary, CSV summary, and original invoice files), plus full UI controls in `InvoiceListView` and `InvoiceDetailView`.

### Changed

- **Unified ingestion pipeline & monolith cleanup**:
  - Extracted shared `app/services/invoice_ingestion.py` used by both `app/tasks/scheduler.py` and `app/services/manual_upload.py`, removing ~200 lines of duplicated enrichment/validation logic.
  - Extracted modular Settings panels (`AISettingsPanel.vue`, `ClassifierSettingsPanel.vue`, `NotificationSettingsPanel.vue`) out of `SettingsView.vue`.
  - Refreshed `sqlite-vec` embeddings automatically when semantic fields (`buyer`/`seller`/`item_summary`) are manually corrected.
  - Synced `AGENTS.md`, `README.md`, and `backend/.env.example`.

### Fixed

- **Fixed 3 always-fail bugs in `BaseAPIScraper` (`app/services/scrapers/api_source.py`)**: wrong argument order in `decrypt_password(account, raw)` and broken Python double-underscore name mangling in `_scan_events` / `_last_scan_state`; added 100% unit test coverage.
- **Sped up `test_cursor_scraper.py`** from multi-minute real sleeps to <0.5s via scoped sleep mocking, and restored full-repository 100% backend line & branch coverage.

## [1.3.27] - 2026-08-16

### Fixed

**Saved Views used the wrong API path.** The frontend called
`/api/v1/invoices/views`, which collided with the dynamic invoice-detail route
and returned 405 for creation and 422 for listing. Saved Views now use the
actual `/api/v1/views` contract for create, list, and delete.

Saved Views now also persist category filters, restore legacy views that lack a
category field, expose Save View for category-only filters, clear all filters
when returning to All Invoices, and release the active view label when filters
are manually modified.

## [1.3.26] - 2026-08-10

### Fixed

**Official invoice numbers retain their vendor-issued separators.** v1.3.25
correctly detected format variants as duplicates but incorrectly rewrote the
stored/displayed value (`JUPOBR1U-0043` became `JUPOBR1U0043`). Storage and
comparison are now separate concerns: `invoice_no` remains exactly as issued,
while a unique SQLite expression index ignores hyphens and spaces only for
deduplication. Migration 0019 restores the verified Stripe-style formats for
OpenRouter, Cursor, OpenAI, and related invoices.

**OpenAI legal seller name is restored deterministically.** When source PDF
text explicitly contains `OpenAI OpCo, LLC`, an occasional model output of
`OpenAI` is corrected to the proven legal name. Migration 0019 repairs the two
existing affected rows.

## [1.3.25] - 2026-08-05

### Fixed

**Dual-format invoice numbers bypassed deduplication.** Vendors render the same invoice id with and without separators ("JUPOBR1U-0043" vs "JUPOBR1U0043"), so the same invoice imported via different channels (manual upload vs Outlook scan vs scraper) was saved twice — 45 duplicate pairs across OpenRouter, Cursor, and other Stripe-billed vendors. Both ingestion pipelines now canonicalize `invoice_no` (strip hyphens/spaces) before the duplicate check; migration `0018` dedupes existing rows (keeping the oldest of each pair) and rewrites remaining numbers to the canonical form.

## [1.3.24] - 2026-08-05

### Fixed

**Outlook work/school OAuth failed with AADSTS65002.** Microsoft no longer preauthorizes the Office first-party client (`d3590ed6-52b3-4102-aeff-aad2292ab01c`) for Microsoft Graph scopes on organizational tenants, so the device-code consent step failed after login. The organizational default `OUTLOOK_AAD_CLIENT_ID` now uses Microsoft Graph Command Line Tools (`14d82eec-204b-4c2f-b7e8-296a70dab67e`) — the same preauthorized public client the personal path already used. Override via `OUTLOOK_AAD_CLIENT_ID` to use your own app registration.

## [1.3.23] - 2026-08-05

### Fixed

**NUL bytes in Stripe receipt PDFs broke invoice-number extraction.** Stripe receipt PDFs map the hyphen glyph to `\x00` in their ToUnicode table, so pdfplumber emitted `V8HP6PXG\x000245` for `V8HP6PXG-0245`. The LLM intermittently stopped reading at the NUL (extracting only the `V8HP6PXG` prefix), which collided with the first truncated save and produced spurious "duplicate invoice" rejections on upload; SQLite additionally truncated the stored `raw_text` at the first NUL. `parse_pdf` now replaces NUL bytes with hyphens before any downstream use. Removed the one mis-saved truncated row (true duplicate of an already-scraped invoice).

## [1.2.3] - 2026-05-10

### Theme

**CursorScraper rewrite — Stripe customer portal flow.** Cursor's own dashboard never exposed invoice PDFs; the legacy scraper (`v1.2.0`–`v1.2.2`) was scraping `<a href="*.pdf">` off the Cursor billing page and always returning zero links. Real invoices live on the Stripe-hosted customer portal, reached via a "Manage in Stripe" button that opens Stripe in a new tab. This release replaces the broken discovery path with the proven Stripe portal flow verified in production:

1. Navigate `https://cursor.com/dashboard/billing`
2. Click **Manage in Stripe** → Stripe customer portal opens in a new page
3. Scroll to bottom (Stripe lazy-loads invoice rows)
4. Extract `https://invoice.stripe.com/i/...` URLs from the raw HTML via regex
5. For each new URL: visit, click **Download invoice**, capture PDF via Playwright `expect_download`, parse date/amount from page text
6. Dedup by invoice URL (replaces the legacy invoice-ID dedup)

### Changed

- **`app/services/scrapers/cursor.py`** — complete rewrite (~500 LOC). Uses `page.context.expect_page` to capture the popup Stripe tab, `page.expect_download` to capture the PDF bytes, and `STRIPE_INVOICE_URL_RE` regex against raw HTML to enumerate invoices. The legacy `_locate_invoice_links`, `_download_pdf` (request-context variant), `_extract_row_meta`, `_absolutize`, and `_INVOICE_ID_RE` helpers are removed — Mode A (password + TOTP) was already dead in v1.2.1 and the Cursor-DOM link scraping is now dead too. Timeout budgets widened to match real Stripe portal behavior: `NAV_TIMEOUT_MS=90_000`, `STRIPE_LOAD_TIMEOUT_MS=60_000`, `DOWNLOAD_TIMEOUT_MS=30_000`, wall-clock cap unchanged at `SCRAPE_TIMEOUT_SECONDS=60.0`.
- **Dedup key** — persisted `last_scan_uid` state format changes from `{"_format": "cursor_scraper_v1", "seen_invoice_ids": [...]}` to `{"_format": "cursor_stripe_v1", "seen_urls": [...]}`. Cap constant renamed `SEEN_INVOICE_IDS_CAP` → `SEEN_URLS_CAP` (still 1000). Existing persisted state from prior versions is silently ignored on next scan (falls back to empty set) — next scan will re-ingest invoices that were already captured, which is the safe failure mode because the downstream dedup gate (`UNIQUE(user_id, invoice_no)` on `invoices`) still blocks duplicates at save time.

### Fixed

- **[TRACK-B] Zero-invoice bug** — scraper previously returned `[]` for every Cursor account because the DOM selectors it looked for (`a[href*="/pdf"]`, `a[download][href*="invoice"]`, `tr:has(td:has-text("Paid")) a[href*="pdf"]`) never match anything on cursor.com. Now returns the actual invoice list via the Stripe portal.

### Tests

- **`backend/tests/test_services/test_scrapers/test_cursor_scraper.py`** — full rewrite, 32 tests, 100% branch coverage of the new scraper. Mocks real Playwright APIs via `unittest.mock.AsyncMock`: `page.goto`, `page.locator(...).first.count/click`, `page.context.expect_page` (popup capture), `stripe_page.content`, `stripe_page.expect_download` (with `download.path()` returning a real file on disk), `stripe_page.inner_text`, and `stripe_page.wait_for_load_state`. Test matrix: happy-path 3 invoices, empty portal, login redirect, missing "Manage in Stripe" button, invoice URL regex (including duplicate-URL dedup across `<a>` / `<div>` / `<span>` forms), metadata regex (date + amount), download-failure recovery, seen-URL dedup (first scan + second scan returns 0 new), 60s timeout cap, unexpected-exception catch, Playwright-not-installed dependency path, `PlaywrightUnavailableError` session path, invoice-navigation timeout, download-button-missing, download-path-None, download-path-unreadable, empty-PDF-bytes, empty-portal-HTML, `inner_text` → `text_content` fallback, `inner_text` returns None, `_invoice_id_from_url` fallback shapes, malformed-state `_parse_seen_urls`, `wait_for_load_state` timeout non-fatal, FIFO eviction at cap, plus scheduler-integration tests (extraction-log drain + storage-state persistence).
- **Full suite** — 748 passing, 5 skipped, 100.00% coverage (enforced via `--cov-fail-under=100`).



### Theme

**Invoice taxonomy + SaaS portal scraping.** Two independent tracks shipped together:

- **Track A** — widens invoice acceptance from "Chinese VAT only" to a 5-category taxonomy (`vat_invoice`, `saas_invoice`, `receipt`, `proforma`, `other`). Non-VAT invoices (Cursor / OpenAI / Stripe subscriptions, receipts, proforma quotes, etc.) now save with a correct category tag instead of being rejected as `not_vat_invoice`. Complete backend plumbing (migration, ORM, FTS5, API filters, stats breakdown, CSV column) plus frontend filter chips, category badges, and a by-category stats panel.
- **Track B** — Playwright-based SaaS portal scraper, Cursor-first. Feeds the same parse → LLM enrich → dedupe → save pipeline used by email and manual uploads, with Fernet-encrypted credentials and automatic Playwright `storage_state` round-tripping so operators only log in once. Designed open-closed (`BaseScraper` + `ScraperFactory`) so Stripe / OpenAI / any other vendor adds 1 file + 1 registry line.

Zero breaking changes. Existing Chinese VAT invoices, Outlook delta scanning, webhooks, admin panel, and everything else from v1.1.0 behave identically. Operators who want v1.1.x-style strict VAT-only acceptance set `STRICT_VAT_ONLY=true`.

### Added

#### Track A — Invoice category taxonomy

- **`InvoiceCategory` enum** with five values: `vat_invoice`, `saas_invoice`, `receipt`, `proforma`, `other`. Defined as a Python `str, Enum` in `app/schemas/invoice.py` and surfaced as a `Literal` union in `frontend/src/types/index.ts` so backend and frontend cannot drift.
- **Migration `0015_add_invoice_category`** adds a `NOT NULL` `invoice_category` column with `server_default='vat_invoice'` (backfill-safe — every pre-v1.2.0 invoice becomes `vat_invoice`), plus an index on `(user_id, invoice_category)` for filter performance. Rebuilds the FTS5 `invoices_fts` virtual table + triggers to include the category as a searchable token.
- **LLM prompt STEP 0.5** (`app/prompts/extract_invoice.txt`) — new "CATEGORY CLASSIFICATION" step decides the category from document signals (Chinese VAT markers → `vat_invoice`; `stripe.com` / `cursor.com` / `openai.com` / non-CNY currency → `saas_invoice`; `收据` / `Receipt` → `receipt`; `Proforma Invoice` / `NOT A TAX INVOICE` → `proforma`; anything else legitimate → `other`). STEP 1 VAT-validity check is now scoped to `invoice_category == vat_invoice`; non-VAT categories correctly save with `is_valid_tax_invoice=false` and the category tag rather than getting rejected.
- **5 synthetic PDF fixtures** (`backend/tests/fixtures/invoice_samples/`) — one per category, generated by `tests/fixtures/generate_category_samples.py` (reportlab + Noto Sans CJK).
- **Live-LLM prompt validation harness** (`backend/tests/test_prompts/test_extract_categories.py`) — gated on `INVOICE_MAID_LIVE_LLM_TESTS=1`; runs each fixture through the real LLM to assert classification correctness. Structural guard runs unconditionally in CI so renaming reportlab APIs can't silently break the generator.
- **List filter** — `GET /api/v1/invoices?category=vat_invoice&category=saas_invoice` (repeatable array param). Passes through to `app/services/search_service.py` as a `categories: list[str] = None` parameter.
- **Stats breakdown** — `GET /api/v1/stats` now returns `by_category: list[CategoryCountPoint]` so the dashboard can render a per-category count tile. Zero-count categories are included so the UI can render "— (0)" placeholders rather than disappearing.
- **CSV export** — the `invoice_category` column is included in the exported CSV, ordered immediately before `invoice_type`. CSV export also accepts the `?category=...` filter.
- **Test-helpers endpoint** — `POST /api/v1/test-helpers/seed-invoice-category-mix` seeds one invoice per category (5 total) for Playwright E2E runs. Gated behind `ENABLE_TEST_HELPERS=true` and never mounted in production.
- **Frontend — filter chips + badges + stats**:
  - `frontend/src/components/MultiSelectChips.vue` — reusable `v-model` chip-style multi-select with `aria-pressed` and Enter/Space keyboard toggle.
  - `frontend/src/components/CategoryBadge.vue` — colored pill (blue / violet / amber / yellow / slate, kept disjoint from the existing confidence-badge palette).
  - `InvoiceListView.vue` — category chip bar in the filter panel, new Category column in the table, by-category stats panel alongside the existing dashboard tiles, `?category=` URL query sync so selections survive reload and browser back/forward.
  - New Playwright spec `frontend/e2e/invoice-category-filter.spec.ts` — asserts chip filtering, badge rendering, stats panel, and URL persistence. All 19 frontend E2E specs pass.

#### Track B — SaaS portal scraping (Cursor-first)

- **`BaseScraper` ABC** (`app/services/scrapers/base.py`) — defines the async `scan(db, account, *, options) → list[RawEmail]` contract. Concrete scrapers expose the same side-effect attributes (`_last_scan_state`, `_scan_events`, `_updated_storage_state`) as the existing email scanners, so the scheduler drain pass and `ExtractionLog` wiring work unchanged.
- **`PlaywrightSession` async context manager** (`app/services/scrapers/playwright_session.py`) — launches headless Chromium, loads a JSON `storage_state` if present, exposes the authenticated browser context, and round-trips the updated `storage_state` on exit so session renewals persist across scans. Raises `PlaywrightUnavailableError` cleanly if the `playwright` package is not installed; importers of `app.services.scrapers` do **not** crash when playwright is absent (`PLAYWRIGHT_AVAILABLE` flag + lazy import).
- **`CursorScraper`** (`app/services/scrapers/cursor.py`) — navigates `cursor.com/dashboard` → billing → invoices list, iterates rows, downloads each PDF via the authenticated session, yields one `RawEmail`-shaped payload per invoice with the PDF bytes as a synthetic attachment. Selectors centralized as module-level constants for easy re-targeting. Optional TOTP 2FA via stored Fernet-encrypted `totp_secret_encrypted`.
- **`ScraperFactory`** (`app/services/scrapers/factory.py`) — open-closed registry keyed on `account.type`. `register("cursor", CursorScraper)` at package import time; adding Stripe / OpenAI later is one line.
- **Scheduler dispatch** — `scan_all_accounts` now routes `EmailAccount.type == "cursor"` (and any future `ScraperFactory.is_scraper_type(...)` hit) to the scraper path. Returned `RawEmail` payloads flow into the existing parse → LLM enrich → dedupe → save pipeline with zero branching downstream. After a successful scrape, `scanner._updated_storage_state` is Fernet-encrypted and persisted back to `email_accounts.playwright_storage_state`.
- **Migration `0016_add_scraper_account_fields`** adds 4 nullable TEXT columns to `email_accounts`: `playwright_storage_state` (plaintext per design §4.2 — cookies are bearer tokens already; rotation > encryption value), `secondary_credential_encrypted` (Fernet, JWT_SECRET-derived key), `secondary_password_encrypted` (Fernet), `totp_secret_encrypted` (Fernet). Round-trip upgrade / downgrade clean.
- **`email_accounts` API** accepts and updates the 4 new fields on POST / PUT. Responses expose `has_secondary_credential` / `has_secondary_password` / `has_totp_secret` / `has_playwright_storage_state` boolean flags only — plaintext is never returned from reads.
- **`scripts/cursor_login_local.py`** — operator-facing CLI helper. Opens a headful Chromium against `cursor.com/login`, waits for the operator to complete login + 2FA interactively, captures the `storage_state` JSON, prints it to stdout for paste into the Settings → Cursor account form.
- **31 new backend tests** (701 → 732, still 100% line + branch coverage):
  - 3 migration tests for 0015 (up + down + FTS5 rebuild) were already in v1.2.0-alpha; 3 more for 0016 (up + down + nullable-columns invariant).
  - 13 Cursor scraper tests per the §8.2 matrix: storage-state round-trip, selector mismatch, empty invoices page, PDF download, TOTP 2FA success, TOTP wrong code, missing TOTP secret, expired storage_state login retry, persistent login failure `auth_required` emission, network timeout, partial invoice list on error, scheduler drain `auth_required` → `ExtractionLog`, storage-state persistence across a scheduler run.
  - 3 `PlaywrightSession` tests (fresh session / storage_state load / playwright absent).
  - 2 `ScraperFactory` tests (register + lookup, unknown type raises).
  - 3 degradation tests (scraper returns `[]` when playwright absent, scheduler persists updated storage_state, base `test_connection` default).
  - 2 `BaseScraper` + 2 extra factory edge tests, plus 3 `email_accounts` API tests covering POST / PUT shape for the 4 new fields.
- **5 new frontend E2E cases** across 2 specs (`invoice-category-filter.spec.ts`): chip filter round-trip, badge rendering, stats panel, CSV export includes category, `?category=` URL persistence.

### Changed

- **Rejection rule** (`app/services/manual_upload.py`, `app/tasks/scheduler.py`) — the `low_confidence` / `not_vat_invoice` reject branch now fires **only when `invoice_category == 'vat_invoice'` AND validity failed**. Non-VAT categories save with `is_valid_tax_invoice=false` + category tag. Operators who want v1.1.x strictness set `STRICT_VAT_ONLY=true` (new env var, default `false`) to revert: every non-`vat_invoice` classification then rejects with `not_vat_invoice`, byte-identical to the v1.1.x behavior.
- **LLM merge extension** — the deterministic-parser vs. LLM-extract merge block now fires when `is_valid_tax_invoice=True` **OR** `invoice_category != vat_invoice`. Without this extension, SaaS invoices were extracting with `is_valid_tax_invoice=False`, skipping merge, leaving `parsed.invoice_no` unset, and being rejected as `low_confidence`. Documented inline in both `manual_upload.py:~322-356` and `scheduler.py:~513-556`.
- **Frontend `exportInvoicesCSV` path** — repaired pre-existing 404 (`/invoices/export/csv` → `/invoices/export`). Backend has always exposed `/export`; the CSV button has been 404-ing silently since the endpoint was added. Fixed as a one-line repair inside the A8 commit, unrelated to the category work but found while touching the call site.

### Not Changed

- **Outlook delta scanning** (v1.1.0) — untouched. Delta query path + kill-switch preserved.
- **Email scanner interface** — scrapers bolt on alongside via the `ScraperFactory.is_scraper_type()` branch in `scan_all_accounts`; existing IMAP / POP3 / QQ / Outlook paths are byte-identical.
- **Multi-user tenant isolation** (v0.9.0) — preserved. Scrapers honour `user_id` exactly like email scanners.
- **Webhooks, admin panel, rate limiting, health endpoint** — unchanged.
- **No backend dependency version bumps** beyond adding `playwright>=1.45,<2.0` to `[project] dependencies` and `reportlab>=4.0,<5.0` to `[project.optional-dependencies] dev`.

### Upgrade path

Zero-touch from v1.1.0:

1. `sudo /usr/local/sbin/invoice-maid-upgrade --tag v1.2.0` runs `alembic upgrade head` (applies 0015 + 0016; existing invoices backfill to `invoice_category='vat_invoice'`), restarts the service, and waits for `/api/v1/health` to report `"version": "1.2.0"`.
2. **For Cursor scraping (optional):** install the Playwright Chromium browser binary on the host (`playwright install chromium` as the invoice-maid user), run `scripts/cursor_login_local.py` on any workstation, paste the captured `storage_state` JSON into Settings → add Cursor account.
3. **Rollback:** `sudo /usr/local/sbin/invoice-maid-upgrade --tag v1.1.0` runs `alembic downgrade -2` and restores v1.1.0. Cursor accounts, their stored credentials, and any `saas_invoice` / `receipt` / `proforma` / `other` invoices are dropped on downgrade (migration 0015's down side uses the FTS5 rebuild pattern); back up before rolling back if you have invoices in those categories.

### Deferred to v1.2.1+

- **Real-Cursor manual QA (§8.3 B13)** — the Cursor scraper is shipped with a fully mocked 18-test matrix; end-to-end manual QA against the real Cursor dashboard runs post-deploy and depends on operator credentials.
- **Stripe / OpenAI scrapers** — `BaseScraper` + `ScraperFactory` are ready; adding each vendor is one scraper file + one `register()` call.
- **Settings UI for Cursor account type** — the backend accepts the Cursor account shape today; the Settings form currently exposes email-only types. Cursor accounts are created via the API directly in v1.2.0. UI form follows in v1.2.1.
- **Separate `TOTP_ENCRYPTION_KEY`** — Track B design §4.3 argued for rotating the TOTP key independently of JWT. For v1.2.0 all three `*_encrypted` fields share the JWT_SECRET-derived Fernet key to match the existing `password_encrypted` pattern. A key-rotation migration can land in v1.2.1 without schema change.

## [1.1.0] - 2026-05-08

### Theme

**Microsoft Graph Delta Query for OutlookScanner.** Replaces v0.9.x `receivedDateTime ge` polling with `/me/mailFolders/{id}/messages/delta`. Opaque per-folder delta tokens eliminate timezone / boundary-equality edge cases and give explicit server-side signal for deleted messages. Feature-flagged behind `OUTLOOK_DELTA_ENABLED` (default true) with a byte-identical byte-preserving kill-switch back to v1.0.x polling. Zero schema changes, zero user-visible UI changes, zero forced operator action — existing Outlook accounts auto-migrate via a one-shot bridge scan on first v1.1.0 run.

### Added

- **`/me/mailFolders/{id}/messages/delta` integration** in `app/services/email_scanner.py`:
  - `DeltaResyncRequiredError` exception raised when Graph returns 410 Gone + `error.code == "resyncRequired"` on a stored `delta_link`.
  - `_delta_fetch_round` — shared pagination loop handling `@odata.nextLink` / `@odata.deltaLink` / `@removed` entries / `Prefer: odata.maxpagesize=100` header.
  - `_delta_fetch_incremental` — steady-state sync from stored delta_link.
  - `_delta_fetch_bridge` — one-shot v0.9.x → v1.1.0 migration using `$filter=receivedDateTime ge {legacy_watermark}`, capped at `MAX_BRIDGE_PAGES=30` (3,000 messages, safely under Microsoft's 5,000-msg `$filter`-on-delta limit).
  - `_delta_fetch_initial` — fresh full sync with no filter; paginates past `FIRST_SCAN_LIMIT` to claim the deltaLink bookmark.
  - `_build_raw_email_from_graph_item` — extracted from v0.9.x inline block so delta and legacy paths share one implementation.
- **Opaque state format** `outlook_delta_v1` stored as JSON in `EmailAccount.last_scan_uid`:
  ```json
  {"_format": "outlook_delta_v1", "folders": {"<folder-id>": {"delta_link": "...", "last_sync_at": "..."}}}
  ```
  Runtime state parser (`_parse_outlook_delta_state`) handles three input shapes: new v1.1.0, legacy v0.9.x `{folder_id: ISO_timestamp}` (bridged), and pre-v0.9.0 `{__legacy_uid__: ...}` (discarded → first-scan). No Alembic migration required.
- **`_scan_events` diagnostic buffer** on `OutlookScanner`. Scanner-level anomalies (410 resync, bridge overflow) buffer events during `scan()`; scheduler drains them into `ExtractionLog` rows with `outcome="delta_resync"` or `outcome="delta_bridge_overflow"` and operator-visible `error_detail`. Events surface in the Settings → Scan Operations panel via existing Fix 8 aggregation (no frontend changes).
- **`OUTLOOK_DELTA_ENABLED: bool = True`** (new env var). Operator kill-switch. When `false`, accounts with v1.1.0-format state are **skipped** (state preserved byte-identical for when the flag flips back on); accounts with v0.9.x or NULL state fall through to the preserved `_scan_v09_legacy` code path.
- **`OUTLOOK_DELTA_FALLBACK_ON_RESYNC: bool = True`** (new env var). When `true`, 410 Gone + resyncRequired triggers automatic fresh initial sync + event log. When `false`, the exception propagates — use only for debugging 410-loop scenarios.
- **`OutlookScanner._scan_v09_legacy`** — the entire v1.0.x scan body preserved as a private method, invoked by the kill-switch path. This is the **rollback contract**: `OUTLOOK_DELTA_ENABLED=false` yields byte-identical v1.0.x behavior.
- **52 new tests** (+51 delta, +1 test infra edge case):
  - 17 state parser/serializer tests covering all three input shapes, malformed JSON, pre-v0.9.0 legacy, partial dict values, empty strings, roundtrip, v0.9.x shape fallback helper.
  - 15 delta fetch helper tests covering incremental happy path, 410 resync detection, 410 without resync code, malformed error body, bridge happy path, bridge overflow at `MAX_BRIDGE_PAGES`, initial happy path, `EMIT_LIMIT_REACHED` page-past behavior, `@removed` message skipping, cross-folder dedup via seen_set, empty URL/uid edge cases.
  - 13 `OutlookScanner.scan()` integration tests: first scan (initial path), v0.9.x state (bridge path), v1.1.0 state (incremental path), 410 resync fallback with event log, 410 with fallback disabled propagates, bridge overflow → initial fallback with event, pre-v0.9.0 state → first scan, malformed state → first scan, multi-page incremental, kill-switch off + v1.1.0 state skip-preserve, cross-folder dedup, `reset_state` option, skipped folders (Drafts / empty id), parsed_v09 fallback path, malformed Graph response doesn't pollute state.
  - 2 scheduler drain tests: Outlook scanner events → ExtractionLog, non-Outlook scanner without `_scan_events` attr handled cleanly.

### Changed

- **`OutlookScanner.scan()` dispatches by flag + state shape** per design §6.2:
  - `OUTLOOK_DELTA_ENABLED=True` → delta path (new behavior)
  - `OUTLOOK_DELTA_ENABLED=False` + v1.1.0 state → skip account, return `[]`, preserve state byte-identical
  - `OUTLOOK_DELTA_ENABLED=False` + v0.9.x/NULL state → `_scan_v09_legacy` (preserved v1.0.x body)
- **Scheduler drain pass** in `app/tasks/scheduler.py:~820` converts `scanner._scan_events` into `ExtractionLog` rows per scan. Backward-compatible via `getattr(..., None) or []` — non-Outlook scanners unaffected.

### Not Changed

- **No Alembic migration.** State format change is app-managed via polymorphic `_parse_outlook_delta_state`.
- **No API contract changes.** All endpoints return identical shapes.
- **No frontend changes.** Existing Fix 8 panel displays `delta_resync` / `delta_bridge_overflow` outcomes as unknown outcomes (rank 0 in `OUTCOME_PRIORITY`); acceptable for the MVP since these events are rare.
- **No scheduler architectural change.** Same polling interval, same `scan_all_accounts` orchestration.

### Upgrade path

Zero-touch from v1.0.2. On first scan after upgrade:
- Each Outlook account's v0.9.x state (flat `{folder_id: ISO}`) is bridged to v1.1.0 format via a one-time `_delta_fetch_bridge` call per folder.
- Subsequent scans use `_delta_fetch_incremental` with the server-returned `delta_link`.
- Operators who need to roll back: set `OUTLOOK_DELTA_ENABLED=false` in `/etc/invoice-maid/invoice-maid.env` → next scan uses preserved v1.0.x polling. State preserved so flipping back on resumes delta seamlessly.

### Soak window confirmation

v0.9.1 email scanner hardening (deployed 2026-04-25 02:19) ran 13 days in production with zero anomalies, 11 new invoices correctly saved during the window. Phase A gate criteria green: no duplicate spikes, no error rate change, tier distribution stable. Design doc Task 0 `.sisyphus/plans/v1.1.0-delta-query.md` unblocked Phase B implementation.

### Verification

- `pytest --cov=app --cov-report=term-missing --cov-fail-under=100` → **682 passed, 100% coverage** (up from 631 in v1.0.2, +51 tests).
- All pre-existing Outlook scan tests migrated to `outlook_legacy_mode` fixture — they now verify the `_scan_v09_legacy` preserved body (the v1.0.x rollback contract).
- Playwright E2E suite unchanged (17 specs); v1.1.0 has no frontend impact.

### Deferred to a separate session

- **Oracle re-review** (Task 8 of the plan, maintainer-only gate) resuming session `ses_23f60d060ffevhyBG6HQGYnePm` — required before production deploy.
- **Production deploy + live smoke** (Task 9 of the plan, maintainer-only gate) — pending Oracle approval.

---

## [1.0.2] - 2026-04-25

### Theme

**Playwright E2E coverage expansion + one ship-blocking frontend bug caught.** Four new spec files cover the multi-user UX (self-registration, change-password with session revocation, admin panel) and the Fix 8 scan-log panel. The admin panel and Fix 8 tests surfaced a real production bug in `api/client.ts` that would have broken Fix 8 rendering for any scan with attached extraction logs — caught before reaching production.

### Fixed

- **`api.getExtractionLogs` frontend shape mismatch.** The `/scan/logs/{id}/extractions` endpoint returns `{items: ExtractionLog[]}` but the frontend treated `res.data` as the array directly, making `extractionLogs[log.id]` an envelope object instead of an array. `aggregateByEmail({items: [...]})` threw "not iterable" at render time. Fixed by returning `res.data.items ?? []`. This bug was silent in production because the v1.0.0 release (which introduced Fix 8 aggregation) had no production scan-log rows with multiple attached extraction_logs to trigger it — Playwright's seeded 2-email/6-row fixture was the first real render test.

### Added

- **Four new Playwright E2E spec files** (17 specs total, 21s runtime):
  - `e2e/fix8-scan-log.spec.ts` (3 tests): renders 2 email cards for the canonical Sam's Club retransmit, validates the Chinese summary banner counts, confirms the duplicate-badge "correctly deduped" tooltip, verifies the saved `invoice_no` appears on the saved-email card.
  - `e2e/register.spec.ts` (2 tests): new-user self-registration with `ALLOW_REGISTRATION=true` → lands on `/invoices` without Admin nav; password mismatch surfaces inline error without hitting the backend.
  - `e2e/change-password.spec.ts` (4 tests): profile dropdown opens, password rotation succeeds, success banner mentions session revocation, old password returns 401 after rotation, mismatched/reused-password rejected client-side.
  - `e2e/admin-panel.spec.ts` (6 tests): admin sees Admin nav link + non-admin doesn't + non-admin /admin visit redirects, role badges render correctly, anti-lockout (Delete button disabled on own row), deactivate toggles Status, promote↔demote round-trip, delete confirms via modal and removes row.

- **Four new `/api/v1/test-helpers/*` endpoints** for Playwright fixture composition:
  - `/reset-smoke` — **now auth-less** (still gated by `ENABLE_TEST_HELPERS=true`), lets specs that rotate the admin password mid-test restore the bootstrap admin without valid credentials.
  - `/seed-fix8-scenario` — seeds the 2-email/6-row canonical regression scenario (1 saved + 3 duplicate + 2 low_confidence extractions across `invoice.pdf`/`.ofd`/`.xml` from Sam's Club).
  - `/reset-users-to-admin-only` — deletes all non-admin users (cascades their data) so register.spec.ts can assume a clean slate.
  - `/seed-second-user` — idempotently seeds `second-user@smoke.invalid` with a pre-computed bcrypt hash (avoids ~300ms per spec run).

- **Admin restoration in `/reset-smoke`.** New `_restore_admin_from_bootstrap()` helper reinstates the bootstrap `ADMIN_PASSWORD_HASH`, `is_admin=True`, and `is_active=True` on every smoke reset, so change-password.spec.ts can rotate the admin password without needing a fragile per-spec afterEach rollback.

### Changed

- **`app/rate_limiter.py` now disables the slowapi limiter when `ENABLE_TEST_HELPERS=true`.** Every Playwright request routes from the same loopback IP, so the 10/min login + 5/min register caps would 429 mid-suite. The production safety guarantee (no deployment sets `ENABLE_TEST_HELPERS=true`) is documented inline.
- **Playwright webServer env:** `ALLOW_REGISTRATION: 'true'` added so register.spec.ts can exercise the real `/auth/register` path.
- **`vite.config.ts`:** unchanged from v1.0.1 (Vitest still wired).

### Verification

- `pytest --cov=app --cov-fail-under=100` → **631 passed, 100% coverage** (up from 619 tests in v1.0.0).
- `npx playwright test` → **17 passed (21s)**.
- `npm run build` → clean (303 KB / 93 KB gzipped, unchanged size class).
- `npm run test:run` (Vitest) → 23 passed, unchanged from v1.0.1.

### Upgrade path

Zero-touch from v1.0.1. One user-visible fix (the `getExtractionLogs` shape bug) means scans that *should* have rendered the Fix 8 panel will now actually render it; no schema, migration, or API contract changes.

---

## [1.0.1] - 2026-04-25

### Theme

**Frontend test infrastructure.** First Vitest suite lands — backfills unit coverage for the Fix 8 per-email aggregation helpers introduced in v1.0.0. No runtime behavior change; pure refactor + test scaffolding.

### Added

- **Vitest runner** (`vitest` ^1.6.1) wired into `vite.config.ts` with a `test` block scoped to `src/**/__tests__/**/*.test.ts`. New `npm test` (watch) and `npm run test:run` (single pass) scripts.
- **`frontend/src/views/scanAggregation.ts`** — extracted `aggregateByEmail`, `summarizeEmails`, `OUTCOME_PRIORITY`, and the `EmailAggregate` / `EmailCountBreakdown` interfaces out of `SettingsView.vue`'s `<script setup>` block into a standalone importable module. Pure TypeScript, zero Vue / DOM / I/O dependencies — testable in isolation.
- **`frontend/src/views/__tests__/scanAggregation.test.ts`** — 23 test cases across 3 `describe` blocks:
  - `aggregateByEmail` (12 tests): empty input, single email × 1 extraction, single email × 3 attachments (pdf/ofd/xml), **2-email duplicate-invoice_no scenario matching the 2026-04-20 Sam's Club incident**, missing-`email_uid` manual uploads, mixed valid/empty `email_uid`, outcome precedence regardless of iteration order, first-non-null `invoice_no` capture, `highest_tier` max aggregation with null-safety, unknown-outcome fallthrough guard, first-seen-wins for tied unknown outcomes.
  - `summarizeEmails` (4 tests): empty input, every known outcome bucketed correctly (12 distinct outcomes → correct bucket), **bucket-sum invariant** (`saved + duplicates + skipped + errors + not_invoice === total_emails`), and the canonical Sam's Club 6-row regression test.
  - `OUTCOME_PRIORITY` (6 tests): saved=success tie at 100, duplicate>skipped_seen (the 2026-04-20 investigation constraint), parse_failed>error (specificity), error=failed tie, not_vat_invoice=scam_detected tie, full precedence chain.

### Changed

- **`SettingsView.vue`** now imports `aggregateByEmail` and `summarizeEmails` from `./scanAggregation` instead of defining them inline. The ~90 lines of helper + type code moved out of the 1452-line component verbatim; template references unchanged. No visual, behavioral, or type-contract change.

### Why now

Handoff-v1.0.0 line 245 called out exactly these three functions as needing Vitest coverage. Shipping this during the v0.9.1 soak window (Oracle-mandated 3-7 day observation before shipping v1.1.0 Delta Query) means zero production risk and preserves test infrastructure maintenance velocity for the v1.1.0 implementation window ahead.

### Verification

- `npm run test:run` → 23/23 passing (692ms total)
- `npm run build` → clean (`vue-tsc -b` type-check + `vite build`, 303 kB / 93 kB gzipped, same size class as v1.0.0)
- Backend: untouched. 619 tests / 100% coverage unchanged.
- Production: still serving v1.0.0 at commit time of this entry.

### Upgrade path

Zero-touch from v1.0.0. No schema, no migration, no API contract change, no config change, no behavioral change. Backend restart optional but recommended to sync the version string reported by `/api/v1/health`.

---

## [1.0.0] - 2026-04-25

### Theme

**Stable multi-user release.** Fifteen alpha + one minor release took Invoice Maid from single-operator-only (v0.8.x) to a safely multi-tenant self-hosted product with hardened email scanning (v0.9.1). v1.0.0 caps that arc with a single user-visible UX fix — aggregating per-email scan results — and docs polish. No schema changes, no migration, no breaking API changes.

### Added — Fix 8: Per-email scan summary

The 2026-04-20 "missed invoice" investigation surfaced a UX pain point that was independent of the actual scanner defects fixed in v0.9.1: **when a scan log row is expanded, the extraction_logs were listed one-per-attachment, making a 2-email / 3-attachment-each retransmit look like "6 duplicates" instead of "1 invoice saved, 1 correctly deduped email"**. That's what prompted the user's confusion.

- **`aggregateByEmail()`** in `frontend/src/views/SettingsView.vue` groups `ExtractionLog` rows by `email_uid`. Each email becomes **one card**. The card's primary outcome badge is the highest-priority outcome across all attachments (precedence: `saved > duplicate > skipped_seen > low_confidence > parse_failed > error > not_invoice`).

- **`summarizeEmails()`** produces plain-language counts: `saved`, `duplicates`, `skipped`, `not_invoice`, `errors`, `total_emails` — counts **emails**, not extraction rows. A 2-email / 6-row scan now summarizes as "2 封邮件 · 保存 1 张新发票 · 去重 1 封", matching the user's mental model.

- **Per-email expanded panel** now shows:
  - A "Summary (by email)" banner with the plain-language counts at the top.
  - One card per email with the email's subject, primary outcome badge, extracted `invoice_no` (when present), and a chip row showing the individual attachment outcomes (pdf/xml/ofd × saved/duplicate/low_confidence).
  - The chip row's `title` tooltip includes `parse_method`, `parse_format`, and `error_detail` for low-level audit.
  - Explicit UI hint on the `duplicate` badge: "Same invoice_no already exists — correctly deduped, no action needed".

- **Kept from v0.9.1**: parse-method and classification-tier chips remain below the summary banner as a secondary forensic view. Operators who need the raw extraction-log-per-row view still have it via the chip tooltips.

### Changed

- **No backend changes in v1.0.0.** The aggregation is purely client-side over the existing `/api/v1/scan/logs/{id}/extractions` response.

### Why v1.0.0 now

Per Oracle review of the v1.0.0 release scope, this is the "stable multi-user + hardened scanner" release. The more architecturally risky Microsoft Graph Delta Query rewrite (would replace per-folder `receivedDateTime` watermarks with opaque delta tokens) is deferred to v1.1.0 and will ship with a runtime legacy-state bridge, operator kill-switch, and per-folder versioned state payload.

### Cumulative journey (v0.8 → v1.0)

| Version | Phase | Scope |
|---|---|---|
| 0.9.0-alpha.1 | 1 | DB-backed users + session revocation |
| 0.9.0-alpha.2 | — | Login form email-field fix |
| 0.9.0-alpha.3 | — | Email accepts unqualified hostname |
| 0.9.0-alpha.4 | 2 | Nullable `user_id` on 7 tenant tables |
| 0.9.0-alpha.5 | 3 | `NOT NULL` + FK + composite unique |
| 0.9.0-alpha.6 | 4a | Tenant isolation on every read path |
| 0.9.0-alpha.7 | 4b.1 | Per-user file storage layout |
| 0.9.0-alpha.7.post1 | — | Alembic `env.py` auto-loads `.env` (production recovery) |
| 0.9.0-alpha.8 | 5a | Self-service registration + change-password |
| 0.9.0-alpha.9 | 5b | Admin panel + orphan-directory scan |
| **0.9.0** | — | **Multi-user release cap** |
| **0.9.1** | — | **Email scanner + classifier hardening (8 defects from investigation)** |
| **1.0.0** | — | **Per-email scan summary UX + 1.0 cap** |

### Upgrade path

Zero-touch from v0.9.1:

1. `alembic upgrade head` — no new migrations. Confirms existing schema.
2. Service restart picks up the new aggregated-scan-view template.
3. First page load after upgrade shows the new "Summary (by email)" banner when an operator expands a scan-log row.
4. **No schema changes.** **No file-system changes.** **No API contract changes.** **No behavior change in the scanner or classifier.**

### Tests

- 619 passing, 100% coverage (unchanged from v0.9.1). The Fix 8 aggregation helpers are small pure TypeScript functions; no Vitest infrastructure exists in this project, and the existing Playwright smoke test exercises the login → invoice list → settings flow end-to-end.
- Frontend build clean (111 modules, 93 KB gzipped JS, 6 KB gzipped CSS — +3 KB JS for the aggregation + template).

### Deferred

- **v1.1.0 — Microsoft Graph Delta Query**: replace `receivedDateTime` watermarking with `/me/mailFolders/{id}/messages/delta`. Handles moved/restored/delayed emails that forward-only watermarks miss. Per Oracle review, needs state versioning, legacy-state bridge, operator kill-switch, and per-folder delta tokens — too much blast radius for the first 1.0 cut.

- **v1.x — Other items explicitly deferred from 0.9.1**:
  - Per-user AI/classifier settings (instance-wide default remains)
  - Per-user webhooks (single instance-wide `WEBHOOK_URL` remains)
  - Repository-pattern refactor (internal code organization, no user-visible change)

## [0.9.1] - 2026-04-25

### Theme

**Email scanner + classifier hardening.** Born out of a user investigation into a "missed invoice" report on 2026-04-20. The investigation concluded no invoice was actually missed (Sam's Club sent the same e-invoice number via two emails 247 seconds apart; the system correctly deduped), but surfaced **eight real defects** ranging from a frontend display bug to silent classifier false-negatives. This release bundles low/medium-risk fixes; a Delta-Query architectural rewrite of the Outlook scanner is deferred to v1.1.0 per Oracle review.

### Added

- **Alembic migration `0014_seed_default_trusted_senders`** — seeds seven well-known Chinese invoice-delivery domains into `classifier_trusted_senders` so tier-1 classification recognizes them out of the box: `qcloudmail.com` (Tencent Cloud Mail / Sam's Club / Walmart), `fapiao.jd.com` (JD.com), `shuidi.com` (水滴), `noreply@invoice.alipay.com` (Alipay), `inv.nuonuo.com` (诺诺网), `piaoyi.baiwang.com` (百望云), `eeds.chinatax.gov.cn` (国家税务总局). **Additive-only**: never overwrites an operator-configured value. Defensive against the `app_settings`-created-by-`create_all`-not-alembic schema-lifecycle wart — silently skips if the table doesn't yet exist on a fresh install. Downgrade is intentionally a no-op (we cannot distinguish "migration seeded this" from "operator configured this").

- **7 new Chinese keywords** in `INVOICE_KEYWORDS`: `购物凭证`, `消费凭证`, `购物发票`, `订单完成`, `交易成功`, `支付凭证`, `發票` (traditional). Before this, an email like "山姆会员商店购物发票" from a non-trusted sender with no attachments (only body-link invoices) would fail tier-1 keyword match → fall through to "no content or keywords" → `not_invoice` without ever hitting the LLM.

- **Domain-aware trusted-sender matching** in `EmailClassifier._sender_trusted`. Three pattern shapes now supported:
  - `user@domain.com` — exact-email match (prevents `notbilling@company.com` spoofing an `billing@company.com` trusted sender via substring)
  - `@domain.com` / `domain.com` — domain-suffix match (trusts every mailbox on the domain, with dotted-suffix support so `domain.com` matches `sub.domain.com`)
  - Other strings — legacy substring fallback (unchanged for pre-v0.9.1 instance settings, so no silent breakage after upgrade)

- **7 new classifier tests** (`tests/test_services/test_email_classifier.py`): new-keyword detection for all 7 additions, expanded body-scan window (verifies keyword at position 500 passes tier-1 and position 5000 does not), exact-email spoofing rejection, domain-pattern trusts all mailboxes on domain, display-name bracket handling, legacy substring compat, empty-pattern-ignored, malformed-bracket fallback.

- **5 new migration 0014 tests** covering every deployment path: row-missing seed, empty-string seed, operator-configured preserve, fresh-install-without-table skip, no-op downgrade.

### Changed

- **Outlook scanner now includes hidden folders**: `_iter_mail_folders()` in `backend/app/services/email_scanner.py` now passes `includeHiddenFolders=true` at both the root `/mailFolders` call and every `/childFolders` call. Without this, Microsoft Graph omits Clutter and some Archive configurations — invoice emails auto-sorted there by Outlook rules were silently dropped. Per Microsoft Graph docs: "By default, this operation does not return hidden folders. Use `includeHiddenFolders`."

- **Outlook scanner boundary filter `gt` → `ge`**: `receivedDateTime gt {watermark}` was strict-greater-than, which silently excluded any email whose `receivedDateTime` equaled the watermark (common when messages land in the same second or when server precision truncates to whole seconds). Now uses `ge`. The re-fetched boundary email is cheaply deduped by the existing `_was_attachment_seen` check in the scheduler (DB-backed per-attachment-filename seen-set) and the composite `UNIQUE(user_id, invoice_no)` constraint.

- **Classifier tier-1 body-scan window 200 → 2000 chars** (`email_classifier.py:140`). A keyword buried at body position 201+ now triggers a pass-to-LLM instead of an instant "no content or keywords" reject. Still bounded at 2000 to prevent performance issues on large emails.

- **LLM classify-cache TTL 30 days → 7 days** in `AIService._cache_expiry`. Previously, a single LLM false-negative on a recurring sender (subject+body-hashed cache key) would propagate for a month. Shortened to 7 days so classifier recall recovers within a week. Migration 0009's 30-day backfill for pre-existing rows is intentionally left at its legacy value — those entries age out on their original schedule.

- **Frontend `formatScanState()` is now account-type aware** (`frontend/src/views/SettingsView.vue`). Previously all account types used the IMAP/QQ parser expecting `{folder: {uid, uidvalidity, messages}}` structure, which for Outlook (whose state is `{folder_id: ISO_timestamp}`) produced the misleading "8 folders · 0 messages · UID unknown". Now outlook accounts render as "8 folders · last synced 2026-04-24 14:47:17"; IMAP/QQ path unchanged.

### Security

- **Trusted-sender substring-match vulnerability closed**. An operator-configured `billing@company.com` pattern previously matched `notbilling@company.com` via `in` substring check — allowing trivial spoofing by an attacker who registered a similar mailbox. The new exact-email mode blocks this while domain-suffix patterns (`@domain.com`) remain a concise way to trust an entire domain. Legacy non-email-shaped patterns fall through to substring for backwards compat with existing operator configs.

### Operational

- **Production investigation** of 2026-04-20 "missed invoice" confirmed **NO invoice was missed**. Sam's Club sent two emails 4 minutes apart containing the **same** e-invoice number `26317000001400210344` (¥409.20, buyer "上海米宗网络科技有限公司"). The first email's PDF was saved as invoice #232. The second email's PDF was correctly marked `duplicate` (invoice_no already claimed), its OFD was `low_confidence` (invoice_no missing in OFD parse), its XML was `duplicate` (LLM re-extracted the same invoice_no). The system worked as designed. This release improves the UX around such events (v1.0.0 will add a scan-summary banner) and hardens the scanner against the real bugs the investigation surfaced.

### Upgrade path

Zero-downtime from v0.9.0:

1. `alembic upgrade head` applies migration 0014 — seeds trusted senders if empty. Single UPDATE, sub-second.
2. Service restart picks up the new scanner filter (`ge`), new keyword list, new LLM cache TTL, new trusted-sender match logic.
3. Frontend scan-state display updates on next page load.
4. **No schema changes.** **No file-system changes.** **No API contract changes.**

### Dry-run validation

- Full 0001→0014 migration run against a copy of production DB: `classifier_trusted_senders` went from empty → seeded 7 values in under a second. `classifier_extra_keywords` left untouched. `alembic_version` advanced to `0014_seed_default_trusted_senders`.
- 619 tests pass at 100% coverage.
- CI-simulated run clean.
- Frontend build clean (111 modules, 92 KB gzipped JS).

### Tests

- 619 passing, 100% coverage (+14 from v0.9.0): 7 classifier + 5 migration 0014 + 1 malformed-bracket + 1 body-scan-upper-bound.

### Deferred to v1.0.0

- **Fix 8 — Scan summary UX**: aggregate `extraction_logs` by `email_uid`, show "N invoices saved, M duplicates" banner after each scan. Frontend-only; will clarify the "looks like something was missed" perception for users.

### Deferred to v1.1.0

- **Fix 9 — Microsoft Graph Delta Query**: replace `receivedDateTime` watermarking with `/me/mailFolders/{id}/messages/delta`. Per Oracle review, this is an internal scanner-engine rewrite with high blast radius ("all Outlook email scanning"); not appropriate for a 1.0 cut. Will ship with runtime legacy-state bridge migration, operator kill-switch, and per-folder delta token persistence.

## [0.9.0] - 2026-04-21

### Theme

**v0.9.0 final: multi-user is ready for production.** This release is a docs-and-version-bump cap on a nine-alpha journey (alpha.1 → alpha.9) that took Invoice Maid from single-operator-only to a safely multi-tenant self-hosted product. Every alpha from here has shipped to production sequentially and remains in the release history — this is the canonical "multi-user is done" tag.

### What changed since the last alpha (alpha.9)

- **Version**: `0.9.0a9` → `0.9.0`
- **README**: new "Multi-User" section documenting architecture, single-user/multi-user mode switching, admin panel capabilities, and change-password behavior
- **README positioning**: updated from "single-user self-hosted" to "self-hosted with multi-user support"
- **`.env.example`**: added `ADMIN_EMAIL` (previously implicit) and `ALLOW_REGISTRATION` with explanatory comment
- **No code changes** — all behavior already landed in alpha.7 / alpha.8 / alpha.9 and is already running in production

### Cumulative changelog (alpha.1 → v0.9.0)

| Phase | Version | Scope |
|---|---|---|
| 1 | alpha.1 | DB-backed users + session revocation |
| — | alpha.2 | Login form email-field fix |
| — | alpha.3 | Login accepts unqualified-hostname emails |
| 2 | alpha.4 | Nullable `user_id` columns on tenant tables |
| 3 | alpha.5 | `NOT NULL` + FK + composite unique on tenant tables |
| 4a | alpha.6 | Tenant isolation on every read path |
| 4b.1 | alpha.7 | Per-user file storage |
| — | alpha.7.post1 | Alembic `env.py` now auto-loads `.env` (production recovery) |
| 5a | alpha.8 | Self-service registration + change-password |
| 5b | alpha.9 | Admin panel (list/toggle/delete users + orphan scan) |
| — | **v0.9.0** | **Documentation cap on the multi-user journey** |

### What works now

- **Two-user deployment**: set `ALLOW_REGISTRATION=true`, a new user registers at `/register`, they get their own isolated data/accounts/files; admin deactivates/promotes/deletes them via `/admin`.
- **Tenant isolation**: 22 dedicated tests prove every endpoint filters by `user_id` and returns 404 (not 403) for cross-tenant lookups. A user cannot see another user's invoices, email accounts, scan logs, saved views, or files.
- **File-layer isolation**: two users with identical canonical filenames get separate files in separate subdirectories. No overwrite risk.
- **Anti-lockout**: admin cannot deactivate self, demote last admin, or delete self. An instance always has at least one admin.
- **Session revocation**: changing your password revokes every other session on every other device. Stolen tokens on lost phones stop working.

### Tests

- 605 passing, 100% coverage (unchanged from alpha.9).

### Not included (explicitly deferred)

These remain instance-wide in v0.9.0; per-user scoping is a future release:

- **LLM cache** (`llm_cache` table): intentionally shared. Two users uploading structurally identical invoices pay for only one LLM call between them.
- **AI / classifier settings** (`app_settings` table, `/api/v1/settings/ai`, `/api/v1/settings/classifier`): instance-wide. Per-user overrides with instance fallback are a future release.
- **Webhooks** (`WEBHOOK_URL` env var): instance-wide. Per-user webhooks with per-user secrets are a future release.
- **Repository-pattern refactor**: inline `select()` queries across 16 files remain inline. No user-visible change.
- **`invoice-maid-upgrade` PEP 440 sort**: the deploy script's default tag-resolution is not PEP 440-aware and may pick `.post1` tags over `.alpha.N+1`. Workaround: `--tag vX.Y.Z` explicitly. Lives in deploy tooling, not this repo.

### Upgrade path

Zero-touch from alpha.9. No schema changes, no migration, no config changes. Version tag updates; `/api/v1/health` begins reporting `"version": "0.9.0"`.

## [0.9.0-alpha.9] - 2026-04-21

### Theme

Phase 5b of the multi-user transition: **admin panel**. Admins can now see every user on the instance, toggle activation, toggle admin status, rename emails, and delete users (with full cascade to invoices, files, scan logs, etc.). A startup orphan-directory scan surfaces any `users/{id}/` directories left behind on disk by interrupted deletions. With this release, a self-hosted instance becomes safely operable with multiple users — an admin has real control.

### Added

Backend:

- **`AdminUser` dep** in `app/deps.py` — raises 403 (not 404) when a non-admin caller hits an admin endpoint. 403 is correct here because the endpoint's existence is public in the OpenAPI schema; the server is refusing the action, not hiding the URL. This is deliberately the opposite of `assert_owned`'s 404 (which hides resource existence from the wrong user).

- **`GET /api/v1/admin/users`** — list all users with email, is_active, is_admin, created_at, and a computed `invoice_count` (outer-join aggregate so users with zero invoices still appear).

- **`PUT /api/v1/admin/users/{id}`** — patch user attributes: `is_active`, `is_admin`, or `email`. Guardrails: admin cannot deactivate themselves; admin cannot demote themselves from admin if they are the only admin. Email changes validate format (must contain `@`, not at start/end) and reject duplicates with 409.

- **`DELETE /api/v1/admin/users/{id}`** — delete user and cascade-wipe all their data. Admin cannot delete themselves. The handler explicitly deletes dependent rows in FK-safe order (CorrectionLog, ExtractionLog, WebhookLog, SavedView, Invoice, ScanLog, EmailAccount, UserSession) rather than relying on DB-level CASCADE — defensive against config drift where an alembic run skips the app's `foreign_keys=ON` hook. Then removes the user's per-user file directory via `FileManager.delete_user_files`.

- **`FileManager.delete_user_files(user_id)`** (shipped in alpha.7 as scaffolding) is now live — invoked by the admin delete endpoint and the orphan scan.

- **Startup orphan-directory scan** in `app/main.py` lifespan (`_scan_orphan_user_directories`): walks `STORAGE_PATH/users/*`, logs a WARNING for any numeric subdirectory whose user_id has no matching row in `users`. Does NOT auto-delete — operator-visible, not operator-replaceable. Silently skips non-numeric entries (READMEs, operator debris, etc.).

- **17 new backend tests** in `tests/test_api/test_admin.py` covering every endpoint × (admin, non-admin, unauthenticated) combination, every guardrail (self-deactivate, last-admin-demote, duplicate email, malformed email, missing user), the cascade delete contract, and the admin-delete-files-from-disk contract. Plus 3 orphan-scan tests covering the happy path (warns on orphan), the no-users-dir edge case, and the non-numeric-entry edge case.

Frontend:

- **`AdminView.vue`** — single-page user management with a table (Email, Status badge, Role badge, Joined, Invoices, Actions). Row actions: Deactivate/Activate (confirm only for deactivate), Promote/Demote (confirm always), Delete (modal with explicit "cannot be undone" warning + invoice count). Shows inline success/error banners. Current-user gets a subtle `(you)` tag and the delete button is disabled on their own row.

- **Admin nav link** in `AppLayout.vue` — only visible to admins (`v-if="authStore.isAdmin"`), styled with the amber accent to distinguish from regular nav.

- **`/admin` route** with `requiresAdmin: true` meta, guarded by the router — non-admins are redirected to `/invoices` without a visible error.

- **`AdminUserSummary` and `AdminUserPatch` types**, plus three API client methods (`adminListUsers`, `adminUpdateUser`, `adminDeleteUser`).

### Changed

- **Admin delete path is now resilient to DB-level FK config drift.** Production has `PRAGMA foreign_keys=ON` via the app's connect hook and migration 0012's CASCADE FKs would handle the cleanup, but the handler no longer relies on either. Explicit per-table deletion in FK-safe order is defensive and matches what `FileManager.delete_user_files` already does for the disk side.

- **Lifespan boot now logs orphan user storage directories.** A production with one user will log nothing. An instance where user 2 was deleted in a past release where the API handler crashed between DB commit and file delete would see a WARNING on the next boot.

### Security

- **Admin-only enforcement at dep layer, not per-endpoint.** The `AdminUser` dep is applied via dependency injection, so it's structurally impossible to ship a new admin endpoint that forgets the guard — the endpoint's parameter list enforces it. Same pattern `assert_owned` uses for tenant isolation, same failure mode (403 vs 404 was a deliberate design choice, documented in the dep docstring).

- **Anti-lockout invariants**: admin cannot deactivate self (would lock out the instance), cannot demote last admin (would leave no admins), cannot delete self (would orphan the admin-user slot).

- **No DB-level trust**: the delete handler explicitly wipes dependent rows in FK-safe order. Even if a future deployment accidentally disables `PRAGMA foreign_keys`, the admin delete is still correct.

### Upgrade path

Zero-touch for v0.9.0-alpha.8 deployments. No schema changes, no migration, no config changes.

On first boot after the upgrade, the service logs will show one INFO line per valid user directory (if any) and one WARNING per orphan directory. For a typical single-user install, there's exactly one user directory (`users/1/`) and no orphans, so the log is silent.

### Tests

- 605 passing, 100% coverage (+21 from v0.9.0-alpha.8).
- Frontend build clean (111 modules, 92 KB gzipped JS, 6 KB gzipped CSS — +9 KB JS for AdminView).
- CI-simulated run clean.

### Not included (deferred to v1.0)

- **Per-user AI/classifier settings**: instance-wide remains the default. `LLM_BASE_URL`, `LLM_API_KEY`, etc. are shared across all users.
- **Per-user webhooks**: `WEBHOOK_URL` env var remains the instance-wide default.
- **Repository-pattern refactor**: inline `select()` queries across 16 files. No user-visible change.
- **`invoice-maid-upgrade` PEP 440 sort fix**: git's `-v:refname` sort is not PEP 440-aware and may pick `.post1` tags over `.alpha.8`. Workaround: `sudo /usr/local/sbin/invoice-maid-upgrade --tag vX.Y.Z-alphaN` explicitly. A proper fix lives in the deploy tooling, not this repo.

## [0.9.0-alpha.8] - 2026-04-21

### Theme

Phase 5a of the multi-user transition: **authentication UX**. Users finally have an identity visible in the app, a self-service registration flow (gated by `ALLOW_REGISTRATION`), and a change-password flow that cleans up stolen tokens on other devices. Admin-panel user management comes in the next release (alpha.9).

### Added

Backend:

- **`POST /api/v1/auth/register`** — create a new non-admin user and return a session token. Gated by `ALLOW_REGISTRATION` env var (default `false` for security). Rate-limited to 5 requests/minute. Validates email format (must contain `@`, not at start or end), password length (8–128 chars), and password confirmation match. Returns 403 when disabled (distinguishable from 404 so a frontend can show "registration is disabled" rather than 404-lying). 409 on duplicate email.

- **`PUT /api/v1/auth/me/password`** — change the caller's password. Verifies the current password server-side (bcrypt), hashes the new one, then revokes every OTHER session for the user so stolen tokens on lost/stolen devices stop working immediately. The caller's current session stays valid — no forced re-login on this device. Validates new-vs-confirm match and new-must-differ-from-current.

- **`ALLOW_REGISTRATION` setting** in `app/config.py`. Defaults to `false`; operators set to `true` in `.env` (or systemd environment) to open self-service registration.

- **`hash_password()` in `app/services/auth_service.py`** — bcrypt wrapper, same algorithm the bootstrap admin uses via `ADMIN_PASSWORD_HASH`. Test harness stubs `bcrypt.hash` with a deterministic `hashed:{plain}` fake.

- **13 new backend tests** covering every branch: registration disabled/enabled/duplicate/password-mismatch/bad-email/bad-email-edges/short-password, change-password success/wrong-current/mismatch/same-as-current/unauthenticated/peer-user-isolation. The change-password session-revocation behavior has dedicated coverage proving (a) other sessions for the SAME user get revoked, (b) sessions belonging to OTHER users do not get touched (tenant-isolation invariant for the side-effect).

Frontend:

- **`UserInfo` type** in `src/types/index.ts`: `{id, email, is_active, is_admin, created_at}`.

- **Auth store extended** (`src/stores/auth.ts`):
  - `user: UserInfo | null` state
  - `isAdmin` getter
  - `register(email, password, passwordConfirm)` action
  - `fetchMe()` action (calls `GET /auth/me`, populates `user`)
  - `changePassword(current, new, confirm)` action
  - `logout()` now also clears `user`

- **App-init `fetchMe()` call** in `src/main.ts`: if a token is present in localStorage at startup, fetch the user profile before mounting the app.

- **`RegisterView.vue`**: three-field form (email, password, confirm), client-side validation (password match + min length), submits via `authStore.register`. Handles 403 with a distinct "Registration is disabled — contact administrator" message. Links to login. Router guard redirects already-authenticated users to `/invoices`.

- **LoginView** now has a "Don't have an account? Sign up" link.

- **AppLayout user menu**: replaces the bare "Logout" button with a profile dropdown showing user initials + email + admin badge (if applicable), with a "Change password" menu item that opens a modal. The modal has client-side validation (match + min length + new-vs-current), posts to `PUT /auth/me/password`, and shows a success banner explaining that sessions on other devices have been signed out.

- **Router guard**: `/login` and `/register` redirect to `/invoices` if the user is already authenticated, so an accidental visit to `/login` while signed in doesn't require a fresh login.

### Changed

- **Login flow now hydrates the user profile** before navigating to `/invoices`. A successful `POST /auth/login` is immediately followed by `GET /auth/me` so the AppLayout shows the user's email without waiting for a subsequent navigation.

- **401 auto-logout** continues to work as before — `api/client.ts` interceptor clears the store and redirects to `/login` on any 401, which means a password-changed-on-another-device token sees a clean transition.

### Upgrade path

Zero-touch for v0.9.0-alpha.7 deployments. No schema changes, no migration, no config changes. `ALLOW_REGISTRATION` defaults to `false`, so production remains single-user and closed.

To enable self-service registration:
```
# /etc/invoice-maid/invoice-maid.env
ALLOW_REGISTRATION=true
```
Then restart the service. New registrations create non-admin users. The admin can later deactivate misbehaving accounts via the admin panel (alpha.9).

### Security

- **Information-disclosure**: registration-disabled returns 403 (not 404) to distinguish "feature turned off" from "URL doesn't exist." This is a deliberate product decision — the endpoint's existence is public knowledge (anyone can try it); what's secret is the user database, which 403 does not leak.

- **Session revocation on password change**: the `PUT /auth/me/password` endpoint revokes every other session for the same user. Combined with JWT expiry (default 24 hours), this closes the window where a stolen token survives a password rotation.

- **Tenant isolation for the revocation side-effect**: session revocation is scoped to `user_id == current_user.id`. A user changing their password cannot affect other users' sessions. This invariant has a dedicated test (`test_change_password_only_revokes_other_users_not_peers`) to prevent regression.

### Not included (deferred)

- **Admin panel** — backend `/admin/users` endpoints + frontend AdminView. Ships in alpha.9.
- **Startup orphan-directory scan** — logs WARN if a `users/{id}/` subdirectory exists on disk but no `users.id` row in DB. Ships in alpha.9 alongside the admin delete flow.
- **Per-user AI / classifier settings** — deferred to post-v0.9.0.
- **Per-user webhooks** — deferred to post-v0.9.0.

### Tests

- 584 passing, 100% coverage (+13 from v0.9.0-alpha.7.post1). All new tests are in `tests/test_api/test_auth.py`.
- Frontend build clean (109 modules, 90 KB gzipped JS, 6 KB gzipped CSS).
- CI-simulated run clean.

### Alpha designation

Still `0.9.0-alpha` because the admin panel is not yet shipped. A second user created via `POST /auth/register` works correctly (full tenant isolation from alpha.6, per-user file storage from alpha.7), but there's no UI path for an admin to see or manage them. That ships in alpha.9.

## [0.9.0-alpha.7.post1] - 2026-04-21

### Hotfix for 0.9.0-alpha.7 migration 0013

**Problem**: On deployments where `STORAGE_PATH` lives in `backend/.env` rather than being set as a systemd-level environment variable, alembic's `env.py` did not load `.env` before running migrations. Migration 0013's `_derive_storage_path` consequently hit its URL-derived fallback (`{db_parent.parent}/invoices`), which on production resolved to a path that did not contain the actual invoice files. Every row in `invoices.file_path` was rewritten to `users/{user_id}/invoices/{filename}` as expected, but the files themselves were NOT moved — they stayed at the flat layout. Downloads for every existing invoice would have returned 404 if not for the manual recovery.

**Manual recovery on production**: all 239 flat files were moved to their DB-declared `users/1/invoices/` subdirectory via a one-off script before any user-visible impact. Production recovered before the end of the deploy window.

**Fix in this release**:

1. **`alembic/env.py` now auto-loads `backend/.env` on every invocation** via python-dotenv (already a transitive dependency). `load_dotenv(override=False)` respects any env vars already set by the caller, so systemd-level vars continue to win. Honors `ALEMBIC_SKIP_DOTENV=1` as a test-only escape hatch.
2. **Migration 0013 now logs the resolved `STORAGE_PATH` at the start of both upgrade and downgrade** so operators can immediately spot a misresolution from the log line itself: `migration 0013 storage_path=... dry_run=...`.
3. **Two regression tests** now set `ALEMBIC_SKIP_DOTENV=1` so they can exercise the missing-env fallback branches cleanly regardless of whether the developer has `.env` in their workspace.

### Why a `.post1` and not `alpha.8`?

`alpha.8` is reserved for the next planned feature slice (registration flow). A `.post1` post-release per PEP 440 is the right label for "same feature scope as `.7`, bug-fix only." Operators upgrading from `.7` directly to a later release (`alpha.8`, etc.) will transit through this fix automatically; no extra action needed.

### Tests

571 passing, 100% coverage (no new tests — the two tests that already exercised these fallback branches now use `ALEMBIC_SKIP_DOTENV=1` to neutralize the dev `.env` so they reliably fail if the fix regresses).

## [0.9.0-alpha.7] - 2026-04-21

### Theme

Phase 4b.1 of the multi-user transition: **per-user file storage**. Invoice files now live under `STORAGE_PATH/users/{user_id}/invoices/` instead of a flat directory. The canonical filename is deterministic from invoice metadata (`buyer_seller_invoiceno_date_amount.pdf`); under the flat layout, two users who legitimately owned invoices with identical metadata would generate the same filename and silently overwrite each other's files. Per-user subdirectories make that collision structurally impossible.

### Added

- **`FileManager.save_invoice(..., user_id: int)`** — keyword-only `user_id` parameter. Creates `users/{user_id}/invoices/` under `STORAGE_PATH` on demand, writes the file there, returns a relative path prefixed with `users/{user_id}/invoices/` that round-trips cleanly through `get_full_path`, `stream_zip`, and `delete_invoice_file`.

- **`FileManager.delete_user_files(user_id: int)`** — recursively removes the per-user invoice directory (`users/{user_id}/`), returns the count of files removed. Used by the upcoming admin `DELETE /admin/users/{id}` endpoint and by the planned startup orphan-directory scan.

- **Alembic migration `0013_migrate_files_to_user_subdirs`** — data migration that:
  1. Iterates every `invoice` row
  2. For each row: if `file_path` already starts with `users/`, skip (idempotent); if the flat file exists, move it to `users/{user_id}/invoices/{filename}` and update `file_path` in DB; if the flat file is missing on disk (deleted manually, storage wipe, stale row), update `file_path` in DB only and log WARNING (preserves the row for audit; API correctly returns 404 for download attempts, same as before); if the new path already exists (partial-run recovery), skip the move but still update DB.
  3. Logs every action (INFO/WARNING) so operators can audit the migration after the fact via `journalctl`.
  4. Honors `DRY_RUN=1` env var: logs every intended action without touching disk or DB. Useful on production DB copies for pre-flight validation. Note: `alembic_version` is still bumped by alembic itself during a dry-run pass; operators re-running DRY_RUN must re-copy the DB between runs (standard alembic operational practice).
  5. Downgrade reverses the moves cleanly: files move back to the flat layout, `file_path` becomes bare filename. Same idempotency rules apply in reverse.

- **10 new migration tests** covering every branch:
  - Normal upgrade with existing file → move
  - Skip already-migrated rows (upgrade is idempotent)
  - Missing-on-disk row → DB update only
  - New path already populated (partial-run recovery)
  - DRY_RUN mode is read-only
  - Downgrade reverses the move cleanly
  - Downgrade skips already-flat rows
  - Downgrade missing-on-disk path
  - Downgrade collision (flat file already exists) → DB update only
  - Storage path fallback: env var → URL-derived → `./data/invoices`

- **4 new FileManager tests**:
  - Duplicate-filename collision within a user (existing behavior, now with `user_id`)
  - Tenant-isolation: two users with identical canonical filenames get separate files in separate subdirs
  - `delete_user_files` happy path (removes subdirectory, returns count)
  - `delete_user_files` no-op for unknown user
  - `delete_user_files` handles `shutil.rmtree` failure gracefully (returns 0, leaves directory intact)

### Changed

- **Every invoice-writing call site passes `user_id`**:
  - `tasks/scheduler.py` — already had `user_id` in scope from Phase 3, now passed to `file_mgr.save_invoice(..., user_id=user_id)`
  - `services/manual_upload.py` — same, now threaded through
  - `api/test_helpers.py` — seeder uses `admin.id` from the just-in-time admin lookup added in Phase 3

- **Invoice-file read sites are unchanged**. `FileManager.get_full_path()`, `stream_zip()`, `delete_invoice_file()` all accept the already-prefixed relative path — no user_id parameter needed because the security boundary is the tenant-scoped `db.get(Invoice, id)` upstream, not the filesystem layer.

### Upgrade path

Zero-touch for v0.9.0-alpha.6 deployments:

1. `alembic upgrade head` applies migration 0013.
2. Every file under `STORAGE_PATH/*.{pdf,xml,ofd}` owned by an invoice row is moved into `STORAGE_PATH/users/{user_id}/invoices/`. Orphan files with no corresponding DB row are left at the root (the migration only touches rows, not disk contents without a DB record).
3. `invoices.file_path` column is rewritten for every row to the new `users/{user_id}/invoices/{filename}` form.
4. The service restart is a no-op — the app continues to work immediately because `FileManager.get_full_path()` resolves whatever relative path is in `file_path`.
5. New uploads and scanner-discovered invoices go directly to per-user subdirectories.

Rollback: `alembic downgrade 0012_tighten_user_id_constraints` reverses every move. Files return to the flat layout; `invoices.file_path` becomes bare filenames. Missing-on-disk rows are rewritten in DB only (same idempotency rule as upgrade). Empty `users/` tree is left in place for operator cleanup.

### Dry-run validation

Migration was dry-run against a fresh copy of the production database before shipping:

- **DRY_RUN=1 pass**: 239 files would be moved, 0 already migrated, 0 missing on disk, 0 collisions. Zero disk changes; zero DB row changes (alembic version bump is outside migration scope).
- **Real run pass**: 239 files moved in under 0.5 seconds; all 239 `invoices.file_path` values updated to `users/1/invoices/{filename}`; 18 orphan files at root (files with no DB row, legitimate debris) correctly left alone.
- **Downgrade roundtrip**: 239 files moved back to flat layout, every `file_path` reverted to bare filename, 0 `users/`-prefixed paths remaining in DB.

### Tests

- 571 passing, 100% coverage (+15 from v0.9.0-alpha.6): 10 migration tests, 4 FileManager tests, 1 regression for the `delete_user_files` rmtree-failure branch.
- Existing 556 tests pass unchanged — only the single pre-existing FileManager test needed its assertions updated for the new `users/{user_id}/invoices/` path prefix.
- CI-simulated run clean: full 0001 → 0013 migration chain, fresh-install path runs end-to-end, Playwright smoke seeder updated to pass `user_id=admin.id`.

### Security

- **Eliminates silent cross-user file overwrites**. Before this release, if two users legitimately owned invoices with identical canonical metadata (`buyer_seller_invoiceno_date_amount`), the second user's upload would overwrite the first user's file on disk. With per-user subdirectories, this is structurally impossible. The production single-user deployment was never at risk (only one user existed), but any future second-user deployment would have hit this immediately. Fixed pre-emptively.

### Not included (deferred)

- **Registration flow and admin panel** — next up in alpha.8 / alpha.9.
- **Per-user AI / classifier settings** — instance-wide remains the default.
- **Per-user webhooks** — instance-wide `WEBHOOK_URL` env var remains the default.
- **Repository-pattern refactor** — internal code organization only, no user-visible change, deferred to post-v0.9.0.

### Alpha designation

Still `0.9.0-alpha` because Phase 5 (registration flow + admin panel) is not yet shipped. This release makes a future multi-user deployment **physically safe** at the filesystem layer — it does not make one usable. The existing single-user production deployment is unchanged and unaffected.

## [0.9.0-alpha.6] - 2026-04-21

### Theme

Phase 4a of the multi-user transition: **tenant isolation on every read path**. Every API endpoint now filters by `user_id`. Every `db.get(...)` for a tenant-scoped row is wrapped in an ownership guard that returns 404 — not 403 — for rows belonging to other users, to avoid leaking existence through a distinguishable status code. A second user calling any endpoint sees their own data only; cross-tenant reads, updates, deletes, downloads, exports, searches, and stats queries are structurally impossible.

This is a **security** release. Without it, creating a second user (Phase 5) would immediately break tenant isolation — every read path treated the database as single-tenant.

### Added

- **`assert_owned(resource, user)` in `app/deps.py`** — every endpoint that does `db.get(Model, id)` now wraps the result in this helper. Raises 404 with detail `"Not found"` if the row is missing or belongs to a different user. 404 (not 403) is deliberate: a 403 would leak that the resource exists for someone else. Docstring in-place explains the security tradeoff so future refactors don't silently regress.

- **`SearchService` takes `user_id` on every entry point** — `search_fts`, `search`, and `fetch_invoices_by_ids` all require a `user_id` parameter and filter the ORM hydration query by `Invoice.user_id == user_id`. The FTS5 MATCH branch still queries the shared FTS index for candidate rowids (FTS5 has no user concept), then hydrates through the tenant-scoped SELECT — this is safe because the ORM filter, not the FTS index, is the security boundary. `search_semantic` and `similar_invoice_ids` are documented as "caller must apply own tenant filter" since the shared sqlite-vec index similarly has no user concept; every call site passes through a scoped hydration step afterwards.

- **Tenant-scoped queries on every endpoint**:
  - `GET/PUT/DELETE /invoices/{id}`, `/invoices/{id}/similar`, `/invoices/{id}/download` — guarded by `assert_owned`
  - `GET /invoices` (list), `/invoices/export` — filter through `SearchService` with `user_id`
  - `POST /invoices/search` (semantic) — filter through `SearchService` with `user_id`
  - `POST /invoices/batch-delete` — selects only invoices owned by caller; other-user IDs in the payload are silently ignored (no 403, no per-id error — that would leak existence)
  - `POST /invoices/batch-download` — 404 if no owned invoices match the payload
  - `PUT /invoices/{id}` duplicate-check: the `invoice_no` uniqueness SELECT is scoped to `Invoice.user_id == current_user.id`, so two users may legitimately own invoices with the same `invoice_no`
  - `GET /accounts` (list), `PUT/DELETE /accounts/{id}`, `/accounts/{id}/test-connection`, `/oauth/initiate`, `/oauth/status` — all filter/guard by `user_id`
  - `GET /scan/logs` (list), `/scan/logs/{id}/extractions`, `/scan/logs/{id}/summary` — all filter/guard by `user_id`; the `scan_log.user_id` guard runs before the extraction query, so a user cannot enumerate another user's extraction logs even by guessing scan_log IDs
  - `POST /scan/trigger full=true` — the "reset `last_scan_uid`" sweep only touches accounts owned by the caller
  - `GET /stats` — every aggregation (total, monthly, top sellers, invoice types, extraction methods, avg confidence, last scan, active accounts) now filters by `user_id`. Two users see two independent dashboards.
  - `GET /views`, `DELETE /views/{id}` — filter/guard by `user_id`

- **Service-layer duplicate checks scoped to user**:
  - `tasks/scheduler.py` pre-flush `invoice_no` SELECT uses `Invoice.user_id == user_id`
  - `services/manual_upload.py` pre-flush and race-path `invoice_no` SELECTs both use `Invoice.user_id == user_id`

- **`tests/test_api/test_tenant_isolation.py`** — 22 tests, one per endpoint family. Each test seeds resources under `admin_user` (user 1), calls the endpoint with `second_auth_headers` (user 2), and asserts:
  - Direct-lookup endpoints return 404 with body `{"detail": "Not found"}` (never a resource-specific string like `"Invoice not found"` that would leak existence)
  - List + stats + export + semantic endpoints return empty / zero
  - Batch operations silently no-op on other-user IDs
  - The admin's original resource is untouched after the second user's attempt
  - Manual-upload duplicate check: user 2 can upload an invoice with the same `invoice_no` as user 1's existing invoice, and the upload succeeds (not a duplicate from the upload path's perspective; still a duplicate for user 2 only if they uploaded it themselves)

- **`second_user` and `second_auth_headers` fixtures in `tests/conftest.py`** — seeds a second distinct user with its own session token so tenant-isolation tests can exercise two-user flows without bespoke setup.

### Changed

- **404 response body is now generic `{"detail": "Not found"}`** — previously endpoint-specific (`"Invoice not found"`, `"Saved view not found"`, etc.). This is a security improvement: a distinguishable detail string for each resource kind leaks which kind of thing exists at that ID for another user. Downstream test suites and API consumers that asserted the old strings need updating. The HTTP status code is unchanged.

- **Test fixtures updated** — existing unit tests that directly inserted `ScanLog`, `EmailAccount`, `ExtractionLog`, `Invoice` rows now seed `user_id` from the `admin_user` fixture; the `create_*` factory fixtures in `conftest.py` do this automatically. No API test needed behavior changes — the assertions still hold — but a handful of unit tests that literally asserted `"Invoice not found"` as a 404 body needed their detail strings relaxed to `"Not found"`.

### Security

- **Information-disclosure hardening**: every 404 returned by a tenant-scoped endpoint is now indistinguishable between "no such ID anywhere" and "exists, but not yours." Before this release, the endpoint-specific detail strings (`"Scan log not found"`, `"Saved view not found"`, etc.) didn't actively leak because there was only one user — but under a multi-user deployment they would have. Fixed pre-emptively.

- **Search index guarantees**: FTS5 and sqlite-vec are shared-content indexes with no user concept; the security boundary is the ORM hydration step (`WHERE invoices.user_id = ?`). Documented inline in `SearchService` so a future "optimization" that returns `invoices_fts` rowids directly, without hydrating, can't accidentally bypass tenant isolation.

### Not included (deferred to future phases)

- **Per-user file-storage layout.** Invoice PDFs are still stored in a single `STORAGE_PATH` directory, keyed by invoice-number-derived filenames. The `/invoices/{id}/download` endpoint is tenant-safe because it resolves the path through the tenant-scoped `db.get(Invoice, id)` — the filesystem has no user concept, but it doesn't need one as long as the DB lookup gates access. Splitting storage into per-user subdirectories is a cleanup for v0.9.0-alpha.7.

- **Per-user LLM cache scope.** `LLMCache` remains shared across users; identical prompt/response pairs are cached once for the whole instance. This is a feature, not a bug, for single-org deployments — it avoids paying for the same LLM call twice just because two users uploaded structurally identical invoices. A future "LLM cache per tenant" mode is trackable under Phase 5.

- **Per-user `app_settings`, `user_sessions`, webhook config, AI settings.** These remain instance-wide by design. Multi-tenant scoping of these is Phase 5 work.

- **Registration flow / admin UI.** A second user cannot yet be created through the UI. This release makes it safe to add the feature — the database and read paths are now structurally tenant-isolated.

### Upgrade path

Zero-touch for v0.9.0-alpha.5 deployments. No schema changes, no migration, no config changes. The existing single-user production deployment continues to work identically: the sole `users[1]` row owns everything, and every tenant filter is effectively a no-op on its queries because `user_id == 1` matches all rows.

### Dry-run validation

Production DB copied; a second user was inserted with `id=2`; tenant-scoped SELECTs were run against all seven tenant tables. Result: `user_id=2` returned zero rows across the board (239 invoices, 3 accounts, 85 scan logs, 273,580 extraction logs, 1 correction log, 0 saved views, 0 webhook logs all remain owned by `user_id=1`). The tenant filter works correctly on production-shape data.

### Tests

- 556 passing, 100% coverage (+22 from v0.9.0-alpha.5): 22 new tenant-isolation tests covering every endpoint family.
- Existing 534 tests all pass without semantic change — only detail-string assertions updated where the generic 404 body replaced resource-specific strings.
- CI-simulated run clean: the app boots from environment variables alone and runs the full 0001 → 0012 migration chain.

### Alpha designation

Still `0.9.0-alpha` because Phase 5 (admin UI, registration flow, per-user settings scoping) is not yet shipped. This release makes a multi-user deployment **safe** — it does not make one **useful**. The existing single-user production deployment is unchanged and unaffected.

## [0.9.0-alpha.5] - 2026-04-21

### Theme

Phase 3 of the multi-user transition. The seven tenant-scoped tables now carry `NOT NULL user_id` columns with `CASCADE` foreign keys to `users.id`, and `invoices` enforces per-user uniqueness on `(user_id, invoice_no)` instead of the old global `UNIQUE(invoice_no)`. The schema is now structurally ready for a second user — Phases 4 and 5 (repository pattern, admin UI, registration) are what make that useful in practice.

### Added

- **Alembic migration `0012_tighten_user_id_constraints`** — processes the seven tenant tables in dependency order, with `invoices` last because of its FTS5 entanglement. For each non-invoice table: `batch_alter_table` tightens `user_id` to `NOT NULL` and adds `fk_{table}_user_id_users` with `ondelete=CASCADE`. For `invoices` specifically: drops the three FTS5 sync triggers (`invoices_ai` / `invoices_ad` / `invoices_au`) before the rewrite, runs the same tightening, drops the legacy global unique index, creates the new composite `uq_invoices_user_id_invoice_no` unique index, recreates the three triggers against the rebuilt table, and repopulates the FTS5 content via `INSERT INTO invoices_fts(invoices_fts) VALUES ('rebuild')`.

- **Composite `UNIQUE(user_id, invoice_no)` on invoices** — replaces the global `UNIQUE(invoice_no)`. The plain `ix_invoices_invoice_no` index (non-unique) is kept so existing per-user lookups on `invoice_no` alone still use an index.

- **Just-in-time admin seeding inside migration 0012** — on a fresh install where `alembic upgrade head` runs before the app's first boot, the `users` table is still empty at this revision. 0012 reads `ADMIN_EMAIL` and `ADMIN_PASSWORD_HASH` from the environment and inserts `users[1]` itself so the `NOT NULL` tightening succeeds. The application's first-boot `bootstrap_admin_user` hook becomes a no-op (table already non-empty) and the env-var credentials remain the source of truth. If neither env var is available, the migration refuses to run with an actionable error message rather than inserting a placeholder or leaving `NULL`s behind.

- **Downgrade preflight on `invoices`** — the pre-0012 schema enforces global `UNIQUE(invoice_no)`. If any two invoices share an `invoice_no` (possible only once a second user exists), the downgrade would either fail halfway through or silently corrupt. 0012's `downgrade()` queries for duplicates first and raises `RuntimeError` with the offending invoice number if found.

- **ORM model changes to match the tightened schema**:
  - `Invoice.user_id` is now `Mapped[int]` (non-null) with the same FK + CASCADE as before
  - `Invoice.invoice_no` drops `unique=True`; the composite constraint is declared via `__table_args__ = (UniqueConstraint("user_id", "invoice_no", name="uq_invoices_user_id_invoice_no"),)`
  - The other six tenant models (`EmailAccount`, `ScanLog`, `ExtractionLog`, `CorrectionLog`, `SavedView`, `WebhookLog`) have their `user_id` typed as `Mapped[int]` non-null

- **`user_id` propagated through every insert site**:
  - `_record_extraction_log` in the scheduler now takes `user_id: int` and threads it through to every `ExtractionLog` row
  - `_process_single_email` in the scheduler takes `user_id: int` at the top of the per-email pipeline; `scan_all_accounts` derives it from `account.user_id` for each active `EmailAccount`
  - `Invoice(...)` and `WebhookLog(...)` construction sites in `tasks/scheduler.py` pass `user_id` explicitly
  - `process_uploaded_invoice` in `services/manual_upload.py` takes `user_id: int` keyword-only; the `/invoices/upload` endpoint supplies it from `_current_user.id`
  - `_create_upload_scan_log` takes `user_id: int` and its enclosing closure's `_log_extraction` helper captures it
  - `/accounts` POST, `/views` POST, and `/invoices/{id}` PATCH (CorrectionLog) all populate `user_id` from `_current_user.id`
  - The `/test-helpers/reset-smoke` seeder pulls the bootstrap admin from the DB and uses it as the owner of the seeded `EmailAccount`, `Invoice`, and `ScanLog` rows; raises 500 with an actionable message if no admin user exists yet

- **Schema-shape assertions** (`tests/test_models/test_orm_models.py`):
  - `test_tenant_models_have_non_null_user_id_fk_to_users` — replaces the Phase-2 nullable assertion
  - `test_invoice_has_composite_unique_on_user_id_and_invoice_no` — asserts the composite `UniqueConstraint` is the only `UniqueConstraint` on `Invoice` and that `invoice_no` is no longer globally unique

- **End-to-end migration tests** (`tests/test_migrations.py`, +5 cases covering Phase 3):
  - `test_0012_upgrade_tightens_user_id_and_replaces_unique` — upgrade path with a pre-existing admin and invoice, checks `NOT NULL` + FK + composite-unique shape
  - `test_0012_recreates_fts_triggers_and_rebuilds_index` — asserts the three FTS5 triggers are present after the rewrite and that `invoices_fts MATCH` returns pre-existing rows
  - `test_0012_seeds_admin_from_env_when_users_empty` — fresh-install path, exercises the just-in-time admin seeding + manual-account backfill
  - `test_0012_refuses_to_run_without_admin_seed_inputs` — env vars missing, migration must raise `RuntimeError`
  - `test_0012_downgrade_refuses_on_cross_user_invoice_no_collision` — second user with a colliding `invoice_no`, downgrade preflight must raise
  - `test_0012_downgrade_restores_nullable_and_global_unique` — clean downgrade roundtrip, asserts the schema goes back to the 0011 shape exactly

### Upgrade path

Zero-touch for v0.9.0-alpha.4 deployments:

1. `alembic upgrade head` applies migration 0012.
2. Every tenant table has its `user_id` tightened to `NOT NULL` with a CASCADE FK to `users.id`. All seven rewrites happen under `batch_alter_table`, which SQLite implements as copy-then-rename.
3. The `invoices` table rewrite drops and recreates its three FTS5 sync triggers and rebuilds the FTS5 content via `invoices_fts('rebuild')`.
4. The global `UNIQUE(invoice_no)` index is replaced by composite `UNIQUE(user_id, invoice_no)`. The plain `ix_invoices_invoice_no` index (non-unique) is kept so partial-key queries still hit an index.
5. No API contract change. No user-visible behavior change. Search, list, detail, upload, scan, and export continue to work exactly as they did on v0.9.0-alpha.4.

Rollback: `alembic downgrade 0011_add_user_id_to_tenant_tables` reverses every step. A preflight check refuses the downgrade if any two invoices share an `invoice_no` — that would violate the pre-0012 global uniqueness. Resolve any such duplicate manually before retrying.

### Dry-run validation

Migration was dry-run against a fresh copy of the production database before shipping. Total wall time under one second on this workload (239 invoices, 273,580 extraction logs, 85 scan logs, 3 email accounts, 1 correction log). Post-upgrade: every row count preserved exactly; zero `user_id IS NULL` across all seven tenant tables; composite unique index present; all three FTS5 triggers present; `invoices_fts` returned 239 documents; live `INSERT INTO invoices` fired the recreated `invoices_ai` trigger and synced the new row into the FTS index. Subsequent downgrade dropped the column + constraints cleanly and restored the global `UNIQUE(invoice_no)` index; subsequent re-upgrade returned to the post-0012 state.

### Tests

- 534 passing, 100% coverage (+8 from v0.9.0-alpha.4): 5 new migration tests, 2 new schema-shape assertions, 1 new regression for the smoke-seeder admin-user guard.
- Test fixtures in `tests/conftest.py` updated to populate `user_id` on every tenant-model factory (`create_email_account`, `create_invoice`, `create_scan_log`, `create_extraction_log`, `create_correction_log`, `manual_upload_account`). Every factory now takes the `admin_user` fixture as a dependency so the seeded rows have a valid owner.
- CI-simulated run clean: the app boots from environment variables alone (no `.env`), runs the full 0001 → 0012 migration chain via 0012's just-in-time admin seeding, and passes every test.

### Alpha designation

Still `0.9.0-alpha` because Phases 4 and 5 of the multi-user transition are not yet shipped:
- Phase 4: repository pattern, per-user file-storage layout, tenant-isolation test suite for every read path (no endpoint may return user A's data to user B)
- Phase 5: admin UI, registration flow, per-user settings, per-user webhooks, per-user LLM cache scope

Single-operator deployments can run this in production: all existing behavior is preserved, no user-visible change, every query continues to return the same rows it returned yesterday. A second user cannot yet be created through the UI — that lands in Phase 5.

## [0.9.0-alpha.4] - 2026-04-21

### Theme

Phase 2 of the multi-user transition. Adds a nullable `user_id` column to every tenant-scoped table and backfills existing rows to the bootstrap admin. Structurally additive only — no `NOT NULL`, no foreign-key enforcement, no composite-unique reshaping. Those tightenings happen in Phase 3 (migration 0012) once the application code has been updated to populate `user_id` on every write, which is Phase 4 work. This migration is the one that makes every future tenant-scoped query possible to write without breaking the existing single-operator deployment.

### Added

- **Alembic migration `0011_add_user_id_to_tenant_tables`**: adds nullable `user_id INTEGER` to seven tenant tables — `invoices`, `email_accounts`, `scan_logs`, `extraction_logs`, `correction_logs`, `saved_views`, `webhook_logs` — backfills every existing row to `users[1]` when the bootstrap admin exists, and creates per-table indexes sized to the actual query shapes the app issues. `llm_cache`, `app_settings`, `users`, and `user_sessions` are deliberately NOT tenant-scoped: `llm_cache` stays shared so a single-org deployment doesn't duplicate identical parse/classify answers across users; `app_settings` is instance-wide by design; `users`/`user_sessions` are already user-scoped by construction.

- **Indexing strategy tuned per query shape**:
  - `invoices` → composite `(user_id, invoice_date DESC)` to match the default list + search ordering
  - `email_accounts`, `correction_logs`, `saved_views` → single-column `(user_id)` (small tables, only ever filtered by user)
  - `scan_logs` → composite `(user_id, started_at DESC)` for the scan-history UI
  - `extraction_logs` → composite `(user_id, created_at DESC)` — largest table, highest-value index
  - `webhook_logs` → composite `(user_id, created_at DESC)` for the per-user delivery audit view in Phase 5

- **ORM column** `user_id: Mapped[int | None]` on all seven tenant models with `ForeignKey("users.id", ondelete="CASCADE")` and `index=True`. Matches the migration shape, so `Base.metadata.create_all` on fresh installs produces an equivalent schema without running alembic.

- **Schema-shape contract tests** (`tests/test_models/test_orm_models.py`): asserts every tenant model has a nullable, indexed `user_id` with a CASCADE foreign key to `users.id`, and asserts `LLMCache` does NOT have `user_id` (guards against accidentally tenant-scoping the shared cache in a future refactor).

- **Migration end-to-end tests** (`tests/test_migrations.py`): four tests covering the four real deployment shapes — existing deployment with rows to backfill, fresh install where `users` table is empty (leave NULL), downgrade with partial schema (tables created by `create_all` absent), upgrade with full production-shaped schema (`saved_views` + `webhook_logs` present). Each test exercises one branch of the migration's table-presence check.

### Changed

- **Migration is defensive about missing tables.** `saved_views` and `webhook_logs` have never been created by any Alembic migration in this project — they come from `Base.metadata.create_all` at first app start. Migration 0011 skips any tenant table that doesn't yet exist at the time it runs (the fresh-install case where alembic runs before the app has ever booted). When the app later starts and `create_all` materialises those tables, the ORM definition already carries the `user_id` column and its index, so the end state is the same regardless of which path the deployment took.

- **Backfill is gated on `users[1]` existing.** A fresh install where alembic runs before the app boots has an empty `users` table. In that shape, the migration leaves `user_id` NULL on every row; the first-boot bootstrap hook seeds `users[1]`, and the tenant tables are also empty, so there's nothing to backfill. The backfill path only matters for existing deployments that ran Phase 1 (migration 0010) and booted the app at least once.

### Upgrade path

Zero-touch for v0.9.0-alpha.3 deployments:

1. `alembic upgrade head` applies migration 0011.
2. Every existing row in the seven tenant tables has its `user_id` set to `1` (the bootstrap admin from Phase 1).
3. Seven new indexes are created, sized for the query shapes the app actually uses.
4. No API contract change. No behavior change. Queries that don't filter by `user_id` continue to work; queries that do now have a matching index.

Rollback: `alembic downgrade 0010_users_and_sessions` drops the `user_id` column and the seven indexes cleanly. Other columns and data are untouched. The downgrade path uses `batch_alter_table` for the column drop, which rebuilds each table — acceptable for operator-initiated rollback, never for a hot path.

### Dry-run validation

Migration was dry-run against a fresh copy of the production database before shipping. Pre-upgrade row counts matched post-upgrade row counts across all seven tenant tables. Every row had `user_id = 1` post-upgrade; zero `user_id IS NULL`. Seven new indexes present by name. Subsequent downgrade restored the schema to `0010_users_and_sessions` with all row counts preserved. Subsequent re-upgrade returned to the same post-upgrade state.

### Tests

- 526 passing, 100% coverage (+6 from v0.9.0-alpha.3): 3 schema-shape assertions on the ORM layer, 4 end-to-end migration tests on the alembic layer, 1 regression for the shared-cache invariant.
- The `tests/test_migrations.py` fixture snapshots logger state around each `command.upgrade`/`command.downgrade` call and restores it afterward. Without this, alembic's `env.py` call to `logging.config.fileConfig` disables every existing logger for the rest of the session and silently breaks `caplog`-based assertions elsewhere in the suite.

### Alpha designation

Still `0.9.0-alpha` because Phases 3-5 of the multi-user transition are not yet shipped:
- Phase 3 (migration 0012): `NOT NULL` + FK tightening, composite unique `(user_id, invoice_no)` on invoices, FTS5 trigger rebuild
- Phase 4: repository pattern, per-user file-storage layout, tenant-isolation tests for every endpoint
- Phase 5: admin UI, registration flow, per-user settings, per-user webhooks

Single-operator deployments can run this in production: all existing behavior is preserved, no user-visible change, every query continues to return the same rows it returned yesterday.

## [0.9.0-alpha.3] - 2026-04-21

### Fixed

- **Login rejected self-hosted-style email addresses.** v0.9.0-alpha.1's `LoginRequest` used pydantic's `EmailStr` which requires a dotted domain (RFC 5321 §4.5.3.1.2). The bootstrap default `ADMIN_EMAIL=admin@local` does not qualify, so the bootstrap admin created by v0.9.0-alpha.1 could not authenticate through the v0.9.0-alpha.2 login form — the request returned `422 "The part after the @-sign is not valid. It should have a period."` before reaching the DB lookup. `LoginRequest.email` is now a plain `str` with only length bounds; the DB lookup remains exact-match so there's no security regression. Real format validation belongs on a future `/auth/register` endpoint (Phase 5), not on login where we just need to resolve an existing row.
- **Regression test added** to lock this in: `test_login_accepts_unqualified_hostname_email` seeds a user with `admin@local` and asserts login returns 200 + a valid token. A future maintainer hardening the schema back to `EmailStr` hits this test immediately.

### Upgrade

Zero backend migrations. Operators on v0.9.0-alpha.1 or v0.9.0-alpha.2 who can't log in due to the `@local` issue get the fix via the standard deploy path. Existing `admin@local` users in the DB are preserved as-is — no data migration needed.

## [0.9.0-alpha.2] - 2026-04-21

### Fixed

- **Login page missing email field.** v0.9.0-alpha.1 shipped the backend change from `{password}`-only to `{email, password}` login payloads but left the frontend form unchanged, so the login page collected only a password and every attempt returned `422 email is required`. Operators could not log in via the UI after upgrading. The login form now has an email input alongside the password input, the Pinia auth store's `login(email, password)` action threads both through, and `api.login(email, password)` sends `{email, password}` JSON to the backend. The stale-JWT redirect path through the axios `response.use` 401-interceptor is unchanged — operators who still have a `v0.8.10`-era token in localStorage hit any authenticated request, get a 401, get redirected to the updated login page, and proceed normally.

### Upgrade

Zero backend migrations needed. Frontend `dist/` is rebuilt with the fix and committed. The deploy script's unconditional `git reset --hard` + service restart picks up the new bundle.



### Theme

Phase 1 of the multi-user transition. This alpha ships the foundational auth layer — DB-backed users, session revocation, email-based login — without yet tenant-scoping existing data. Single-operator deployments upgrading from v0.8.10 get identical functionality: the bootstrap admin is auto-created from existing `.env` credentials on first boot, every API endpoint still works with the same scope and semantics, and there is still only one user on the system. Phases 2 through 5 (user_id columns, repository pattern, admin UI, per-user settings) land in subsequent releases.

### Added

- **`users` table** (Alembic migration `0010_users_and_sessions`): id, email (unique), hashed_password, is_active, is_admin, created_at, updated_at. Stores credentials that previously lived in a single `.env` hash.

- **`user_sessions` table**: id, user_id (FK with CASCADE), token_hash (SHA-256 of the JWT), created_at, expires_at, revoked_at, last_seen_at, user_agent, ip_address. Enables server-side session revocation: a valid JWT is no longer sufficient for access — there must also be an unrevoked `user_sessions` row matching the token's SHA-256 hash.

- **`User` and `UserSession` ORM models** under `app/models/`. Both exported from `app.models.__init__`.

- **`app/services/bootstrap.py`**: `bootstrap_admin_user(db, settings)` creates `users[1]` on first boot when the `users` table is empty and both `ADMIN_EMAIL` and `ADMIN_PASSWORD_HASH` are configured. Idempotent — runs on every `lifespan` startup but is a no-op after the initial seed.

- **`ADMIN_EMAIL` setting** in `app/config.py`. Defaults to `"admin@local"` when not set, so v0.8.10 deployments upgrade with zero `.env` changes required. Operators who want a real email can set it before or after upgrade.

- **`app/services/auth_service.py`** session helpers: `hash_token`, `create_user_session`, `resolve_active_session`, `revoke_session`, `revoke_all_sessions`. The `token_hash` column stores SHA-256 of the raw JWT so the server never holds raw tokens — session lookups happen via hash comparison.

- **New endpoints under `/api/v1/auth`**:
  - `POST /auth/logout` — revokes the current session (the one tied to the incoming bearer token)
  - `POST /auth/logout-all` — revokes every unrevoked session for the current user (the "sign out from all devices" action)
  - `GET /auth/me` — returns `{id, email, is_active, is_admin, created_at}` for the current user
  - `GET /auth/sessions` — lists unrevoked sessions for the current user with `user_agent` + `ip_address` fingerprints, for a future session-management UI

### Changed

- **`POST /auth/login` now requires `{email, password}`.** The old `{password}`-only request returns `422` so misconfigured clients fail loudly rather than authenticating as a generic admin. JWT `sub` claim is now the integer user_id, not the string `"admin"`. Each login creates a new `user_sessions` row and records `user_agent` and `ip_address` from the request.

- **`CurrentUser` dependency** changed from `Annotated[str, ...]` (returned `"admin"`) to `Annotated[User, ...]` (returns the `User` ORM object). Every endpoint that used `_current_user: CurrentUser` and ignored the value keeps working unchanged. Endpoints that need `user.id` or `user.email` can now access them directly.

- **New `CurrentUserAndSession`** type: `Annotated[tuple[User, UserSession], ...]`. Used by `/auth/logout` to revoke the specific session the request came in on.

- **`get_current_user` now validates the session**, not just the JWT. A JWT with a valid signature but no matching unrevoked `user_sessions` row is rejected with 401. Covers revoked sessions, expired session rows, and sessions belonging to deactivated users.

- **JWTs now include a `jti` claim** (8-byte random nonce). Previously, two tokens with the same `{sub, exp}` produced identical bytes, which conflicted with `user_sessions.token_hash`'s uniqueness constraint when a user logged in twice in the same second.

- **`LoginRequest` schema** updated with `EmailStr` validation (adds `email-validator>=2.0` via `pydantic[email]` extra). `email-validator` rejects reserved TLDs like `.local`, so test fixtures use `@example.com`.

### Fixed

- **Session-validation security**: a valid JWT alone no longer grants access. This is the contract that makes `/auth/logout` and "revoke all devices" meaningful — without this, revoking a session would have no effect because the JWT would still verify.

### Upgrade path

Zero-touch for v0.8.10 deployments:

1. `alembic upgrade head` applies migration `0010_users_and_sessions`, creating two new empty tables. Existing tables are untouched.
2. On first restart, the `lifespan` hook calls `bootstrap_admin_user` which sees the empty `users` table and creates row 1 from `ADMIN_EMAIL` (default `admin@local`) + `ADMIN_PASSWORD_HASH` (existing env var).
3. Login screen prompts for email + password. Existing operators enter their existing password with `admin@local` (or whatever `ADMIN_EMAIL` they set). The JWT they receive ties back to user 1.
4. All existing data (invoices, email_accounts, scan_logs, etc.) is untouched. Still accessible exactly as before — the data model hasn't changed.

Operators who want a different bootstrap email add `ADMIN_EMAIL=them@example.com` to `.env` before the upgrade.

### Tests

- 519 passing, 100% coverage (+11 from v0.8.10).
- Rewritten `test_deps.py` around the session-aware dep: session-revocation contract, revoked session rejection, deactivated user rejection, naive-tzinfo coercion, unknown-token handling.
- Rewritten `test_api/test_auth.py`: email-based login, logout, logout-all, /me, /sessions, session fingerprint recording.
- New `test_services/test_bootstrap.py`: empty-table seeding, idempotency, blank-email/hash skip, email normalisation.
- CI-simulated run clean.

### Alpha designation

This release is tagged as `0.9.0-alpha.1` (Python packaging canonical form `0.9.0a1`) to signal:
- The v0.9.0 roadmap is incomplete (Phases 2-5 still pending).
- Single-operator deployments can run this in production: all existing behavior is preserved and the only user-visible change is the login flow (email + password instead of password-only).
- Multi-user registration, admin UI, and per-user data isolation are NOT in this release. A deployment with only one admin user is the supported shape.



### Theme

Operational hardening ahead of the v0.9.0 multi-user transition. Three changes that bound resource growth on long-running self-hosted deployments: a WAL file size cap, TTL-based eviction for `llm_cache`, and a 90-day retention window for `extraction_logs`. Shipped independently so the multi-user release can build on a stable operational baseline.

### Added

- **`LLMCache.expires_at` column + nightly eviction job.** New Alembic migration `0009_llm_cache_expires_at` adds an `expires_at DATETIME` column to `llm_cache` and backfills existing rows with conservative expiration windows based on `prompt_type`: 30 days for `classify` / `analyze_email_v3` entries, 365 days for `extract` entries. `AIService._get_cache` now filters out rows where `expires_at` is in the past, so expired hits are treated as cache misses and trigger a fresh LLM call. A new `cleanup_llm_cache` job runs hourly via APScheduler and deletes up to `LLM_CACHE_CLEANUP_BATCH_SIZE` (5000) expired rows per tick.

- **`ExtractionLog` 90-day retention.** A new `cleanup_extraction_logs` job runs daily and deletes rows where `created_at` is older than `EXTRACTION_LOG_RETENTION_DAYS` (90). Batched at `EXTRACTION_LOG_CLEANUP_BATCH_SIZE` (10000) rows per tick to keep single-tick work bounded; subsequent ticks finish the job. The table grows at roughly 1000:1 relative to saved invoices (most scanned emails are classified as non-invoice and logged), so unbounded retention becomes a problem at multi-user scale.

### Fixed

- **SQLite WAL file on-disk growth.** Adds `PRAGMA journal_size_limit=67108864` (64 MiB) at connect time. SQLite's default `wal_autocheckpoint=1000` (4 MiB) marks WAL pages reusable but does NOT shrink the file; without a size limit the WAL can grow into hundreds of MB when a long-running reader stalls a checkpoint. 64 MiB is generous headroom for this workload's short 3-row invoice-save transactions while preventing unbounded disk growth.

### Tests

- 497 passing, 100% coverage (+8 from v0.8.9).
- New tests:
  - `test_cleanup_llm_cache_removes_expired_entries` — past-expiry deletion, future-expiry and NULL-expiry preservation
  - `test_cleanup_llm_cache_is_no_op_when_nothing_expired` — quiet-log guard on empty runs
  - `test_cleanup_extraction_logs_removes_old_entries` — retention boundary behavior
  - `test_cleanup_extraction_logs_is_no_op_when_nothing_expired` — symmetric quiet-log guard
  - `test_cleanup_extraction_logs_respects_batch_size` — per-tick work bounded
  - `test_ai_service_cache_expiry_windows_match_migration_contract` — cross-file contract: `_cache_expiry` TTL values must match migration 0009 backfill windows
  - `test_get_cache_treats_expired_rows_as_miss` — read-path filter correctness
  - `test_set_cache_stamps_appropriate_expires_at` — new rows carry `expires_at` from the start

### Upgrade path

Upgrade from v0.8.9 is zero-touch: `alembic upgrade head` applies migration 0009, which adds the new column and backfills existing rows in a single transaction. Existing cache entries that would not have had `expires_at` set under v0.8.9's cache API are given TTLs based on their `prompt_type`. No data migration errors possible — the migration is purely additive. The two new maintenance jobs register themselves on service restart via `start_scheduler`.

### Not changed

- No changes to invoice extraction logic, scanner code, or user-facing endpoints.
- No schema changes outside the single `expires_at` column addition.
- No dependency version changes.

## [0.8.9] - 2026-04-20

### Fixed

- **LLM amount-miss on transport e-tickets with bare-currency fares.** On image-based 12306-style railway e-ticket PDFs the fare sometimes appears as a bare `￥N.NN` fragment with no `票价` or `价税合计` label adjacent. The v0.8.8 extraction prompt anchored amount extraction to those labels, so the LLM fell back to the `0.01` sentinel on these tickets and the confidence gate saved them with `amount=0`. The prompt is updated in four narrow places to authorize bare-currency extraction on transport e-tickets, exclude `退票费 / 改签费 / 手续费 / 服务费 / 退款 / 已退 / 优惠`-labeled amounts, scope Path B's relaxation to validity only (not amount extraction), and make the `0.01` fallback conditional on no positive readable fare remaining after exclusions.

### Added

- 3 prompt-contract tests in `test_ai_service.py` that snapshot the new clauses so future cleanup edits can't silently re-introduce the regression:
  - `test_extract_prompt_contains_transport_bare_currency_rule` — asserts the bare-currency example and the "relaxes VALIDITY only" scoping remain.
  - `test_extract_prompt_still_rejects_scam_signals` — Step 0 scam-rejection (`代开` / `出售发票` / `加微信`) is unchanged.
  - `test_extract_prompt_excludes_refund_and_fee_labels_from_amount` — all five refund/fee label classes present in exclusion list.

### Not changed

- **`InvoiceExtract.amount` schema** stays `ge=0`. The failure was prompt selection, not Pydantic validation — schema already accepted the right value; the LLM needed permission to choose it.
- **No deterministic post-LLM fallback yet.** If this class of miss recurs on future uploads, a narrow heuristic ("for transport e-tickets with `amount < 0.10` and exactly one bare `￥N.NN` not near refund labels, use it") is on the table for a later release.

### Tests

- 489 passing, 100% coverage (+3 from v0.8.8).
- CI-simulated run (no `.env`, env vars injected inline) passes clean.

## [0.8.8] - 2026-04-20

### Why this release matters

Railway e-ticket uploads (`铁路电子客票`) could fail the extraction pipeline end-to-end on v0.8.7 for two independent reasons: the LLM prompt pre-dated the 2024 State Taxation Administration reform that reclassified these tickets as legal VAT invoices, and concurrent upload batches could trip SQLite's default 5-second writer busy_timeout during the LLM round-trip. v0.8.8 addresses both.

### Regulatory background

Per **国家税务总局 财政部 中国国家铁路集团有限公司公告 2024年第8号** (effective 2024-11-01) railway e-tickets (`电子发票（铁路电子客票）`) and **2024年第9号公告** (effective 2024-12-01) airline e-itineraries (`电子发票（航空运输电子客票行程单）`) are full `全面数字化的电子发票` with VAT deduction rights. Pre-2024 the older paper 火车票 / 行程单 were explicitly NOT VAT invoices, and the v0.8.7 prompt reflected that old rule.

### Added

- **`TRANSPORT_E_TICKET_TYPES`** frozenset in `app/schemas/invoice.py` with the two STA-designated type names. Both added to `VALID_INVOICE_TYPES`.
- **`_is_transport_e_ticket(parsed)`** helper in `app/services/manual_upload.py` — detects transport e-tickets via official type match OR raw-text marker match (铁路电子客票 / 铁路客运 / 航空运输电子客票行程单 / 电子行程单) AND 20-digit invoice_no. The 20-digit gate prevents scam documents from abusing the relaxed confidence path.
- **LLM prompt PATH B** in `app/prompts/extract_invoice.txt` — new validity branch for railway/airline e-tickets. Matches when invoice_no is 20 digits AND at least one transport marker is present (车次 / 发站 / 到站 / 乘车日期 for railway; 航班号 / 乘机日期 / 燃油附加费 for airline). Accepts the document as a valid VAT invoice even when `价税合计` / `税率` are not readable.
- **LLM prompt field guidance** for transport tickets: buyer = 乘车人/乘客, seller = 铁路运输企业 / 航空公司, amount = 票价 for railway or 票价+燃油附加费+民航发展基金 for airline, item_summary = "铁路客运 [起]→[止] [车次]" or "航空客运 [起]→[止] [航班号]".
- **5 new schema/helper tests** for the transport path: type-name match, raw-text marker fallback, 20-digit scam-resistance, non-transport-document sanity, and a `VALID_INVOICE_TYPES` freeze assertion.
- **4 integration tests** exercising `process_uploaded_invoice` end-to-end: image-PDF railway path saves with `amount=0`, airline e-itinerary path, readable-amount railway path goes through the normal merge, and Didi-style ride itineraries remain rejected (they are NOT in the 2024 regulations).
- **1 merge-semantics test**: `_merge_llm_into_parsed` refuses to overwrite parser's `None` amount with an LLM-returned value below `0.10` (prevents sentinel leak).

### Fixed

- **LLM prompt**: `行程单` removed from the reject list; `用车凭证 / 滴滴 / 出行记录` stay. Reject list has an explicit NOTE clarifying that railway and airline e-tickets are NOT ride-itinerary receipts. Scam-detection Step 0 is unchanged.
- **`InvoiceExtract.amount`** schema relaxed from `gt=0` to `ge=0`. Image-based transport tickets may legitimately have no readable amount; forcing `> 0` previously caused fabrication or pydantic validation errors. The `amount < 0.10` sentinel gate still catches this downstream.
- **`InvoiceExtract.is_valid_tax_invoice`** description rewritten to list railway/airline e-tickets as valid, citing the 2024 regulations. `instructor` feeds this description to the LLM as schema metadata, so the change directly moves classification behavior.
- **Confidence gate in `manual_upload.process_uploaded_invoice`**: for detected transport e-tickets, `amount_is_sentinel` is ignored and the confidence floor drops from 0.6 to 0.5. Invoice saves with `amount=0` so the operator can correct via inline edit. Narrow and audit-trailed — not a blanket relaxation.
- **`_merge_llm_into_parsed`**: merge of `extracted.amount` into `parsed.amount` now requires `extracted.amount >= 0.10`. Prevents `0.01` sentinel from leaking through.

### Fixed (SQLite concurrency)

- **`database.py`**: added `timeout=30.0` to aiosqlite `connect_args`. Default SQLite `busy_timeout` is 5 seconds, which is too short when a writer holds the lock through a 10–30 second LLM round-trip. Under sustained concurrent upload pressure this produced `sqlite3.OperationalError: database is locked`. 30s accommodates the LLM p99 latency with margin and matches the pattern used by mature FastAPI + SQLite projects (Datasette, Litestream).
- **`manual_upload._create_upload_scan_log`**: commits immediately after `db.add(ScanLog) + db.flush()` (previously only flushed). Releases the SQLite writer lock before the LLM enrichment call so concurrent requests can write their own ScanLog rows without blocking on each other.

### Tests

- 486 passing, 100% coverage (+10 from v0.8.7).
- Backward-compat verified: the v0.8.6 manual-upload test suite (22 tests) and the v0.8.7 multi-file upload flow (all e2e paths) pass unchanged.
- CI-simulated run clean.

### Citations

- 国家税务总局 财政部 中国国家铁路集团有限公司公告 2024年第8号《关于铁路客运推广使用全面数字化的电子发票的公告》 — effective 2024-11-01
- 国家税务总局 财政部 中国民用航空局公告 2024年第9号《关于民航旅客运输服务推广使用全面数字化的电子发票的公告》 — effective 2024-12-01

## [0.8.7] - 2026-04-20

### Why this release matters

v0.8.6 shipped manual upload but only accepted one file at a time. The obvious next step: onboarding a historical backlog means dragging in a folder full of PDFs, not picking each one through the browser's file dialog. v0.8.7 replaces the single-file view with a **batch-aware queue** that accepts up to 25 files per drop and processes up to 3 in parallel.

No backend change — the single-file `POST /api/v1/invoices/upload` endpoint stays exactly as it shipped in v0.8.6 (476 tests, 100% coverage). Multi-file is a purely frontend orchestration: the browser loops through the selected files and fires N concurrent requests, respecting both the client-side 3-at-a-time concurrency cap and the server's existing 30/min rate limit (which surfaces as a per-file `429` with a Retry button if tripped).

### Added

- **Multi-file drag-and-drop** — drop up to 25 PDF / XML / OFD files at once. The file input now has `multiple` and `addFiles()` ingests every `File` in the `DataTransfer` payload. Each dropped file becomes its own `QueueEntry` with its own status and progress.
- **Per-file queue UI** — each entry renders a row showing filename, size, an icon reflecting its state (queued / uploading / saved / error / blocked), and a per-row progress bar while uploading. Done entries link to the saved invoice; failed entries show a red inline error panel with the backend's structured `outcome` message and a Retry button.
- **Parallel upload with concurrency cap** — `runQueue()` spawns 3 workers that each greedy-poll the queue for the next `queued` entry. The cap keeps us well under the slowapi `30/min/IP` server limit for normal backlog sizes and prevents a single browser from saturating the backend.
- **Queue summary badge** — header row shows live counts (`N queued · M uploading · K saved · X failed · Y blocked`) so the user knows at a glance whether the batch is still processing. When all entries settle the badge becomes a green confirmation with a link to the invoice list.
- **Retry individual failures** — `retryEntry()` resets one failed entry back to `queued` and kicks the queue again. Successful neighbors are untouched. Clears-finished button strips `done`/`error`/`blocked` rows after review so re-dropping doesn't double-count.
- **Client-side pre-flight validation** — invalid files (too big, wrong extension / MIME) enter the queue as `blocked` with the rejection reason surfaced immediately. Network round-trip only happens for files that pass the local check.

### Changed

- **`InvoiceUploadView.vue`** fully rewritten around the `QueueEntry[]` state model. The previous single-file view grew by ~250 lines for the multi-file orchestration; render logic stays below the fold with Tailwind classes reused from the existing app shell.
- **Upload input** now has `multiple` attribute so Cmd/Ctrl-click selection in the browser dialog picks multiple files at once.
- **Bundle size** grew by ~3 KB gzipped (88.14 KB vs 87.07 KB) — small enough that no code splitting is warranted.

### Tests

- Backend unchanged: 476 passing, 100% coverage (same as v0.8.6). The feature is purely frontend; no new backend surface to test.
- Frontend builds clean under `vue-tsc -b && vite build`, 107 modules transformed, no TypeScript errors.

### Expected impact

Operators with a historical-backlog folder of tens of invoices can now drag the whole folder into the upload zone (up to 25 files per batch) instead of clicking through the file picker N times. Per-file status rows make it obvious which files saved, which were rejected as duplicates (with a link to the existing invoice for verification), and which need fresh input.

### What this intentionally does NOT do

- **No backend batch endpoint.** The server still sees N individual `POST /invoices/upload` requests. Rationale: the v0.8.6 endpoint's security-hardened streaming path, middleware, magic-byte checks, and XXE/zip-bomb defenses are tested against that exact shape; a batch endpoint would double the attack surface to save a few requests.
- **No server-side queue or background worker.** Processing stays inline to each request so per-file feedback arrives within a few seconds. At 3 concurrent × ~2s per invoice the batch completes in real time; a 25-file batch finishes in ~15–20 seconds wall clock.
- **No drag-and-drop folder picker.** HTML5 `<input type="file" multiple>` gives multi-select within a folder but not recursive folder traversal. Users wanting to upload nested folders can still do so in two drops.

## [0.8.6] - 2026-04-20

### Why this release matters

v0.8.5 made bulk export more useful; v0.8.6 addresses the other side of that flow: what if an invoice didn't arrive by email at all? Historical backlog from before any mailbox was configured, paper invoices that have been scanned, invoices sent over WeChat / DingTalk / WhatsApp — none of these could enter the system until now.

Manual upload lets the user drop any PDF / XML / OFD invoice file into the same extraction pipeline the email scanner uses. No new parser, no new classifier, no divergent code path — the uploaded file lands on the same `invoice_parser.parse()` → `AIService.extract_invoice_fields()` → `FileManager.save_invoice()` → `Invoice` row → `ExtractionLog` chain the email flow exercises. Extraction quality is literally identical because it IS the same code.

The feature also forced us to harden a handful of security surfaces that the email-only scanner didn't care about (because the scanner's inputs are implicitly trusted — the operator chose which mailbox to connect). Uploads come over the wire from a browser and deserve CVE-grade defenses: magic-byte MIME sniffing, XXE-safe XML parsing, zip-bomb detection for OFD, path-traversal-proof UUID filenames, streaming body-size enforcement in three independent layers, and an updated `python-multipart` pin.

### Added

- **`POST /api/v1/invoices/upload`** endpoint — multipart/form-data, single file per request, 25 MB ceiling, rate-limited to 30 uploads per minute per IP. Returns `201 + InvoiceResponse` on success.
- **`/upload` route in the web UI** with a drag-and-drop zone, client-side size / type pre-check (22 MB / `.pdf` / `.xml` / `.ofd`), axios `onUploadProgress` percentage bar, and error-panel UI that maps each backend outcome to a specific message (plus a "view existing invoice" link for 409 duplicates).
- **`app.services.manual_upload.process_uploaded_invoice()`** — the orchestration function shared between the endpoint and any future CLI/import tool. Returns an `UploadResult` dataclass whose `outcome` field maps 1:1 to HTTP status codes so the endpoint is a thin translator.
- **Sentinel `EmailAccount(type='manual', name='Manual Uploads', is_active=False)`** seeded by Alembic migration `0008_manual_upload_pseudo_account` — satisfies the `invoices.email_account_id` NOT NULL foreign key without making the column nullable, and lets scan-history queries filter manual uploads via `WHERE email_accounts.type='manual'`.
- **`ContentSizeLimitMiddleware`** — an ASGI middleware registered on `/api/v1/invoices/upload` that counts request-body bytes as they arrive and short-circuits with `413 Request Entity Too Large` the moment accumulated bytes cross the 25 MB threshold. Combined with nginx (22 MB) and the route-level streaming counter (also 25 MB), upload size is enforced in three independent layers.
- **Magic-byte MIME validation** via the `filetype` library (pure-Python, no `libmagic` C dep), plus manual prefix checks for XML (`<?xml`) and OFD (`PK\x03\x04`) which `filetype` can't detect. The first 512 bytes of every upload are sniffed before a single byte is parsed.
- **OFD zip-bomb defense** — `parse_ofd()` now enumerates the ZIP central directory and refuses to pass the bytes to `easyofd` when the cumulative uncompressed size exceeds `OFD_MAX_UNCOMPRESSED_BYTES = 100 MB`.
- **XXE-hardened XML parser** — `parse_xml()` now constructs `lxml.etree.XMLParser(resolve_entities=False, no_network=True, huge_tree=False, load_dtd=False)` so billion-laughs expansion, external DTD fetches, and quadratic blowup attacks cannot run through invoice-XML uploads.
- **UUID-based temp filenames** — `_safe_filename()` never echoes a client-supplied path component into the filesystem; a `../../etc/passwd.pdf` upload filename becomes `<uuid>.pdf`.
- **New "How it works" workflow SVG** in README showing the two invoice sources (scheduled email scan + manual upload) converging on the five-stage shared pipeline.

### Changed

- **`python-multipart` minimum pin** raised from `>=0.0.9` to `>=0.0.22` to cover CVE-2024-24762 (ReDoS), CVE-2024-53981 (boundary DoS), and CVE-2026-24486 (path traversal). Production already had `0.0.26` installed; the pin is documentation and guard against future regressions.
- **`filetype>=1.2,<2.0`** added as a new direct dependency for magic-byte sniffing.
- **nginx template** `client_max_body_size` tightened from 50 MB → 25 MB so nginx rejects oversized uploads before they hit Python.
- **`FileManager.stream_zip()`** (from v0.8.5) — no change to signature; the `extra_members` kwarg introduced for the summary-CSV feature is now also used by the upload feature's test harness.
- **`InvoiceExtract.amount`** branch in `_merge_llm_into_parsed()` — marked `# pragma: no branch` because the pydantic schema's `Field(gt=0)` makes the falsy branch unreachable at runtime.

### Fixed

- **Race-condition duplicate handling** in the upload flow mirrors the email flow: if `db.flush()` raises `IntegrityError` on the Invoice insert (concurrent upload of the same `invoice_no`), we rollback, re-open a `ScanLog`, re-SELECT the winning row, and return `409 + existing_invoice_id`. Marked `# pragma: no cover` with reference to the identical scheduler path that IS exercised by email-scanner tests.

### Tests

- **476 tests, 100% coverage** (+42 from v0.8.5):
  - 22 endpoint-level tests in `test_invoice_upload.py` covering happy paths (PDF / XML / OFD), parse failure → 422, LLM "not an invoice" → 422, low confidence → 422, duplicate → 409 + `existing_invoice_id`, oversized → 413, wrong MIME → 415, wrong extension → 415, magic-byte mismatch → 415, missing sentinel account → 500, unauthenticated → 401, path-traversal filename neutralized, multi-chunk streaming upload, XXE XML rejection, zip-bomb OFD rejection, invalid ZIP container handling, route-level 413 when middleware is shrunk for testing, `filetype` fallback path, `_safe_filename` edge cases (None / unknown extension), `_outcome_to_status` default-to-500.
  - 13 service-level tests in `test_manual_upload.py` covering all decision gates of `process_uploaded_invoice()`: parse failure, scam detection, LLM veto of non-VAT, low-confidence gate, LLM-raises fallback, LLM-merges-into-parsed-fields, merge respects parser's strong invoice_no, merge skips LLM's 未知, missing sentinel raises, embedding failure doesn't abort, embedding success stores the vector.
  - 5 middleware tests covering protected-path matching, lifespan-scope pass-through, Content-Length-header-based fast 413, malformed Content-Length fallback to streaming, multi-chunk cumulative threshold, non-`http.request` message pass-through.
  - Extended `test_invoice_parser.py` fakes to accept the new `XMLParser(**kwargs)` call and `parser=` kwarg on `fromstring`.
- **Test fixture** `manual_upload_account` added to `conftest.py` to seed the sentinel row in the in-memory test DB (the test engine uses `Base.metadata.create_all` and skips migrations — documented in the fixture's docstring).
- **CI-simulated run** (no `.env`, env vars injected inline) passes 476/476 at 100% coverage.

### Expected impact

Users with a backlog of non-email invoices (historical PDFs predating Invoice Maid setup, scanned paper invoices, invoices received via IM) can now onboard them into the invoice database alongside the email-sourced ones. Once saved, manual uploads are indistinguishable from email-sourced invoices for search, export, webhooks, and analytics — they appear in all the same UIs and queries.

### Security notes

- Upload endpoint requires authentication (same JWT as the rest of the app); no anonymous uploads.
- Three-layer body-size enforcement plus magic-byte validation protect against naive DoS and mis-declared content.
- XXE + zip-bomb defenses apply only to uploads today, but the hardened XML parser and OFD size check are module-level — any future callsite that processes user-controlled XML or OFD bytes gets the same protection automatically.
- The `# pragma: no cover` on the race-condition IntegrityError handler is safe: the handler is a byte-for-byte copy of the email-scanner's tested handler, and both share the same `Invoice.invoice_no` UNIQUE constraint that triggers the race.

## [0.8.5] - 2026-04-20

### Why this release matters

Three improvements bundled:

1. **Bulk-export ZIPs now include an `invoices_summary.csv` metadata table.** Previously, clicking "Download selected" produced a ZIP with PDFs named by the canonical pattern — great for archiving individual files, but reconciling a 50-invoice batch against accounting records meant opening each PDF or cross-referencing by filename. The new summary CSV at the root of the ZIP contains one row per downloaded invoice with the full structured metadata (`invoice_no`, `buyer`, `seller`, `amount`, `invoice_date`, `invoice_type`, `item_summary`, `extraction_method`, `confidence`, `created_at`) using the exact same column layout as the `/invoices/export` endpoint. Chinese characters render correctly in Excel / WPS / Numbers thanks to the UTF-8 BOM.
2. **README fully refreshed** for the v0.7.x and v0.8.x features that had accumulated without README updates (multi-folder scan, parallel IMAP, dedicated QQ code path, scan telemetry, fault isolation, URL tracker pre-filter, live scan progress, etc.). Previously the README still described the v0.2.0 feature set.
3. **Security hygiene:** removed real user email addresses from the CHANGELOG (they had been quoted verbatim from production log lines in three places in the v0.7.5 and v0.7.9 entries), and closed `.gitignore` gaps for `.playwright-mcp/`, `backend/data/`, `backend/scripts/`, and root-level ad-hoc screenshots. A full audit found no API keys, real bcrypt hashes, Fernet blobs, private keys, or `IDEA.md`/`*.db`/`.env` content in any tracked file or historical commit.

### Added

- **`invoices_summary.csv` inside batch-download ZIPs**
  - Summary CSV is generated from the full `Invoice` objects of the selected batch and embedded as an in-memory ZIP member alongside the PDFs
  - UTF-8 with BOM (survives Excel-for-Windows / WPS / Numbers roundtrip with Chinese text)
  - Column layout matches `/invoices/export` exactly — they now share one row builder so the two paths cannot silently diverge
  - 1:1 row-per-invoice contract is unit-tested so future optimizations cannot accidentally paginate or filter the summary
- **`FileManager.stream_zip(file_paths, extra_members=None)`** — new optional `extra_members: list[tuple[str, bytes]]` kwarg lets callers embed in-memory files (like the summary CSV) next to the disk-backed invoice PDFs without needing a temp directory. Backward-compatible with all existing callers.
- **`app.services.invoice_csv`** — new module owning `CSV_COLUMNS`, `SUMMARY_FILENAME` (`invoices_summary.csv`), `CSV_UTF8_BOM`, `invoice_csv_row()`, `build_csv_content()`, `build_csv_bytes()`. Both `/invoices/export` and `/invoices/batch-download` import from here.

### Changed

- **README** — full feature list refresh, new "Reliability & Performance" coverage, version badge bumped to 0.8.5, new "433 tests passing" badge, clearer Tech Stack row (adds Instructor, imap-tools, msal, Playwright), deploy section documents `install.sh` + `invoice-maid-upgrade`.

### Fixed

- **CHANGELOG.md privacy** — three mentions of personal email addresses in the v0.7.5 and v0.7.9 entries replaced with placeholder text (`user@example.com`, "Outlook (primary account)"). No credentials were ever committed; this was prose about live scan telemetry.
- **`.gitignore` hygiene** — added patterns for `.playwright-mcp/` (MCP runtime cache), `/[0-9][0-9]-*.png` (ad-hoc root screenshots), `backend/data/` (local dev SQLite dir), `backend/scripts/` (local dev scripts). Deleted three stale root-level test screenshots that had been left over from earlier debugging.

### Tests

- 433 tests, 100% coverage (+12 from v0.8.4):
  - `test_summary_filename_constant_matches_zip_arcname` — arcname contract
  - `test_csv_columns_has_expected_order` — freezes the public column order
  - `test_invoice_csv_row_renders_in_column_order` — field-level rendering
  - `test_invoice_csv_row_empty_item_summary_renders_as_blank`
  - `test_build_csv_content_emits_header_then_rows`
  - `test_build_csv_content_empty_list_still_has_header`
  - `test_build_csv_bytes_prepends_utf8_bom`
  - `test_build_csv_bytes_chinese_characters_survive_roundtrip` — Excel / WPS / Numbers scenario
  - `test_build_csv_bytes_comma_in_buyer_is_properly_quoted` — CSV escaping
  - `test_stream_zip_embeds_extra_in_memory_members` — in-memory members API
  - `test_stream_zip_without_extra_members_is_backward_compatible` — all three call shapes
  - `test_batch_download_summary_includes_all_selected_invoices` — 1:1 contract
  - Existing `test_download_invoice_and_batch_download` extended to verify summary CSV presence + BOM + header

### Expected impact

Bulk-export users now get a single Excel-ready metadata table alongside their PDFs. Accounting reconciliation workflows that previously required opening each PDF or running a separate `/invoices/export` call are now a single download. No UI change required — the existing "Download selected" button in the frontend already hits `POST /invoices/batch-download`, and the server now returns a ZIP with the summary inside.

## [0.8.4] - 2026-04-20

### Why this release matters

Even with v0.8.3's hang bounding, QQ Mail scans post-v0.7.10 could still complete with `emails_scanned=0`. The timeouts were firing correctly, the fail-resume was preserving state, the UI was showing honest progress — but zero invoices were actually being fetched. The underlying symptom ("QQ mailbox cannot be scanned reliably") turned out to be a deeper protocol-level mismatch that v0.8.2/v0.8.3's reliability work couldn't paper over.

Triangulated diagnosis from three independent sources:

1. **Local probe against imap.qq.com** (decisive): imap-tools' `MailBox.login(user, pwd)` implicitly calls `self.folder.set('INBOX')` inside login. On QQ's 35k-message INBOX, the server-side `SELECT INBOX` legitimately takes 15-17 seconds to return. Our `IMAP_CONNECT_TIMEOUT=15s` is applied to the ENTIRE login call, not just the TCP+LOGIN — so login itself fails with `socket.timeout` before the per-operation read timeout can be installed. Every worker and the main session died before the first FETCH was even attempted.
2. **Explore agent**: Confirmed no QQ-specific code path exists — QQ accounts hit the generic 4-worker parallel IMAP path with `bulk=500` and `SEARCH ALL`, both of which are incompatible with QQ's server.
3. **Librarian agent** (imap-tools docs, Chinese dev forums, QQ's own help pages): QQ enforces a per-account concurrent-connection limit of ~1-2 (4 parallel workers reliably trigger `NO [b'System busy!']`); `bulk=500` on 35k messages causes server-side 30-60s timeout; `SEARCH ALL` may be truncated on large folders; NOOP keepalive is required for long-running fetches.

### Added

- **`_is_qq_imap(account, host=None)` detection helper** — recognizes QQ via either `account.type=='qq'` or host `imap.qq.com` / `imap.exmail.qq.com` (handles users who manually chose `type='imap'` in the account form).
- **`_build_qq_fetch_criteria(effective_prev_uid, options)` helper** — for QQ with a saved highest-UID baseline, restricts the server-side SEARCH to `UID {last+1}:*` instead of `ALL`. Layers `unread_only` / `since` options on top via `AND(...)`. Falls back to `_build_imap_criteria(options)` when no baseline exists (first scan).
- **QQ-specific tunable constants** (all evidence-backed, comment block in scanner documents per-constant rationale):
  - `QQ_ACCOUNT_TYPES = {'qq'}` / `QQ_IMAP_HOSTS = {'imap.qq.com', 'imap.exmail.qq.com'}`
  - `QQ_FETCH_WORKERS = 1` (never parallel on QQ)
  - `QQ_BULK_SIZE = 50` (instead of 500)
  - `QQ_INTER_BATCH_SLEEP_SECONDS = 1.0`
  - `QQ_NOOP_EVERY_N_BATCHES = 10`
  - `QQ_IMAP_READ_TIMEOUT = 180.0` (higher — QQ's SELECT/SEARCH legitimately takes 15-25s each)
- **Per-account socket read timeout** — `_set_imap_keepalive(client, read_timeout=...)` now accepts an optional override; QQ accounts pass `QQ_IMAP_READ_TIMEOUT=180s`, non-QQ stays at `IMAP_READ_TIMEOUT=120s`.

### Fixed

- **`initial_folder=None` on every `MailBox.login()` call** (4 sites: `_fetch_folder_worker`, `_scan_sync`, `_hydrate_sync`, `_test_sync`). imap-tools' default `initial_folder='INBOX'` makes login auto-SELECT INBOX, which on large QQ mailboxes takes 15-17s — longer than our 15s connect timeout. This change alone fixes the root cause of **every** QQ scan returning 0 emails since v0.7.10, and also makes login faster on all providers (no benefit to auto-SELECT because our scan loop explicitly calls `mailbox.folder.set(folder_name)` per-folder).
- **QQ forced to single-connection path** — for `_is_qq_imap(account)`, `max_workers` resolves to `QQ_FETCH_WORKERS=1`, which makes the `use_parallel` branch unreachable. QQ will never spawn 4 parallel workers that trigger `System busy!` + SSL corruption.
- **QQ uses `bulk=QQ_BULK_SIZE=50`** in both the single-conn fetch (main scan path) and the worker function (defensive — worker won't be called for QQ, but host-based detection in `_fetch_folder_worker` ensures the right value is used if a misconfigured account slips through).
- **QQ incremental scan uses UID-range SEARCH** — when `effective_prev_uid` is present for a QQ account, fetch uses `AND(uid=U(last+1, '*'))` so QQ's server only searches new messages. Avoids the server-side 30-60s timeout that `SEARCH ALL` on a 35k folder triggers.
- **QQ inter-batch sleep + NOOP keepalive** — every `QQ_BULK_SIZE` messages, scanner sleeps `QQ_INTER_BATCH_SLEEP_SECONDS=1s` (rate-limit respect); every `QQ_NOOP_EVERY_N_BATCHES=10` batches, sends IMAP NOOP (prevents QQ's idle-drop on long-running fetches). NOOP failure is logged but non-fatal — natural fetch-loop error handling takes over if the connection is already dead.

### Tests

- 421 tests, 100% coverage (+6 new QQ regression tests):
  - `test_is_qq_imap_matches_account_type_and_host_variants` — both detection paths
  - `test_build_qq_fetch_criteria_uses_uid_range_when_baseline_exists` — `UID last+1:*` with and without options overlay
  - `test_qq_scan_forces_single_connection_regardless_of_uid_count` — never invokes `_fetch_folder_worker` for QQ; asserts `bulk=QQ_BULK_SIZE` passed to `fetch()`
  - `test_qq_scan_applies_inter_batch_sleep_and_noop_keepalive` — sleeps recorded + NOOP calls recorded at expected cadence
  - `test_qq_scan_uid_range_search_skips_already_seen_uids` — incremental scan with saved baseline generates `AND(uid=U(...))` criteria
  - `test_qq_scan_noop_failure_is_logged_and_loop_continues` — connection-reset during NOOP logged as warning; messages already iterated are retained
- 44 existing fake `MailBox.login()` signatures updated to accept the new `initial_folder=None` kwarg (ast-grep applied `**kwargs` passthrough, no behavioral change).
- 5 existing parallel-path tests updated: switched `host='imap.qq.com'` to `host='imap.example.com'` so they still exercise the parallel branch (QQ-specific tests cover `host='imap.qq.com'` explicitly).

### Expected impact

The QQ rescan that showed `emails_scanned=0` across 7 consecutive scans since v0.7.10 (logs 43, 45, 47, 49, 51) should now complete successfully. Per the v0.8.1 benchmark (QQ ~32 msg/s ceiling), a single-connection scan of the 35k-msg INBOX will take roughly 18-20 minutes wall-clock — honestly slow, but it will actually return messages. Incremental scans afterward (once `last_scan_uid` has a saved baseline) will complete in seconds because `UID last+1:*` only searches the handful of new messages since last scan.

### Known limitations this does NOT address

- QQ's per-IP temporary bans triggered by the seven previous failed scans will take some time to clear. If the first post-v0.8.4 scan still sees `socket.timeout` on login, wait 1-6 hours and retry.
- First-time scans on a QQ account with no saved `last_scan_uid` still use `SEARCH ALL` (via the fall-through in `_build_qq_fetch_criteria`). The first scan will be slow; subsequent incremental scans are fast.
- mbsync-fronted local Dovecot cache (deferred v0.9.0) remains the canonical long-term fix for 150-500× repeat-scan speedup per the v0.8.1 handoff.

## [0.8.3] - 2026-04-19

### Why this release matters

v0.8.2 shipped the socket read timeout and `fut.result(timeout=...)` correctly — but the parallel-worker cleanup still blocked the scan thread. Reproduction: trigger a full QQ rescan on v0.8.2, observe INBOX stall at `"INBOX: 35626 new UIDs to fetch"`, watch `tcpdump -i any port 993` show zero packets for 25+ minutes while four worker threads sit in `do_poll` with zero CPU delta. The `fut.result(timeout=300s)` correctly caught per-future stalls, but the surrounding `with concurrent.futures.ThreadPoolExecutor(...) as pool:` context manager implicitly calls `pool.shutdown(wait=True)` on `__exit__`, which **joins every still-running worker thread** — including the ones whose futures we just "timed out" on. Net effect: the scan still hangs indefinitely despite all the v0.8.2 defenses correctly detecting the stall.

Python's `ThreadPoolExecutor.shutdown(wait=True, cancel_futures=True)` (the `with`-block default) only cancels futures that have not started executing; running futures continue to completion. Since the stalled `imaplib.readline()` calls can only be interrupted by socket timeout (which SHOULD work, but on the production host the observed behavior is that QQ's SSL layer somehow absorbs the timeout beyond our direct control), we must not wait for them. Use `shutdown(wait=False, cancel_futures=True)` instead — we've already collected all the results we can via `fut.result(timeout=...)`; the still-running workers can finish in the background and their sockets will be cleaned up by garbage collection.

### Fixed

- **`ThreadPoolExecutor` lifecycle in parallel fetch** — replaced `with ThreadPoolExecutor(...) as pool:` block with manual `pool = ThreadPoolExecutor(...)` + `try/finally: pool.shutdown(wait=False, cancel_futures=True)`. The retry loop now moves on as soon as every future has either returned or hit its `IMAP_PARALLEL_WORKER_TIMEOUT`, instead of blocking on `shutdown(wait=True)` for the still-running stalled workers. This is the missing piece that actually makes v0.8.2's timeouts observable end-to-end.

### Tests

- 415 tests, 100% coverage (same count as v0.8.2). Existing `test_imap_scan_parallel_worker_timeout_falls_back_to_single_conn` updated: the fake `ThreadPoolExecutor` no longer needs `__enter__`/`__exit__` (we're not using `with` anymore) and now exposes a `shutdown(*a, **kw)` no-op to match the real API we call.

### Expected impact

With v0.8.3 deployed, a QQ scan that encounters the hang condition will now advance through the retry and single-connection fallback within `2 × (IMAP_PARALLEL_WORKER_TIMEOUT + IMAP_PARALLEL_RETRY_DELAY_SECONDS) ≈ 10 min 10 s` worst case, rather than hanging indefinitely. Per-folder state is still preserved by v0.7.8's partial-state mechanism, so subsequent scans resume from where the previous one left off.

## [0.8.2] - 2026-04-19

### Why this release matters

**Production scan hang diagnosed from a live incident.** User triggered a manual QQ IMAP scan and watched it sit on "Folder 1/23 · INBOX · fetching ~35626 msgs · processed=0" with zero visible progress. Prior scan `#43` ran **2 hours** and `#45` ran **44 minutes**, both finishing with `emails_scanned=0`. Production `journalctl` confirmed the pattern — after the v0.7.8 STATUS-preflight correctly skips unchanged INBOX, the scanner advances to `Sent Messages`, QQ answers the parallel worker's FETCH with `NO [b'System busy!']`, the code falls back to the single-connection retry path, and the scan thread then blocks in `imaplib.readline()` on a half-open SSL socket for **44 minutes** until the SSL layer eventually raises `[SSL: BAD_LENGTH] bad length`. Cascade-fails 20 folders in one second.

Root cause: `imap-tools` `MailBox(...)` never had a socket read timeout set. The v0.7.8 TCP keepalive (60s idle, 10s probe, 5 count) detects dead peers — but QQ's failure mode is an application-level stall where TCP probes are still ACKed by the remote stack, so keepalive never fires. Only `sock.settimeout(N)` on the underlying `client.sock` bounds these stalls.

### Added

- **`IMAP_CONNECT_TIMEOUT = 15s`** on every `MailBox(...)` constructor (4 call sites). Caps TCP handshake latency that previously defaulted to kernel `TCP_SYN_RETRIES` (~2 min on Linux).
- **`IMAP_READ_TIMEOUT = 120s`** set via `sock.settimeout()` alongside the existing keepalive in `_set_imap_keepalive()`. A stalled `recv()` now raises `socket.timeout` after 2 minutes instead of hanging for 44 minutes.
- **`IMAP_PARALLEL_WORKER_TIMEOUT = 300s`** on every parallel-fetch `future.result(timeout=...)`. A single zombie worker can no longer block the entire 4-thread pool.
- **Single-retry on transient parallel failure** — when the first parallel attempt fails (QQ `System busy`, stalled worker, per-connection quota trip), the scanner logs a warning, sleeps `IMAP_PARALLEL_RETRY_DELAY_SECONDS = 5s`, and retries once before falling back to single-connection. QQ's "System busy" is usually resolved within seconds.
- **Parallel-fail partial preservation** — when one or more workers return a partial batch AND an error, the scanner no longer discards those partial results. They are still merged into `emails` so the next scan's UID-range filter can resume from the correct point. Fail-resume state now survives both catastrophic and partial parallel failures.
- **`mailbox.uids()` heartbeat** — two new progress callbacks bracket the server-side UID SEARCH: `"{folder}: searching UIDs (~N msgs)"` before and `"{folder}: N new UIDs to fetch"` after. On Chinese IMAP providers the SEARCH can take 30–120 s; the UI previously showed a frozen `fetching (~N msgs)` for this whole window.

### Fixed

- **`IMAP_CONNECTION_ERRORS` tuple expanded** to include `imaplib.IMAP4.abort`, `socket.timeout`, and `TimeoutError`. Without these, the new `sock.settimeout()` would raise uncaught exceptions and crash the whole account scan (previously only caught by the outer `OSError` by luck on Python 3.11+). Mid-command server drops now raise `imaplib.IMAP4.abort` and are properly caught, the folder is skipped with a warning, and the scan continues to the next folder.
- **`mailbox.uids()` exceptions now logged and absorbed** — the previous silent `except: all_uids = []` hid real failures. Now emits a `"IMAP uids() search failed for folder %r (%s); falling back to single-connection serial fetch"` warning so operators can correlate with provider-side throttling events.

### Tests

- 415 tests, 100% coverage (+4 from v0.8.1). New regression tests:
  - `test_imap_scan_parallel_worker_timeout_falls_back_to_single_conn` — simulates a stuck `future.result()` via a fake `ThreadPoolExecutor` that raises `concurrent.futures.TimeoutError`. Verifies the scan completes via single-conn fallback instead of hanging. **This is the v0.8.1 production-hang regression test.**
  - `test_imap_scan_parallel_retry_preserves_longer_partial_on_second_failure` — two consecutive parallel failures where attempt 2 returns more partial messages than attempt 1. Verifies the larger partial set wins the merge.
  - `test_imap_scan_publishes_heartbeat_around_uids_search` — verifies both pre- and post-SEARCH progress callbacks fire.
  - `test_imap_scan_uids_failure_is_caught_and_falls_back` — raises `socket.timeout` from `mailbox.uids()` and verifies the single-conn fallback still yields all messages.
- Existing `test_set_imap_keepalive_covers_all_branches` strengthened to assert `sock.settimeout(IMAP_READ_TIMEOUT)` is actually called (was previously only checking `setsockopt` calls).
- Existing 49 `FakeMailbox.__init__(self, host, port)` test fixtures updated to accept and ignore the new `timeout=` kwarg — no behavioral change, just signature compatibility.

### Expected impact on the live QQ scan

The scan that previously hung for 44 minutes with zero progress now completes or errors out within ~2 minutes per stalled folder (`IMAP_READ_TIMEOUT`). Individual folder timeouts no longer cascade to the rest of the account — the scan proceeds folder-by-folder with each timeout logged and its partial UID state preserved. The UI heartbeat shows `"INBOX: searching UIDs (~35626 msgs)"` and `"INBOX: N new UIDs to fetch"` during the SEARCH round-trip instead of a frozen bar.

### Performance guidance (documentation-only)

Full IMAP mailbox scans on large Chinese providers (QQ, 163, Aliyun) **are legitimately slow** and will remain so — the v0.8.1 benchmarks proved QQ's per-IP-per-account processing ceiling is ~32 msg/s (see handoff). A cold scan of a 35k-message INBOX will take ~18 minutes of wall clock at best. v0.8.2 does NOT make individual folders scan faster; it prevents the **hang** that made scans appear stuck and ensures that when a folder eventually fails, the scanner advances to the next one rather than being cascade-killed.

## [0.8.1] - 2026-04-19


### Why this release matters

The v0.7.10 + v0.8.0 full-mailbox rescan revealed that a substantial portion of scan errors (282 errors observed on an in-progress 35k QQ INBOX rescan) came from trying to download tracking pixels, unsubscribe links, and analytics beacons as if they were invoice PDFs. The scheduler was following every `best_download_url` returned by `analyze_email` through a full `httpx.get` + LLM extraction attempt + PDF parse, which wasted:

- One network round-trip (sometimes 30 s timeout)
- One LLM call to `extract_invoice_fields`
- Several MB of RSS during failed `parse_invoice` attempts
- Log noise (`No /Root object`, `Download returned HTML`, etc.)

This release adds a thin pre-download URL filter that catches the most common tracker patterns before spending any of those resources. Known issue `linktrace.triggerdelivery.com` downloaded as fake PDF (from ROADMAP v0.8.0+ known issues) is resolved.

### Added

- **`_is_blocked_download_url()` pre-flight filter** in `scheduler.py`. Checks each `best_download_url` from `analyze_email` against:
  - `LINK_HOST_BLOCKLIST` — hosts like `linktrace.triggerdelivery.com`, `click.linksynergy.com`, `beacon.mailchimp.com`, `trk.klclick.com`, generic `click.mail`/`email.analytics`/`tracking.pixel` hostname fragments
  - `LINK_PATH_BLOCKLIST_SUBSTRINGS` — path fragments `/unsubscribe`, `/track/`, `/trk/`, `/open/`, `/click?`, `/beacon`, `/pixel`
  - Static image extensions `.gif .jpg .jpeg .png .webp .ico .svg`
- **Content-Type post-GET validation.** If the downloaded response's `Content-Type` is not one of `application/pdf`, `application/octet-stream`, `application/xml`, `text/xml`, `application/zip`, `application/x-zip-compressed`, or `application/ofd`, the download is rejected with an info log explaining why. Absent/blank Content-Type still falls through to the filename-based guess (backwards-compatible with v0.8.0 behavior).

### Tests

- 411 tests, 100% coverage. New cases: blocklist recognizes tracker hosts / unsubscribe paths / static image extensions / and notably does NOT reject legitimate Chinese invoice platform URLs (`fapiao.jd.com`, `nnfp.jss.com.cn`). `_download_linked_invoice` skips blocked hosts without making HTTP calls. Rejects HTML Content-Type responses. Accepts PDF + ZIP + XML + octet-stream + OFD content types. Handles missing Content-Type headers.

### Expected impact

The 282 errors in the in-progress v0.7.10 recovery rescan are expected to drop by ~80–90% after deploy. Scan CPU time per affected email drops from ~30 s (network timeout + LLM + PDF parse) to <1 ms (URL substring check).

## [0.8.0] - 2026-04-19

### Why this release matters

Two user-reported quality issues, each small in code but meaningful in UX:

1. **Account page showed raw JSON scan state**: the `Last scan UID:` field on the email accounts page was rendering the raw `{"INBOX": {"uid": "40993", ...}, ...}` blob — up to 491+ characters for a 5-folder mailbox — rather than something a human can actually read. Now shows `5 folders · 47,849 messages · UID 40993`.

2. **IMAP cold-scan performance**: live benchmarks against QQ Mail (`imap.qq.com`) proved that 4 parallel IMAP connections deliver a measured **3.35× cold-scan speedup** (32.2 msg/s vs 9.6 msg/s single-connection) at the QQ server's throughput ceiling (~32 msg/s regardless of protocol tricks tried). This was confirmed empirically by testing 1/2/3/4/5 connections, pipelining, header-minimization, and per-message parsing. QQ is server-processing-bound, not bandwidth-bound.

### Added

- **`IMAP_FETCH_WORKERS = 4` constant** — when a folder has ≥ `IMAP_PARALLEL_THRESHOLD = 500` new UIDs to fetch, the scanner opens 4 parallel IMAP connections (via `concurrent.futures.ThreadPoolExecutor`), partitions the UID list across them, and merges results. All 4 workers use the same credentials and reconnect independently. Expected cold-scan improvement: 3.35× on QQ; 2–5× on other providers depending on their per-connection throughput cap.
- **Safe fallback** — if any parallel worker raises or returns an error string, the scanner logs a warning and retries the folder on the primary single connection. On servers with tight connection limits (e.g. <= 2 concurrent sessions), the fallback fires silently without crashing.
- **`_fetch_folder_worker` helper** — module-level function that runs in the thread pool, opens its own `MailBox` context, filters to its UID partition, and returns raw message dicts. Shares the same `IMAP_CONNECTION_ERRORS` catch, `mark_seen=False`, and `_set_imap_keepalive` as the main scan path.
- **Compact scan-state summary** on the email accounts page — `formatScanState()` and `parseScanState()` helpers in `SettingsView.vue` parse the JSON `last_scan_uid` and render `5 folders · 47,849 messages · UID 40993` instead of the raw blob. Raw JSON is still accessible as a tooltip (`title` attribute) for debugging. No backend changes.

### Changed

- **Benchmark findings** (document-only, no code): header minimization (`BODY.PEEK[HEADER.FIELDS (...)]` vs `BODY.PEEK[HEADER]`) provides no throughput benefit on QQ because QQ's IMAP response time scales with server processing cost, not bytes-on-wire. Pipelining on a single connection (depth 4) yields 1.66× vs baseline but is strictly dominated by 2 parallel connections at 2.38×. 4-conn + pipelining REGRESSES to 1.37× because QQ's combined in-flight quota kicks in.

### Tests

- 406 tests, 100% coverage. New tests for the parallel path: over-threshold triggers parallel, worker error string causes fallback, worker `Exception` causes fallback, `since` filter applied inside worker, dedup works across parallel workers, `FIRST_SCAN_LIMIT` respected via uid slicing, interim progress published during large parallel fetch, `IMAP_FETCH_WORKERS=1` uses single-connection path directly, messages with missing `Message-ID` handled, `_fetch_folder_worker` unit tests for error path and uid-list membership.

## [0.7.10] - 2026-04-19

### Why this release matters — CRITICAL CORRECTNESS HOTFIX

Production monitoring revealed that the QQ IMAP email account processed **103,732 emails across two scans (75,433 + 28,299) and saved ZERO invoices**, while the Outlook Graph account had correctly saved 201 invoices from 35,631 emails during the same period. This was a latent correctness bug that had been present since v0.7.2's lazy-fetch refactor, but was only noticed after v0.7.9 added user-visible telemetry that exposed the counter disparity.

Root cause: an ordering defect in `_process_single_email` (`scheduler.py` lines 263–273) where the tier-1 classifier was called BEFORE hydration, then hydration was only performed if the tier-1 classifier had ALREADY returned `is_invoice=True` or `None`. For IMAP emails that come in metadata-only (no body, no attachments — the whole point of the v0.7.2 lazy fetch), the tier-1 classifier at `email_classifier.py:132-135` would reject them as "no content or keywords" because `bool(email.attachments) is False` pre-hydration. That rejection then blocked the hydration that would have made the classification correct. A Catch-22.

Outlook happened to work because `OutlookScanner.scan` populates `body_text=bodyPreview` at scan time (email_scanner.py:864), giving tier-1 enough content to approve and trigger hydration. IMAP has no such preview path; emails genuinely arrive with `body_text=""` and `attachments=[]` and would only become classifiable after hydration — which never ran.

Production data as of v0.7.9 rescan (scan_log #26, QQ account):
- 75,423 extraction logs
- 75,423 `outcome=not_invoice` (100%)
- 0 `saved`, 0 `not_vat_invoice`, 0 `low_confidence`, 0 `duplicate`

This release fixes the ordering so unhydrated emails are ALWAYS hydrated before tier-1 classification. Expected impact: full QQ mailbox rescan should yield thousands of invoices.

### Fixed

- **Hydrate-before-classify ordering.** `_process_single_email` now unconditionally hydrates any `is_hydrated=False` email before calling `classifier.classify_tier1`. The previous logic's attempt at "lazy hydration only for emails that tier-1 approved" created an impossible condition where tier-1 couldn't approve pre-hydration data (empty attachments, empty body) but would block the hydration needed to provide that data. Already-hydrated emails (POP3's eager path, Outlook's bodyPreview path) are unaffected — they skip hydration as before.

### Tests

- 394 tests, 100% coverage.
- Replaced the v0.7.2-era `test_lazy_hydration_fires_only_for_invoice_candidates` test (which asserted the buggy behaviour) with `test_scheduler_hydrates_all_unhydrated_emails_before_classification` (regression test with production-number documentation in the docstring) and `test_scheduler_skips_hydration_for_already_hydrated_emails` (verifies POP3/Outlook pre-hydrated path is not double-hydrated).

### Upgrade + Verify

After deploying this release, operators with IMAP accounts that have not yielded any invoices should trigger a **full rescan** (`POST /scan/trigger` with `{"full": true}`) to reprocess the backlog that was previously silently discarded. The rescan will re-traverse the full mailbox under the fixed classification ordering. Expected yield: dependent on mailbox content, but the v0.7.9 Outlook baseline (201/35,631 = 0.56% of emails are invoices) is a reasonable expectation — for QQ at 103,732 emails scanned, that projects to ~580+ invoices recovered.

## [0.7.9] - 2026-04-19

### Why this release matters

v0.7.8 added rich per-folder scan telemetry to the backend (`total_folders`, `current_folder_idx`, `current_folder_name`, `folder_fetch_msg`, running `total_emails` updates every 200 messages) and the `/api/v1/scan/progress` endpoint surfaces them correctly — but the Vue dashboard was still rendering only the v0.7.4-era fields, so users watching a live scan still saw "Account: user@example.com" and nothing else. v0.7.9 wires the frontend up so the telemetry produced by v0.7.8 actually reaches the user.

### Added

- **Frontend folder telemetry rendering** in `ScanProgressBar.vue`:
  - New "Folder X/Y" line in the header card showing the current folder index, total folder count, and folder name, displayed as soon as the scanner publishes `total_folders`.
  - New "Fetching …" status line showing the scanner's own `folder_fetch_msg` (e.g. `"INBOX: +3800 msgs"`, `"Archive: unchanged, skipped"`, `"Other/Log Archive: 0 msgs fetched"`) so operators see what the IMAP session is doing moment-to-moment.
  - New dedicated **Folders progress bar** (violet, between the Account and Emails bars) showing `current_folder_idx / total_folders` as a percentage. Visible whenever the scanner is iterating folders.
  - The status line tail under the account header now appends folder context and falls back to `folder_fetch_msg` when no email-level details are available yet.
- **`ScanProgressData` TypeScript interface** extended with the four new fields (`total_folders`, `current_folder_idx`, `current_folder_name`, `folder_fetch_msg`). Default values added so existing callers don't need updates.
- **`statusLine` computed** in `useScanProgress()` composable now composes a richer one-liner using folder position + folder name when available, e.g. `"Account: user@example.com | Folder 3/22: Archive | Archive: +1400 msgs"`.

### Why this was a separate release

The backend telemetry was shipped in v0.7.8 and has been flowing to the API since then — this release is a pure frontend-rendering update with no backend code changes.

## [0.7.8] - 2026-04-19

### Why this release matters

Production QQ IMAP scans have been taking 60+ minutes and frequently crashing with `ssl.SSLEOFError` halfway through. Live monitoring of v0.7.7 — after researching IMAP-at-scale best practices from OfflineIMAP, imap-tools internals, and the RFC 3501/7162 families — identified five concrete bottlenecks. v0.7.8 ships the high-ROI subset as drop-in improvements that preserve all existing behaviour.

Expected real-world impact (per the research findings, to be measured in the next production rescan):

| Metric | v0.7.7 | v0.7.8 (expected) |
|---|---|---|
| Incremental scan (0 new msgs in 20 folders) | 30–60 min | **30–60 seconds** |
| Incremental scan (50 new msgs) | 30–60 min | **2–4 min** |
| Full scan of 100k mailbox | 60–90 min | **15–25 min** |
| Partial progress visibility during pass-1 | `total_emails=0` for an hour | Per-folder live telemetry |
| Partial state preservation on session drop | Lost | Preserved |

### Added

- **STATUS pre-flight folder-skip optimization.** Before running `SELECT folder` + bulk `FETCH`, the scanner now issues an IMAP `STATUS folder (UIDVALIDITY UIDNEXT MESSAGES)` — a cheap command that does not lock the folder. If `UIDNEXT` and `MESSAGES` both match the values we saved from the last successful scan, the folder is skipped entirely (no SELECT, no FETCH). On mailboxes with many large-but-static folders (Sent, Drafts-like archives, old auto-filed labels), this is the dominant cost reduction: a full scan of 20 folders where 18 are unchanged now takes ~20 STATUS round-trips instead of 20 full folder sweeps. Backed by research reference: OfflineIMAP uses the same technique ([imapserver.py](https://github.com/OfflineIMAP/offlineimap3/blob/8209ac20a7191cb5c0618f77858bfbc0839e6da3/offlineimap/imapserver.py#L596-L611)).

- **Folder-level progress telemetry.** The scanner now accepts an optional `progress_callback` parameter and publishes progress updates at every meaningful boundary: session start (with `total_folders`), each folder enter (`current_folder_idx`, `current_folder_name`, `folder_fetch_msg`), every 200 messages during a large fetch (running `total_emails`), and each folder finish (folder-level summary). `ScanProgress` gains four new fields — `total_folders`, `current_folder_idx`, `current_folder_name`, `folder_fetch_msg` — that surface through the existing `/scan/progress` endpoint and the `/scan/progress/stream` SSE. The scheduler wires a threadsafe callback (`asyncio.run_coroutine_threadsafe`) so the synchronous scanner thread can publish into the async event loop's progress broadcaster without any locking on the hot path. Users watching a scan now see real movement instead of a frozen `total_emails=0` for an hour.

- **TCP keepalive on IMAP sockets (`_set_imap_keepalive`).** Enables `SO_KEEPALIVE` + `TCP_KEEPIDLE=60s` / `TCP_KEEPINTVL=10s` / `TCP_KEEPCNT=5` on the underlying socket immediately after login. This detects silent NAT/firewall/server connection drops within ~100 seconds instead of hanging a multi-minute FETCH indefinitely. Applied to both `ImapScanner._scan_sync` and `ImapScanner._hydrate_sync`. macOS path uses `TCP_KEEPALIVE` (platform-gated). Safe no-op when the underlying client doesn't expose a raw socket (e.g. in tests).

- **Partial-state preservation on outer session drop.** The entire `with MailBox(...) as mailbox:` block is now wrapped in a `try/except IMAP_CONNECTION_ERRORS`. If the session dies during `__exit__` (e.g. `ssl.SSLEOFError` on LOGOUT when the socket is already half-closed), we log a warning and still return the partially-accumulated emails list plus the serialized `_last_scan_state` for all folders that completed before the drop. Previously the exception escaped and the entire scan run was discarded, including folder state that had been successfully collected.

### Changed

- **`imap-tools` bulk fetch size increased** from 100 to 500 for pass-1 metadata fetches. Per the research findings: `bulk=N` batches N UIDs into a single `UID FETCH` command, so on a 10k-message folder at 50ms RTT, `bulk=100` takes ~5s while `bulk=500` takes ~1s — a 3–8× speedup. The response size (~500 × 3KB headers = 1.5MB) is well under `imaplib._MAXLINE = 20MB` that imap-tools already sets, so there's no truncation risk for headers-only fetches.

- **Per-folder state schema extended** (backward-compatible). `EmailAccount.last_scan_uid` JSON now stores `{"uid", "uidvalidity", "uidnext", "messages"}` per folder. The new `uidnext` and `messages` fields power the STATUS pre-flight skip optimization. `_parse_imap_state` remains backward-compatible with the pre-v0.7.8 `{"uid", "uidvalidity"}` shape (missing fields parse as empty strings, which falls through to the full-fetch path).

### Tests

- 393 tests, 100% coverage. New test cases: `_set_imap_keepalive` across all platform and failure paths (None client, broken `.socket()`, successful Linux/macOS setsockopt, broken `setsockopt`), STATUS pre-flight skip when UIDNEXT and MESSAGES are unchanged, `progress_callback` invocation at folder boundaries with the full update schema, progress_callback exception isolation (buggy callback doesn't break scan), outer `with MailBox()` `__exit__` raising `SSLEOFError` still returns accumulated state, interim progress publishing every 200 messages during a large folder fetch, scheduler's `progress_callback` bridge between synchronous scanner thread and async event loop, and fallback for legacy scanners that don't accept `progress_callback` (`TypeError` swallow).

## [0.7.7] - 2026-04-18

### Why this release matters

Live production monitoring on v0.7.6 caught two real-world reliability bugs in a single scan:

1. **QQ Mail returned `NO Data: [System busy!]`** during an IMAP `FETCH` after ~12 minutes of sustained scanning. The `MailboxFetchError` exception was raised by imap-tools **inside the `for msg in iterator:` loop** — but our `try/except IMAP_CONNECTION_ERRORS` only wrapped the `mailbox.fetch()` call that returned the iterator, not the iteration itself. Result: one transient server-side rate-limit killed the entire QQ account scan, losing all per-folder progress.

2. **The scheduler's outer exception handler stamped `scan_log.finished_at` on error**, but in at least one observed case the stamping itself failed silently (swallowed by `except Exception: pass`) after a `db.rollback()` side effect, leaving `scan_log` row #16 stuck at `finished_at=NULL` indefinitely. Orphan "running" logs accumulated until the next service restart (handled only by the `lifespan` startup cleanup in `main.py`).

Both are shipped as fixes in this release.

### Fixed

- **IMAP per-folder fault isolation.** The `try/except IMAP_CONNECTION_ERRORS` in `ImapScanner._scan_sync` now wraps the entire `for msg in iterator:` block, not just the `mailbox.fetch()` setup call. A transient `MailboxFetchError` (rate limit, protocol error, connection drop mid-iteration) during one folder's fetch no longer kills the whole scan — messages yielded before the error survive, the current folder is finalized with whatever `highest_uid` was reached, and iteration continues to the next folder.
- **`MailboxFetchError` added to `IMAP_CONNECTION_ERRORS`** tuple so it's caught alongside `OSError`, `ssl.SSLError`, `imaplib.IMAP4.error`, and `MailboxLoginError`.
- **Orphan `scan_log` row cleanup at scan start.** Every invocation of `scan_all_accounts` now runs `UPDATE scan_logs SET finished_at = NOW(), error_message = 'Scan interrupted — orphan log cleaned up at next scan start' WHERE finished_at IS NULL AND error_message IS NULL` before creating new scan log rows. This guarantees phantom "running" rows are cleaned up even when the outer exception handler silently failed on a prior scan, not only on service restart.

### Tests

- 385 tests, 100% coverage.
- New regression tests:
  - `test_imap_scan_mailbox_fetch_error_mid_iteration_is_caught` — simulates `MailboxFetchError` raised mid-generator, verifies messages yielded before the error are preserved and the next folder's scan still runs.
  - `test_scheduler_stamps_orphan_scan_logs_on_next_scan_start` — seeds an orphan `scan_log` row with `finished_at=NULL`, runs `scan_all_accounts()`, asserts the orphan row is now stamped with `finished_at` and an "orphan" marker in `error_message`.

## [0.7.6] - 2026-04-18

### Why this release matters

Previously a manual scan was one button with one implicit behaviour: "fetch everything new since last time." Users who wanted to target a specific time window (e.g. "just re-scan the last 30 days after I fixed a classifier rule") or narrow to unread messages only had to rely on `full=true` which blew away ALL incremental state and re-scanned the entire mailbox.

v0.7.6 adds per-invocation manual-scan controls:

- **`unread_only`** — only fetch messages that have not been read yet
- **`since`** — only fetch messages received on or after a chosen point in time, with UI presets (Last 7 days, Last 30 days, Last 6 months, Last 1 year, All time) plus a custom date-time picker
- **Consistent UI across IMAP / POP3 / Outlook** — the same two controls apply to every account type

### Added

- **Backend: `ScanOptions` dataclass** on `app.services.email_scanner`:
  - `unread_only: bool` — when True, scanners apply server-side unread filtering where the protocol supports it
  - `since: datetime | None` — applied server-side for Graph (exact datetime), server-side DATE-granularity + client-side datetime refinement for IMAP, pure client-side for POP3 (no server-side date filter exists)
  - `reset_state: bool` — if True, existing per-folder state in `last_scan_uid` is discarded before scan; this is how `full=true` is now modelled under the hood
- **IMAP `_build_imap_criteria(options)` helper** — composes `imap-tools.AND(seen=False, date_gte=...)` or falls back to `"ALL"`. IMAP SINCE is DATE-granularity per RFC 3501, so the scan loop applies an exact datetime filter client-side on `received_at`.
- **Outlook `$filter` composition** — `receivedDateTime gt <incremental_watermark> and isRead eq false and receivedDateTime ge <options.since>` are combined with `and`. Incremental watermark is preserved; options layer on top unless `reset_state=True`.
- **POP3 client-side since filter** — POP3 has no server-side date or seen/unseen capability; `since` is applied by filtering on the `Date` header after `RETR`. `unread_only` is deliberately a no-op (POP3 protocol has no seen flag). Frontend shows a warning explaining this when both POP3 accounts and `unread_only` are active.
- **Scheduler `scan_all_accounts(options=None)`** — threads `ScanOptions` into every `scanner.scan()` call.
- **`POST /scan/trigger` JSON body** — now accepts `{full, unread_only, since}` as a JSON body. Legacy `full=true` query param is still honoured when no body is provided, preserving v0.7.5 API compatibility.
- **Frontend scan-options panel** in Settings → Scan Operations tab:
  - Checkbox: "Only unread messages"
  - Dropdown: time range (All time, 7d, 30d, 6m, 1y, Custom)
  - Custom datetime picker shows only when "Custom date…" is selected
  - POP3 warning banner appears when an enabled POP3 account is present and `unread_only` is checked
  - Toast on trigger shows which filters were applied (e.g. `Scan (unread only, since 2024-06-15) triggered`)

### Changed

- **Frontend API client `triggerScan`** now takes an options object `{full, unread_only, since}` instead of a single boolean. All call sites updated to pass the new options.
- **`POST /scan/trigger`** now accepts a JSON body. Legacy `?full=true` query param still works for backwards compat.

### Tests

- 383 tests, 100% coverage.
- New tests cover: `_build_imap_criteria` across all four mode combinations (none / unread_only / since / both), IMAP `_scan_sync` with `unread_only`, IMAP client-side `since` filter, IMAP `reset_state=True` discarding existing per-folder state, Outlook `$filter` compositions for each option independently and combined with incremental state, Outlook `reset_state` path, POP3 client-side `since` filter against `Date` header, POP3 `unread_only` correctly behaving as no-op, POP3 `reset_state` ignoring prior `known_ids`, scheduler threading options end-to-end, API endpoint parsing JSON body, API endpoint bridging `body.full=True` to state reset, API endpoint with no body still working (backwards compat).

## [0.7.5] - 2026-04-18

### Why this release matters

Before v0.7.5, every email scan had three hard, silent coverage gaps:

1. **IMAP `AND(seen=False)` on first scans** — any email you had already read in your mail client at the moment the account was first connected was invisible forever. Subsequent incremental scans only fetch UIDs strictly greater than the last-known UID, so already-read invoices that existed at first-scan time never entered the database.
2. **INBOX-only for IMAP and Outlook Graph** — invoices filed to `Archive`, `Bills/`, `发票/`, or auto-routed to `Junk`/`Spam` were never seen.
3. **Outlook 30-day first-scan cap** — a hardcoded `receivedDateTime ge {30 days ago}` filter meant any invoice older than 30 days at first-scan time was never fetched either.

v0.7.5 closes all three. On the first post-upgrade rescan in this project's own production environment:

| Account | Emails processed (v0.7.4) | Emails processed (v0.7.5) | Invoices found (v0.7.4) | Invoices found (v0.7.5) |
|---|---|---|---|---|
| Outlook (primary account) | 470 (INBOX, last 30 days) | **35,631** (all folders, full history) | 7 | **208** |

The Outlook account alone went from 470 to 35,631 emails scanned — a **76× increase** in coverage — and from 7 to 208 saved invoices.

### Changed

- **IMAP multi-folder scan** — the scanner now enumerates every mailbox via `MailBox.folder.list()` instead of scanning only the default INBOX. Scans **INBOX, `\Archive`, `\Junk`, and every custom user folder**. Deliberately skips:
  - `\Noselect` (structural containers that cannot be `SELECT`ed)
  - `\Drafts` (unsent mail)
  - `\Trash` (discarded mail)
  - `\All` (Gmail's `[Gmail]/All Mail` superset, which would double-process every message)
- **IMAP first-scan criteria changed from `AND(seen=False)` to `"ALL"`** — reads both seen and unseen messages. UID filtering still happens client-side so incremental scans remain correct. `mark_seen=False` is preserved so invoice-maid never flips your read state.
- **IMAP per-folder UID + UIDVALIDITY state** — `EmailAccount.last_scan_uid` now stores JSON `{folder_name: {uid, uidvalidity}}`. Each folder's progress is tracked independently; when a folder's `UIDVALIDITY` changes (e.g. mailbox was recreated server-side), that folder — and only that folder — is fully rescanned.
- **IMAP hydration selects the correct folder** — `hydrate_email()` now calls `mailbox.folder.set(email.folder)` before the UID fetch, so lazy-loading an email from `Archive` or a custom folder actually succeeds. Previously this silently fell back to INBOX and returned empty bodies.
- **IMAP oldest-first global ordering** — after all folders are collected, emails are sorted `received_at` ascending before processing, giving chronological extraction order regardless of which folder they came from.
- **IMAP cross-folder `Message-ID` dedup** — if the same email appears in INBOX and Archive (common in Gmail label-style mailboxes), it is processed only once per scan run. Uses the RFC 5322 `Message-ID` header as the dedup key.
- **Outlook Graph multi-folder scan** — recursively enumerates all mail folders via `GET /me/mailFolders` + `childFolders` traversal. Replaces the hardcoded `/me/mailFolders/inbox/messages` endpoint. Deliberately skips:
  - `wellKnownName` in `{drafts, deleteditems, outbox}`
  - `#microsoft.graph.mailSearchFolder` (virtual saved searches)
  - Folders with `totalItemCount == 0` (fast-path)
- **Outlook 30-day first-scan filter removed** — full mailbox history is fetched on first scan. Users with years of archived invoices can now backfill everything.
- **Outlook per-folder `receivedDateTime` watermark** — `last_scan_uid` stores JSON `{folder_id: last_received_dt}` per folder. Incremental scans use `$filter=receivedDateTime gt X` scoped per folder, ordered `$orderby=receivedDateTime asc`.
- **Outlook cross-folder `internetMessageId` dedup** — same semantics as IMAP Message-ID dedup.
- **Outlook folder-enumeration `seen_urls` guard** — prevents infinite pagination loops on malformed `@odata.nextLink` responses or adversarial/cyclic folder trees.
- **Scheduler `_last_scan_state` persistence** — after each scan, if the scanner exposes `_last_scan_state`, it replaces `EmailAccount.last_scan_uid` in one atomic write. IMAP and Outlook now use this path; POP3 continues to use the legacy per-email UID accumulation (no per-folder concept applies).
- **`EmailAccount.last_scan_uid` widened** from `VARCHAR(255)` to `TEXT` via migration `0007_last_scan_uid_text`. The per-folder JSON state can exceed 255 chars for mailboxes with many folders.

### Migration

- `0007_last_scan_uid_text` — widens `email_accounts.last_scan_uid` from `VARCHAR(255)` to `TEXT`. Backwards-compatible: an existing bare-string value (legacy format from v0.7.4 and earlier) is still recognized on read via `_parse_imap_state` / `_parse_graph_state` and seamlessly upgraded to the new per-folder JSON format on the next scan.

### Operational notes

- **First post-upgrade scan will be long.** The combined effect of removing `seen=False`, enumerating all folders, and (for Outlook) removing the 30-day cap means the first scan after upgrading from v0.7.4 fetches your entire historical mailbox. For the project's own Outlook account, this meant 35,631 emails for pass-1 metadata fetch. This is a one-time cost; subsequent scans remain incremental via the per-folder state.
- **POP3 accounts unchanged.** POP3 has no folder concept and no seen/unseen flag. The POP3 scanner's behavior is identical to v0.7.4.
- **SQLite `database is locked` warnings under high concurrency** (`EMAIL_CONCURRENCY=50`) are pre-existing and not a v0.7.5 regression. Future work may reduce concurrency for IMAP accounts specifically.

### Tests

- 368 tests, 100% coverage.
- New test coverage includes: IMAP multi-folder iteration across flag-driven skip rules (`\Drafts`, `\Trash`, `\Noselect`, `\All`), cross-folder `Message-ID` dedup where the duplicate has both a higher and a lower UID than the folder's running highest, `UIDVALIDITY` change forcing a folder-level full rescan, `folder.set()` failures gracefully skipping a folder without aborting the scan, `fetch()` failures gracefully skipping a folder, `hydrate_email` selecting the correct folder, state-helper backwards-compatibility parsing (legacy bare string, new JSON, invalid JSON fallback, valid JSON with wrong shape), Outlook recursive `childFolders` traversal, Outlook folder skip rules (`drafts`, `deleteditems`, `outbox`, `mailSearchFolder`, empty folders, folders without IDs), Outlook cross-folder `internetMessageId` dedup, Outlook per-folder `receivedDateTime` watermark advancement, Outlook `seen_urls` guard preventing `@odata.nextLink` cycles, scheduler persistence of `_last_scan_state` (both "new state" and "unchanged state" paths), and scheduler fallback to legacy per-email UID when no `_last_scan_state` is exposed (POP3).

## [0.7.4] - 2026-04-18

### Added
- **Dual-model AI connection test** — `POST /settings/ai/test-connection` now tests BOTH the chat model and the embedding model in parallel via `asyncio.gather`. Returns structured per-model status: `{ok, chat: {ok, model, latency_ms, detail, ...}, embed: {ok, model, dim, latency_ms, detail, ...}}`. Previously only the chat model was tested, silently leaving misconfigured embedding models to fail later during semantic search indexing.
- **Granular openai error handling** — the test endpoint distinguishes `auth` (401), `model_not_found` (404), `permission` (403), `rate_limited` (429 — treated as soft pass since endpoint is reachable), `timeout`, `connection`, `bad_request` (400), and `unknown` error types with human-readable messages.
- **Embedding dimension validation** — if the embedding model returns a different vector size than the configured `EMBED_DIM`, the test emits `dim_mismatch: true` with a WARNING message so users know to update the config before sqlite-vec silently rejects embeddings.
- **Two-dot status indicators** — Settings › AI 模型 page now shows separate green/red/gray dots next to both the chat model input and the embedding model input, each reflecting its own test result. Tooltip shows model name, latency, and detail.
- **`classification_tier` in extraction log API** — the tier (1/2/3) was captured in the DB since v0.4.0 but never exposed through `GET /scan/logs/{id}/extractions`. Now returned and rendered as a T1/T2/T3 badge per extraction row.
- **Parse metadata persistence** — new `parse_method` (qr/xml_xpath/ofd_struct/regex/llm), `parse_format` (pdf/xml/ofd), and `download_outcome` columns on `extraction_logs`. Populated by the scheduler at `saved`, `not_vat_invoice`, `low_confidence`, `duplicate` outcomes. Migration: `0006_extraction_parse_metadata`.
- **`GET /scan/logs/{id}/summary` endpoint** — returns aggregate counts by outcome, parse_method, and classification_tier for a scan log. Enables per-scan at-a-glance statistics without pulling every extraction record.
- **Scan summary cards in UI** — clicking a scan log now shows outcome count cards plus parse-method and classification-tier breakdowns above the extraction detail list.
- **Extraction row badges** — each extraction row now surfaces `classification_tier` (indigo T-badge), `parse_method`+`parse_format` (purple badge), and color-coded outcome badges (green for saved, amber for low_confidence/not_vat_invoice, slate for skipped/duplicate, red for error).

### Changed
- **Test endpoint response shape** — backwards-incompatible: clients reading `{ok, model, detail}` now need to read `{ok, chat: {...}, embed: {...}}`. Frontend updated.

### Tests
- 341 tests, 100% coverage. New: dual-model success path, dimension mismatch warning path, no-expected-dim path, per-openai-error-type matrix (auth / model_not_found / permission / rate_limited / timeout / bad_request / unknown), extraction log with parse metadata fields, scan summary aggregation endpoint (success + 404 + empty scan).

## [0.7.3] - 2026-04-18

### Added
- **Anti-scam three-layer defense** — detects invoice-fraud / phishing emails that slipped through previous pipelines (e.g. "代开各行业发票联系微信gn81186", "有发票開丨微信在附件上"):
  - **Tier-1 classifier** now rejects emails whose subject or body contains scam phrases (`代开`, `代开发票`, `有发票出售`, `联系微信`, `加QQ` …), inline WeChat/QQ contact IDs, or obfuscated phone numbers (digits separated by punctuation). No LLM call, no hydration, no attachment fetch.
  - **Tier-3 `analyze_email` LLM prompt** received a dedicated "诈骗 / 虚假发票邮件（必须拒绝）" section that overrides the attachment-is-invoice heuristic when scam signals are present.
  - **Extraction-time LLM prompt** gained a STEP 0 scam rejection layer that flags WeChat-for-invoice solicitations, obfuscated phone patterns, and ad-copy polluted buyer/seller fields as `is_valid_tax_invoice=false`.
- **Scheduler post-extraction sanity check** — even if the LLM extraction claims `is_valid_tax_invoice=true`, the scheduler inspects the resolved buyer/seller/item_summary against the same scam heuristic as tier-1. If the invoice "text" looks like fraud, it is logged as `not_vat_invoice` with reason `scam signal: <...>` and not saved.
- **Shared `is_scam_text()` helper** in `email_classifier.py` so classifier and scheduler apply identical detection rules.

### Changed
- **analyze_email cache key bumped** `analyze_email_v2` → `analyze_email_v3`. Stale classifications cached under the previous prompt (which may have accepted scam emails) are automatically bypassed.

### Tests
- 334 tests, 100% coverage. New tests cover: all three scam detection branches (phrase / contact pattern / obfuscated digits), tier-1 rejecting scam subject even when an invoice-looking PDF is attached, scheduler rejecting a scam invoice post-LLM-merge when the LLM hallucinated a real-looking seller but buyer was ad copy.

## [0.7.2] - 2026-04-18

### Changed
- **Metadata-first email fetch** — IMAP and Outlook scanners no longer download email bodies or attachment payloads during the initial scan pass. Only subject/from/date/size metadata is fetched. Bodies and attachments are retrieved lazily, only after the tier-1 classifier says the message might be an invoice. On large mailboxes (10k+ messages) this avoids downloading hundreds of megabytes of newsletter bodies and promotional attachments that immediately get discarded as non-invoice.
- **IMAP scan** uses `imap-tools` `headers_only=True` + `mark_seen=False` + `bulk=100` — drastically reducing per-message bandwidth and IMAP round-trips.
- **IMAP hydrate** opens a fresh short-lived IMAP connection per classified message and fetches the full MIME via `AND(uid=...)`. Scoped to individual messages, avoiding long-held connections during LLM classification latency.
- **Outlook scan** drops the eager `/attachments?$top=50` call. Pass 1 requests `$select=id,internetMessageId,subject,bodyPreview,from,receivedDateTime,hasAttachments` — bodyPreview (up to 255 chars) is enough for the tier-1 classifier.
- **Outlook hydrate** fetches full body via `$select=body`, then `/attachments` only when `hasAttachments=true`.
- **POP3 stays eager** — the protocol's `TOP` command is unreliable for extracting attachment metadata across all server implementations. Documented as the one protocol exception.
- **Hydration concurrency cap** — new `HYDRATION_CONCURRENCY=5` semaphore per account ensures we don't overwhelm IMAP servers with 50 simultaneous new connections for the second-pass fetch.

### Fixed
- **Hydration failure is non-fatal** — if a second-pass fetch fails (IMAP connection error, Outlook HTTP error), the message is skipped with a warning log; the scan continues processing other messages.

### Tests
- 331 tests, 100% coverage. New tests verify: IMAP `hydrate_email` fetches body+attachments and handles connection failures gracefully, Outlook `hydrate_email` skips `/attachments` endpoint when `hasAttachments=false`, POP3 default hydrate is a no-op, scheduler calls `hydrate_email` only for tier-1 positive/ambiguous emails (spam emails never trigger the second-pass fetch).

## [0.7.1] - 2026-04-18

### Changed
- **Aggressive LLM enrichment** — LLM `extract_invoice_fields` now fires whenever a saved invoice candidate has missing semantic fields (buyer/seller/type/summary), not just when parser confidence is low. User-requested: "let's not save LLM usage, use it to empower the service."
- **Selective merge policy** — LLM fills `buyer`, `seller`, `invoice_type`, `item_summary` when it returns non-未知 values. Parser keeps `invoice_no`, `invoice_date`, `amount` when the result is strong (QR/XML/OFD struct parse, or regex-matched valid 8/20-digit invoice_no). LLM only backfills identifiers when parser failed or produced an invalid format.
- **LLM veto gated on weak parse** — an LLM `is_valid_tax_invoice=false` response no longer discards invoices that the parser extracted via QR, XML, OFD, or a valid 8/20-digit regex match. This fixes false-negatives where the LLM mislabels real 电子普通发票 as invalid.
- **Prompt relaxation** — `extract_invoice.txt` now accepts an invoice as valid when `发票号码` is present AND at least 2 of 4 secondary signals are present, with the requirement that at least one signal must be VAT-specific (type title or tax rate/amount). Ordinary receipts with seller + total but no VAT markers are still rejected.
- **Unlimited first scan** — `FIRST_SCAN_LIMIT` default changed from 500 to unlimited (`None`). IMAP/POP3/Outlook scanners now fetch the full mailbox on initial scan. Subsequent incremental scans are already unlimited. Note: IMAP still uses `seen=False` and Outlook still uses a 30-day `receivedDateTime` filter — true full-history rescans may require clearing those filters in the future.

### Fixed
- **LLM exception fallback** — if the LLM call raises (timeout, rate limit, provider error), the parser result is still saved when strong enough. Previously the whole invoice was discarded as "error".

### Tests
- 321 tests, 100% coverage. New tests cover: enrichment fires on missing fields despite high parser confidence, parser 20-digit invoice_no survives LLM disagreement, strong parse survives LLM `is_valid=false` veto, LLM exception fallback preserves parser invoice, weak parse lets LLM backfill all fields, and LLM-returned 未知 values don't overwrite parser values.

## [0.7.0] - 2026-04-18

### Added
- **VAT invoice whitelist gate** — `VALID_INVOICE_TYPES` constant with all valid Chinese tax invoice types; scheduler rejects documents with unrecognised `invoice_type`, logging new `not_vat_invoice` outcome. Hotel receipts (入住凭证), ride itineraries (行程单), payment receipts, and foreign-currency receipts are no longer saved.
- **LLM rejection field** — `InvoiceExtract.is_valid_tax_invoice: bool`; rewritten `extract_invoice.txt` prompt performs explicit document validation before field extraction
- **VAT-specific confidence scoring** — weighted field scoring (invoice_no 30%, amount 25%, date 15%, buyer/seller 10% each, valid_type 10%) replaces naive field-count-based scoring
- **Text heuristic backup** — `_is_vat_document()` rule-based check used when LLM is unavailable (quota exhausted)
- **AI connection test endpoint** — `POST /settings/ai/test-connection` actually tests chat completion against the selected model instead of listing models
- **AI connection status indicator** — green/red indicator on Settings AI panel after testing

### Fixed
- **Doubled characters** (e.g. `霍霍城城` → `霍城`) — pdfplumber now calls `dedupe_chars(tolerance=1)` before text extraction
- **CID font artifacts** — PDF parser falls back to PyMuPDF when pdfplumber output contains more than 5 `(cid:N)` placeholders
- **XML legacy formats** — `parse_xml` handles GBK-encoded XMLs (航信/百望 tax-control systems) and recognises 14 additional element names covering 航信, 百望, and 数电票 formats
- **QR field-order bug** — corrected to STA spec (`parts[3]=invoice_no`, `parts[4]=amount`, `parts[5]=date`)
- **QR validation** — only QR codes with `parts[0]=="01"` and valid STA type code accepted; 数电票 URL-QR codes skipped cleanly
- **AI Settings test button** — now tests actual chat completion instead of listing models

### Changed
- **Confidence threshold 0.5 → 0.6** — stricter save gate; zero/sentinel amounts (< ¥0.10) treated as parse failures

## [0.6.3] - 2026-04-18

### Changed
- **Email concurrency raised from 5 to 50** — significantly faster scan throughput for large mailboxes

### Fixed
- **Overall progress percentage stuck at 5%** — formula now correctly uses `emails_processed / total_emails` and weights completed accounts properly, providing smooth 0-100% progression across all accounts

## [0.6.2] - 2026-04-18

### Fixed
- **Scan log timestamps inconsistent** — naive datetimes from the database are now normalized to UTC before serialization, ensuring the frontend renders all times consistently in the user's local timezone

## [0.6.1] - 2026-04-18

### Fixed
- **IMAP scanner crash on incremental scans** — `AND()` without parameters raises `ValueError` in imap-tools; replaced with `"ALL"` string criteria
- **Progress bar emails_processed not reset per-account** — counter now resets when switching accounts, preventing misleading "total decreasing" display

### Added
- **Full Rescan button** — "Full Rescan" button on Settings page resets `last_scan_uid` for all accounts, triggering a complete re-scan from scratch instead of incremental
- **`?full=true` query parameter on `POST /scan/trigger`** — API support for full rescan

## [0.6.0] - 2026-04-18

### Added
- **Concurrent email processing** — emails are now processed 5 at a time via `asyncio.Semaphore`-bounded workers instead of sequentially, providing 3-5x scan throughput improvement
- **Per-email DB sessions** — each concurrent email worker gets its own database session, eliminating session contention
- **Thread-safe progress tracking** — `scan_progress.py` now uses `asyncio.Lock` to protect all progress counter updates; added `inc_emails_processed()`, `inc_invoices_found()`, `inc_errors()` atomic increment helpers
- **IntegrityError handling** — concurrent invoice inserts and LLM cache writes now gracefully handle unique constraint races instead of crashing

### Changed
- **Scanner pagination limits raised** — all scanners now fetch up to 500 emails on first scan (was 100-200) and have no limit on subsequent incremental scans
- **Outlook scanner fully paginates** — removed hard 200-email cap; follows `@odata.nextLink` until all messages are fetched or `last_uid` is reached
- **IMAP scanner unlimited on incremental scans** — `limit=None` when `last_uid` is set, fetching all new mail since last scan
- **POP3 scanner processes full mailbox** — on incremental scans, processes all messages from newest to oldest until hitting known IDs
- **CPU-bound parsing off event loop** — `parse_invoice()` now runs via `asyncio.to_thread()` to avoid blocking the async event loop during PDF/QR extraction
- **Progress functions are now async** — `update_progress()`, `finish_progress()`, `inc_*()` are all `async def` with lock protection

### Fixed
- **Progress bar stuck at 50%/99% on completion** — `finish_progress()` now sets `current_account_idx` and `current_email_idx` to their maximum values when phase is DONE, ensuring all progress bars reach 100%

## [0.5.7] - 2026-04-18

### Fixed
- **Scan log invoice count always zero** — `invoices_found` and `finished_at` are now set in a single commit instead of two separate commits that caused the value to be lost due to SQLAlchemy session expiration between commits

### Changed
- **Release workflow includes changelog** — GitHub Releases now include the matching CHANGELOG.md section instead of only an auto-generated diff link
- **CHANGELOG ordering corrected** — entries now strictly follow reverse-chronological order; removed duplicate v0.5.0/v0.4.5 block

## [0.5.6] - 2026-04-17

### Changed
- **LLM-first email analysis pipeline** — scan classification now uses only hard Tier 1 negatives/strong attachment positives plus a single structured LLM analysis call for everything else.
- **Single targeted link download** — Tier 3 scanning no longer blindly downloads every body link. The backend now asks the LLM to classify the email, choose one best invoice URL, return extraction hints, and only downloads that highest-confidence link.
- **PDF-first processing order** — attachments/downloads are prioritized as PDF → OFD → XML, with LLM format hints able to confirm PDF-first ordering.

## [0.5.5] - 2026-04-17

### Fixed
- **Scan progress panel never appeared** — root cause: the SSE composable used `onmessage` which only fires for unnamed events, but the backend emits named `event: "progress"` events. Fixed by adding `addEventListener('progress', handler)` alongside `onmessage` as fallback
- **Progress state not visible on connect** — composable now polls `GET /scan/progress` immediately on `connect()` so the current backend state renders instantly (before the first SSE push arrives)
- **App automatically switches to Scan tab when a scan starts** — so users always see the progress bar whether the scan was triggered manually or by the scheduler

## [0.5.4] - 2026-04-17

### Added
- **Richer scan progress detail** — Scan Operations progress panel now shows:
  - Classification tier badge (T1 free-local / T2 scored / **T3·LLM** in amber to indicate an LLM call)
  - Current download link URL + live outcome (downloading / saved / failed)
  - Extraction method badge (QR / XML / OFD / LLM / Regex)
  - File format badge (PDF / XML / OFD)
  - Completion summary shows email count alongside invoice count
- **Known issues documented** in ROADMAP.md:
  - Email tracking pixels (e.g. linktrace.triggerdelivery.com) fetched as fake PDFs — parse fails gracefully, fix planned
  - Nuonuo/JSScloud invoice links redirect to CDN HTML pages not direct PDFs — anti-crawl protection blocks server-side download

## [0.5.3] - 2026-04-17

### Fixed
- **Outlook auth badge no longer flickers on page load** — badge and button now show a neutral gray "Checking..." spinner while the status is being fetched, then transition smoothly to the real state. No more jarring amber→green flash.
- **Stale "Running" scan log entries after service restart** — on startup the backend now marks any scan log that has no `finished_at` and no `error_message` as "Scan interrupted — service was restarted while scan was running". These previously showed as permanently "Running" in the Scan Operations tab.

## [0.5.2] - 2026-04-17

### Changed
- **Outlook authentication status badge** — each Outlook account row now shows a live "✓ Authenticated" (green) or "⚠ Not authenticated" (amber) badge, fetched from the backend on Settings load and updated immediately after a successful OAuth flow
- **Authenticate / Re-authenticate button** — blue primary button when not authenticated; gray secondary when already authenticated, making the action intent clear at a glance
- **Toast notifications wider and longer** — minimum 440px, maximum 600px; error toasts last 10 s, info toasts 7 s, success toasts 5 s

## [0.5.1] - 2026-04-17

### Fixed
- **OAuth login loop (root cause)** — `oauth_token_path` was NULL for Outlook accounts created before v0.2.1, causing the token to be silently discarded after every successful Microsoft authentication. Fixed by:
  - `POST /accounts/{id}/oauth/initiate` now auto-assigns `oauth_token_path` when it is NULL before starting the device flow
  - `_acquire_token_sync` raises immediately with a clear error when `oauth_token_path` is NULL, rather than silently loading an empty cache that always fails
  - Alembic migration `0005_backfill_oauth_token_path` backfills `oauth_token_path` for all existing Outlook accounts on next upgrade

## [0.5.0] - 2026-04-17

### Fixed
- **OAuth login loop** — `_attach_flow_task` now captures `oauth_token_path` and `outlook_account_type` as primitive strings before background execution, eliminating `MissingGreenlet` crashes from ORM attribute access after session expiry
- **OAuth token not saved after successful Microsoft login** — `_complete_device_flow_with_path_sync` force-writes the token cache when `access_token` is present, regardless of `has_state_changed`; old code silently skipped saving and caused authentication to loop
- **OAuth error detail hidden** — `pollOAuthStatus` now shows the `state.detail` message in an error toast when authorization fails or expires, instead of silently closing the modal
- **Upgrade script false-positive health check** — `invoice-maid-upgrade` now auto-detects the service port from `/etc/systemd/system/invoice-maid.service` instead of hardcoding port 8000; this caused the script to report "upgrade OK" while probing a stale old process on 8000 instead of the newly restarted service
- **Toast notifications too small and disappearing too fast** — toasts now use type-aware auto-durations (error: 7s, info: 5s, success: 4s) and have a proper minimum width of 360px, preventing messages from being squeezed into a few words per line
- Outlook personal account OAuth now uses Microsoft Graph Explorer client ID (14d82eec-...), supporting personal @outlook.com, @live.cn, @hotmail.com, @msn.com without Azure App Registration
- Scan job no longer aborts when one mailbox fails — each account scanned independently, failures logged per-account
- MissingGreenlet crash on scan failure resolved — failed accounts write error state via raw SQL after rollback
- Toast notifications wider (max-w-md) to prevent long messages wrapping into multiple lines
- Account form modal widened (sm:max-w-2xl) for Outlook personal/organizational radio group
- OAuth authentication modal widened (sm:max-w-xl) for device code display

### Changed
- OUTLOOK_PERSONAL_CLIENT_ID default changed from Azure CLI to Graph Explorer (14d82eec-...)

## [0.4.4] - 2026-04-17

### Added
- Outlook accounts now store `outlook_account_type` so Invoice Maid can distinguish personal Microsoft accounts from organizational Azure AD mailboxes

### Changed
- Outlook OAuth now selects the correct Microsoft public client ID and authority tenant for personal (`consumers`) vs organizational (`common`) accounts
- New Outlook accounts auto-detect account type from the mailbox domain while still allowing explicit organizational override

## [0.4.3] - 2026-04-17

### Fixed
- Outlook OAuth device code flow now uses the well-known Microsoft Office public client ID (`d3590ed6-52b3-4102-aeff-aad2292ab01c`) by default, allowing personal `@outlook.com`, `@live.com`, `@hotmail.com`, and `@live.cn` accounts to authenticate without needing an Azure App Registration
- `username` field for Outlook accounts now stores the mailbox email address instead of an Azure App Client ID (the client ID is now in config)
- Frontend Outlook account form now correctly labels the field "Microsoft Account Email" and shows the appropriate email placeholder

### Added
- `OUTLOOK_CLIENT_ID` environment variable (default: Microsoft Office well-known ID) to override for work/school Azure AD accounts
- `deploy/install.sh` — idempotent one-command production installer: creates system user, clones repo, builds venv, hashes admin password, writes `/etc/invoice-maid/invoice-maid.env`, runs Alembic migrations, installs systemd service, and optionally starts it. Supports headless (`--yes`), dry-run, random password, and version pinning flags.
- `deploy/invoice-maid-upgrade` — upgrade driver installed to `/usr/local/sbin/`: fetch latest tag, optional pre-backup, `pip install --upgrade`, `alembic upgrade head`, service restart, health probe with retries.
- Docker deployment support with a multi-stage root `Dockerfile`, `docker-compose.yml`, `.dockerignore`, and a development hot-reload compose override example

### Changed
- `deploy/invoice-maid.service` hardened with `NoNewPrivileges`, `PrivateTmp`, `ProtectSystem=full`, `ProtectHome`, `ReadWritePaths`, `Restart=on-failure`; adds `{{ENV_FILE}}`, `{{PORT}}`, `{{DATA_DIR}}` placeholders; switches from `After=network.target` to `After=network-online.target`

## [0.4.2] - 2026-04-17

### Changed
- Bumped to v0.4.2 — deploy tooling and Docker support

## [0.4.0] - 2026-04-17

### Added
- Tiered email classification pipeline with zero-LLM Tier 1/2 heuristics and enriched Tier 3 LLM fallback
- `classification_tier` audit field on `ExtractionLog` plus Alembic migration `0003_v040_classifier_tier`
- Seeded `AppSettings` keys for classifier trusted senders and extra keywords

### Changed
- Scheduler scan pipeline now loads classifier settings once per run and only calls `ai.classify_email()` for ambiguous emails

## [0.3.0] - 2026-04-17

### Added
- Real-time scan progress: `GET /api/v1/scan/progress/stream` SSE endpoint pushes live updates for account, email, and attachment loops
- `GET /api/v1/scan/progress` polling snapshot fallback
- `ScanProgress` in-process singleton with per-account, per-email, and per-attachment signal points; weighted `overall_pct` computation
- `POST /api/v1/scan/trigger` now returns `409` when a scan is already in progress (concurrent scan guard via asyncio lock)
- JWT accepted via `?token=` query parameter for native `EventSource` connections (browsers cannot set Authorization headers on EventSource)
- `useScanProgress` Vue composable: SSE-first with 2 s polling fallback and auto-reconnect
- `ScanProgressBar` component: 3 nested progress bars (overall → per-account → per-email) with status line and done/error banners
- Scan Operations tab now shows live progress while scanning with final fetchLogs refresh on completion
- `LOG_LEVEL` environment variable (default `INFO`) for controlling application log verbosity
- `app.logging_config` module: installs root-logger stderr handler at startup, suppresses benign passlib bcrypt version traceback, sets per-library log levels
- Nginx SSE location block in deploy template (`proxy_buffering off`, `proxy_cache off`) — required for EventSource to work behind nginx

### Fixed
- Application loggers (`app.*`, `apscheduler`) previously had no root handler and silently dropped all `logger.info()` / `logger.warning()` calls; now routed to stderr and captured by the systemd journal
- Suppress benign `(trapped) error reading bcrypt version` passlib traceback on bcrypt ≥ 4.1

## [0.2.1] - 2026-04-17

### Fixed
- Outlook OAuth device code flow now starts only from dedicated account API endpoints instead of scan/test-connection
- Outlook account creation now auto-assigns a file-backed OAuth token cache path for single-worker deployments
- Outlook connection tests now return a specific authorization-required message when no cached token is available

### Added
- `POST /api/v1/accounts/{id}/oauth/initiate` to start or resume Outlook device authorization
- `GET /api/v1/accounts/{id}/oauth/status` to poll in-memory OAuth device flow state

## [0.2.0] - 2026-04-17

### Added
- Per-email extraction audit log with outcome tracking (saved, duplicate, skipped, parse error, not invoice)
- Manual invoice field correction UI with per-field audit trail and `CorrectionLog` model
- `is_manually_corrected` flag on invoices
- CSV export endpoint (`GET /invoices/export?format=csv`) with UTF-8 BOM and date filters
- Outbound webhooks on `invoice.created` with HMAC-SHA256 signature and `WebhookLog` model
- Saved views / smart filters (`GET/POST/DELETE /views`) persisting named search states
- Spend analytics: monthly spend, top sellers, count by type/method, average confidence
- Similar invoice discovery endpoint (`GET /invoices/{id}/similar`) via sqlite-vec KNN or FTS5 fallback
- AI model settings management via web UI (`GET/PUT /settings/ai`, `GET /settings/ai/models`)
- `AppSettings` model for database-backed runtime configuration with encrypted API key storage
- Project icon embedded as favicon, login page branding, and navigation bar logo
- Login rate limiting (10 req/min/IP via slowapi) with `Retry-After` on 429
- Rich health endpoint reporting DB, scheduler, sqlite-vec, invoice count, and last scan time
- Alembic migration `0002_v020_audit_and_corrections` for all new tables and columns
- Playwright E2E smoke tests with backend-backed deterministic data seeding

### Changed
- Exception handlers in email scanner now use specific exception types instead of bare `except Exception`
- APScheduler startup enforces single-worker guard with warning on multi-worker detection
- Log levels standardized across invoice parsers (DEBUG/INFO/WARNING/ERROR convention)
- Config type safety improved: removed `cast()` workarounds for required Pydantic fields
- Semantic search pagination now respects `page` and `size` parameters (was hardcoded to page=1)
- CORS tightened: removed `allow_credentials=True` with wildcard origins
- Frontend download flow preserves real file extension for XML/OFD invoices

### Fixed
- AppLayout rendering bug that caused protected pages to appear empty (RouterView → slot)
- POP3 scanner replaced non-existent `MailBoxPop3` with stdlib `poplib` parser
- Email body download links now ingested by scan pipeline
- Production embedding storage created during `init_db()` with graceful sqlite-vec fallback
- Scheduler failure-path logging no longer crashes on expired ORM objects after rollback

## [0.1.0] - 2026-04-17

### Added
- Email inbox scanning: IMAP, POP3, QQ Mail (app password), Microsoft Outlook (OAuth device code flow)
- AI-powered email classification using OpenAI-compatible LLM
- Invoice parsing for PDF, XML, and OFD formats
- QR code extraction for Chinese VAT invoice fields
- Structured field extraction: buyer, seller, amount, date, type, item description
- LLM-based field extraction with instructor for structured output
- Full-text search via SQLite FTS5
- Optional semantic search via sqlite-vec embeddings
- Web UI: invoice search with date filtering, PDF preview, single and batch ZIP download
- Single-user JWT authentication
- Scheduled periodic email scanning via APScheduler
- Systemd service and nginx reverse proxy templates
- LLM response caching by content hash
- Canonical invoice file naming: {buyer}_{seller}_{invoice_no}_{date}_{amount}.pdf
