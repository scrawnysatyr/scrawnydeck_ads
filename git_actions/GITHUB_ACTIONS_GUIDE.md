# 🚀 คู่มือการตั้งค่า GitHub Actions สำหรับ Auto-Scan Filterlist ทุก 12 ชม.

โฟลเดอร์นี้จัดเตรียมระบบสำหรับรันการสแกนอัตโนมัติบน GitHub Actions และ commit push ไฟล์ `adblock_filterlist.txt` ขึ้น GitHub อัตโนมัติ

---

## 📁 โครงสร้างไฟล์ที่เตรียมไว้ให้
- **`git_actions/url.txt`**: ไฟล์สำหรับใส่รายการ URL ที่ต้องการให้สแกน (บรรทัดละ 1 URL)
- **`git_actions/batch_scan.py`**: สคริปต์สแกนทีละ URL จาก `url.txt` แล้ว patch เข้า `adblock_filterlist.txt`
- **`.github/workflows/update_filterlist.yml`**: ไฟล์ GitHub Actions Workflow ตั้งเวลารันอัตโนมัติทุก 12 ชั่วโมง (`cron: '0 */12 * * *'`)

---

## 🛠️ ขั้นตอนการสร้าง Git และ Push ขึ้น GitHub

### ขั้นตอนที่ 1: สร้าง Repository ใหม่บน GitHub
1. เข้าไปที่ [GitHub.com](https://github.com) แล้วกด **New repository**
2. ตั้งชื่อ เช่น `my-adblock-filterlist` (เลือกเป็น Public หรือ Private ก็ได้)
3. กด **Create repository**

---

### ขั้นตอนที่ 2: ตั้งค่า Git บนเครื่องคอมพิวเตอร์ของคุณ
เปิด Terminal หรือ Command Prompt (`cmd`) ที่โฟลเดอร์โปรเจกต์นี้:

```cmd
cd /d C:\Users\com-02-0170\Desktop\ScrawnyFilterList
git init
git add .
git commit -m "feat: initial commit with native scanner and github actions"
git branch -M main
git remote add origin https://github.com/<YOUR-USERNAME>/<YOUR-REPO-NAME>.git
git push -u origin main
```
*(เปลี่ยน `<YOUR-USERNAME>` และ `<YOUR-REPO-NAME>` เป็นชื่อ GitHub ของคุณ)*

---

### ขั้นตอนที่ 3: เปิดสิทธิ์ Write Permission ให้ GitHub Actions (สำคัญมาก ⚠️)
เพื่อให้ GitHub Action สามารถ push ไฟล์ `adblock_filterlist.txt` กลับเข้ามาที่ repo ได้อัตโนมัติ:

1. ในหน้า GitHub Repo ของคุณ ไปที่แถบ **Settings** (รูปฟันเฟือง)
2. เมนูด้านซ้าย เลือก **Actions** -> **General**
3. เลื่อนลงมาที่หัวข้อ **Workflow permissions**
4. ติ๊กเลือก:
   - 🔘 **Read and write permissions**
5. ติ๊กถูกที่ช่อง:
   - ☑️ **Allow GitHub Actions to create and approve pull requests**
6. กดปุ่ม **Save**

---

## 🌐 ลิงก์ Raw URL สำหรับนำไปใส่ใน uBlock Origin / AdGuard

เมื่อ Push ขึ้น GitHub แล้ว ลิงก์ Raw จะอยู่ในรูปแบบ:
```text
https://raw.githubusercontent.com/<YOUR-USERNAME>/<YOUR-REPO-NAME>/main/adblock_filterlist.txt
```

### วิธีนำไป Subscribe ใน Adblocker:
1. **uBlock Origin**: 
   - เปิด uBlock Origin Dashboard -> **Filter lists** -> เลื่อนลงล่างสุดคลิก **Import**
   - นำลิงก์ `https://raw.githubusercontent.com/.../adblock_filterlist.txt` ไปวาง -> กด **Apply changes**
2. **AdGuard / Brave Shields**:
   - ไปที่ Custom Filters -> Add Custom Filter List URL วางลิงก์นี้ได้ทันที

---

## ⚡ การทดสอบสั่งรันทันทีโดยไม่ต้องรอ 12 ชม.
1. ไปที่หน้า GitHub Repo ของคุณ -> แถบ **Actions**
2. คลิกเลือก workflow: **🛡️ Auto Scan Ads & Update Filterlist** ทางซ้าย
3. กดปุ่ม **Run workflow** -> เลือก Branch `main` -> กดปุ่มสีเขียว **Run workflow**
4. เมื่อรันเสร็จ หากพบ ads ใหม่ ระบบจะ commit และ push อัปเดต `adblock_filterlist.txt` ให้ทันที!
