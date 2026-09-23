# ScrawnyFilter - Native Ad Banner & Sticky Detector

A dedicated tool built in Python for scanning websites, detecting ad banners, sticky ads, external links, and shortlinks (`ibit.ly`, `t.ly`, `bit.ly`, etc.), and generating patched Adblock filter lists.

## Features
- **100% Native Desktop UI**: Runs directly on Windows via Tkinter + Pillow (no web server required).
- **CLI Mode**: Fast command-line scanning with auto-patching for automation and scheduled scripts.
- **Grouped by Domain & Date Added**:
  - Filter list (`adblock_filterlist.txt`) is partitioned by domain sections (`! ===== [ domain.com ] =====`).
  - Rules under each domain are sub-grouped by date added (`! --- Date: YYYY-MM-DD ---`).
  - **Smart Date Guard**: If no new rules are found on a re-scan, no date is added and the existing file is untouched.
  - Inline timestamps recorded for each rule (`! Added at: YYYY-MM-DD HH:MM:SS`).
- **Interactive Adblock Preview**:
  - Live Before/After toggle showing what the page looks like with banners and sticky elements hidden.
- **Sticky / Floating Banner Detection**: Identifies `position: fixed`, `sticky`, and floating ad bars.
- **Shortlink & Redirect Resolver**: Detects internal redirects (`/go/`, `?url=`, `?dest=`) leading to ads.

---

## 1. Native Desktop UI

Double-click **`run.bat`** (or `run_native.bat`) to open the GUI.

### In the UI:
1. Enter the target URL in the top input.
2. Ensure **"💾 Auto-Save to Filterlist (.txt)"** is checked.
3. Click **⚡ Scan Website**.
4. Browse detected banners on the left panel with image previews, domain information, and ad category badges.
5. Click any ad card to toggle blocking on or off.
6. Use **Original Page (Before)** vs **🛡️ Adblocked (After)** on the right panel to test live blocking simulation.
7. Click **"📥 Export As..."** or copy rules to clipboard anytime.

---

## 2. CLI Mode (Command Line)

You can run automated scans directly from the terminal or scripts:

```cmd
C:\Users\com-02-0170\AppData\Roaming\uv\python\cpython-3.12.12-windows-x86_64-none\python.exe cli.py "https://www.up-manga.com/..."
```

### CLI Arguments:
- `url`: Target webpage URL to scan.
- `-o, --output`: Target filter file to update (default: `adblock_filterlist.txt`).
- `--sticky-only`: Only extract sticky and floating ad banners.

---

## 3. Filterlist Format Sample (`adblock_filterlist.txt`)

```text
! Title: ScrawnyFilter Custom Adblock List
! Format: uBlock Origin / AdGuard / Brave compatible
! Grouped by: Domain -> Date Added
! -------------------------------------------------------------

! ==================== [ up-manga.com ] ====================
! --- Date: 2026-09-23 ---
||ibit.ly^ ! Added at: 2026-09-23 13:52:47
up-manga.com##a[href*="ibit.ly"] ! Added at: 2026-09-23 13:52:47
up-manga.com##div.sticky-bottom-inside ! Added at: 2026-09-23 13:52:47
up-manga.com##img[src*="/wp-content/uploads/2026/08/728x90-ufafatbbb43.gif"] ! Added at: 2026-09-23 13:52:47
```
