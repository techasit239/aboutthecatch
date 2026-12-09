# About the Catch — เว็บไซต์

ทุกเรื่องมีจุดที่ต้องดู · เว็บ static ของ RBTD (Read Between the Data) และวิบัติในใจฉัน

## โครงสร้าง
- `content/data/*.md` บทความ RBTD · `content/nvn/*.md` บทความวิบัติในใจฉัน (ส่วนหัวไฟล์มี title, slug, section, ep, date, dek, refs)
- `src/site.css` หน้าตาเว็บ · `src/thought.js` จุดแสงที่วิ่งตามการเลื่อนจอ
- `build.py` แปลงทุกอย่างเป็นเว็บในโฟลเดอร์ `site/` (ฟอนต์อยู่ใน `site/assets/fonts/`)

## ทดลองในเครื่อง
```
pip install -r requirements.txt
python3 build.py
python3 -m http.server -d site
```

## Cloudflare (Workers + static assets)
- โปรเจกต์ถูกสร้างเป็น Worker · `wrangler.jsonc` บอกให้เสิร์ฟโฟลเดอร์ `site/`
- `wrangler.jsonc` สั่งรัน `python3 build.py` ก่อน deploy ทุกครั้ง (Cloudflare ติดตั้ง requirements.txt ให้เอง) ไม่ต้องตั้ง Build command ในแดชบอร์ด
- Deploy command: `npx wrangler deploy`
- ตัวแปร (ไม่บังคับ): `SITE_URL=https://aboutthecatch.com` · `NEWSLETTER_URL=` (ลิงก์ฟอร์มจดหมายข่าว)

## ขั้นตอนเพิ่มบทความ
Claude เปิด branch ใหม่ + pull request → Cloudflare สร้างลิงก์พรีวิวให้อัตโนมัติ → เจ้าของตรวจแล้วกด Merge → เว็บจริงอัปเดตเอง
