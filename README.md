# 🛡️ Thai Ads Blocker Filterlist (ตัวกรองบล็อกโฆษณาไทย)

> **Thai Adblock Filterlist** — รายการกฎสำหรับบล็อกโฆษณาไทย แบนเนอร์เว็บพนัน ป้ายลอยติดขอบจอ (Sticky Banner) และลิงก์ย่อครอบลิงก์ (Shortlinks/Redirects) บนเว็บอ่านการ์ตูน มังงะ ดูอนิเมะ และเว็บดูหนัง รองรับ **uBlock Origin**, **AdGuard**, และ **Brave Shields** อัปเดตอัตโนมัติ

![Adblock](https://img.shields.io/badge/Adblock-uBlock%20%7C%20AdGuard%20%7C%20Brave-green?style=flat-square)
![Updated](https://img.shields.io/badge/Update-Every%2024%20Hours-blue?style=flat-square)
![License](https://img.shields.io/badge/License-MIT-orange?style=flat-square)

---

## 🌐 ลิงก์ Raw Filterlist (นำลิงก์นี้ไปใส่ในโปรแกรม)

คัดลอกลิงก์ด้านล่างนี้ไปใส่ใน Adblocker ของคุณ:

```text
https://raw.githubusercontent.com/scrawnysatyr/scrawnydeck_ads/main/adblock_filterlist.txt
```

---

## 📖 วิธีติดตั้งและใช้งานใน Adblocker ยอดนิยม

### 1. 🟥 uBlock Origin (แนะนำที่สุด ⭐)
1. คลิกที่ไอคอน **uBlock Origin** ในเบราว์เซอร์ -> คลิกไอคอนรูป **ฟันเฟือง (Open the dashboard)**
2. ไปที่แถบ **"Filter lists" (รายการตัวกรอง)** ด้านบน
3. เลื่อนลงมาล่างสุดที่หัวข้อ **"Custom" (กำหนดเอง)**
4. ติ๊กถูกที่ช่อง **"Import..." (นำเข้า...)**
5. วางลิงก์ Raw ลงในช่องข้อความ:
   ```text
   https://raw.githubusercontent.com/scrawnysatyr/scrawnydeck_ads/main/adblock_filterlist.txt
   ```
6. กดปุ่มสีส้ม **"Apply changes" (นำการเปลี่ยนแปลงไปใช้)** ด้านบน

---

### 2. 🟩 AdGuard (Extension, Windows & Android App)
1. เปิด **AdGuard Settings** (การตั้งค่า)
2. ไปที่เมนู **"Filters" (ตัวกรอง)** ด้านซ้าย
3. เลือก **"Custom" (กำหนดเอง)** -> คลิกปุ่ม **"Add custom filter" (เพิ่มตัวกรองที่กำหนดเอง)**
4. ในช่อง URL ให้วางลิงก์:
   ```text
   https://raw.githubusercontent.com/scrawnysatyr/scrawnydeck_ads/main/adblock_filterlist.txt
   ```
5. ตั้งชื่อ เช่น `Thai Ads Blocker` แล้วกด **Next / Add**

---

### 3. 🦁 Brave Browser (Brave Shields)
1. พิมพ์ที่แถบ URL ของเบราว์เซอร์: `brave://settings/shields/filters` แล้วกด Enter
2. เลื่อนลงมาล่างสุดที่หัวข้อ **"Add custom filter lists" (เพิ่มรายการตัวกรองที่กำหนดเอง)**
3. วางลิงก์ Raw:
   ```text
   https://raw.githubusercontent.com/scrawnysatyr/scrawnydeck_ads/main/adblock_filterlist.txt
   ```
4. กดปุ่ม **"Add" (เพิ่ม)**

---

### 4. 🔴 Adblock Plus (ABP)
1. เปิดการตั้งค่า **Adblock Plus Settings**
2. ไปที่แถบ **"Advanced" (ขั้นสูง)**
3. เลื่อนลงมาที่หัวข้อ **"Filter lists"** -> คลิก **"Add a new filter list"**
4. วางลิงก์ Raw แล้วกด **"Add a filter list"**

---

## 💬 ขอเพิ่มเว็บไซต์ / รายงานโฆษณาที่ยังไม่ถูกบล็อก (Request & Feedback)

หากคุณพบเว็บไซต์การ์ตูน/มังงะ/สตรีมมิ่งที่ยังมีโฆษณา หรือต้องการขอให้เพิ่มเว็บไซต์ใหม่เข้ามาในระบบ สามารถแจ้งได้ง่ายๆ ผ่าน **GitHub Issues**:

👉 **[คลิกที่นี่เพื่อเปิด Issue แจ้งขอเพิ่มเว็บ / รายงานโฆษณา](https://github.com/scrawnysatyr/scrawnydeck_ads/issues/new)**

### ข้อมูลที่แนะนำในการแจ้ง:
- **ลิงก์หน้าเว็บ (URL)** ที่พบโฆษณา
- **ประเภทของโฆษณา** เช่น แบนเนอร์เว็บพนัน, ป้ายลอยติดขอบจอด้านล่าง, หรือคลิกแล้วเด้งไปเว็บอื่น

---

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
