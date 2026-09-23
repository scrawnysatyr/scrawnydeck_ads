# 🚀 Cross-Repo Setup Guide: Auto-Scan & Push to Rules Repo

ระบบนี้ตั้งค่าให้:
- **Scanner Repo**: `https://github.com/scrawnysatyr/scrawny-thai-ads-auto` (รัน GitHub Action สแกนหา Ads ทุก 12 ชม.)
- **Rules Repo**: `https://github.com/scrawnysatyr/scrawny-thai-ads-rules` (รับไฟล์ `adblock_filterlist.txt` อัตโนมัติสำหรับให้คนอื่นนำไป subscribe)

---

## 🔑 สิ่งที่ต้องเตรียม (ทำครั้งเดียว):

### 1. สร้าง Personal Access Token (PAT)
1. ไปที่: [https://github.com/settings/tokens](https://github.com/settings/tokens)
2. คลิก **Generate new token** -> **Generate new token (classic)**
3. ตั้งชื่อ Note เช่น: `TARGET_REPO_TOKEN`
4. เลือก Expiration: **No expiration**
5. ติ๊กถูกช่อง **`repo`** (Full control of private repositories)
6. เลื่อนลงล่างสุดคลิก **Generate token** แล้วคัดลอกรหัส `ghp_xxxx...` เก็บไว้

---

### 2. นำ Token ไปใส่ใน Secrets ของ `scrawny-thai-ads-auto`
1. เปิดหน้า repo: [https://github.com/scrawnysatyr/scrawny-thai-ads-auto](https://github.com/scrawnysatyr/scrawny-thai-ads-auto)
2. ไปที่ **Settings** -> เมนูด้านซ้ายเลือก **Secrets and variables** -> **Actions**
3. คลิกปุ่มสีเขียว **New repository secret**
4. กรอก:
   - **Name**: `TARGET_REPO_TOKEN`
   - **Secret**: วางรหัส token (`ghp_xxxx...`)
5. กด **Add secret**

---

## 📤 วิธี Push โค้ดชุดนี้ขึ้น `scrawny-thai-ads-auto`

เปิด Terminal / CMD ที่โฟลเดอร์นี้ แล้วรัน:

```cmd
cd /d C:\Users\com-02-0170\Desktop\ScrawnyFilterList
git init
git add .
git commit -m "feat: setup cross-repo auto adblock scanner"
git branch -M main
git remote add origin https://github.com/scrawnysatyr/scrawny-thai-ads-auto.git
git push -u origin main
```
*(ถ้าเคย git init หรือมี remote อยู่แล้ว ให้ใช้ `git remote set-url origin https://github.com/scrawnysatyr/scrawny-thai-ads-auto.git` แล้ว `git push -u origin main --force` ได้เลยครับ)*

---

## 🌐 ลิงก์ Raw สำหรับผู้ใช้งาน Adblocker (ดึงจาก Repo Rules)

ผู้ใช้สามารถนำลิงก์ Raw นี้ไปใส่ใน uBlock Origin / AdGuard / Brave Shields ได้ทันที:
```text
https://raw.githubusercontent.com/scrawnysatyr/scrawny-thai-ads-rules/main/adblock_filterlist.txt
```
เมื่อ GitHub Actions ใน `scrawny-thai-ads-auto` สแกนพบ ads ใหม่ทุก 12 ชั่วโมง จะ push ไฟล์ไปที่ `scrawny-thai-ads-rules` ให้อัตโนมัติทันทีครับ!
