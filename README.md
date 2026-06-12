# Ener Autopost

ระบบ auto-post โซเชียล (Facebook/Instagram ก่อน, TikTok/YouTube เฟส 2) สำหรับธุรกิจ Ener Scan
ใช้ n8n (cron/orchestration) + Postiz (multi-platform poster) + bridge (FastAPI) ที่อ่านข้อมูล
จาก ener-scan DB (Postgres) + Cloudflare R2 (รูปต้นฉบับ) และเรียก ener-ai API เพื่อ generate/review เนื้อหา

## Phase 1 scope
- เนื้อหา 3 แบบหมุนตามวัน: ผลสแกนจริง (ต้อง consent), "พระแบบนี้เหมาะกับใคร", ข้อมูลวัด/สถานที่บูชา
- ทุกโพสต์มี disclaimer: "ผลการสแกนเป็นการวิเคราะห์ตามระบบของเรา ไม่ใช่คำทำนาย"
- รูปลูกค้าต้อง strip EXIF ก่อนโพสต์เสมอ
- AI review ให้ confidence score -> ต่ำกว่า threshold เข้า quarantine queue (n8n) ไม่ auto-post
- FB/IG เท่านั้นในเฟส 1 (ผ่าน Postiz)

## ขั้นตอนต่อไป (นอกเหนือจาก repo นี้ — ไม่ต้องทำใน Cursor)
1. รัน migrations/ener_scan_social_consent.sql กับ DB ener_scan บน server (โดยกบ/Claude)
2. เพิ่ม checkbox consent ในหน้า free-scan ของ ener-scan (แยกโปรเจกต์/repo)
3. ตั้งค่า nginx vhost + DNS สำหรับ n8n.my-ener.uk และ postiz.my-ener.uk บน server
4. เติม logic เรียก ENER_AI_API_URL ใน bridge/app/main.py (generate caption + AI review)

## Local dev
```bash
docker compose up -d --build
```
- n8n: http://localhost:5678
- postiz: http://localhost:5000
- bridge: http://localhost:8090/health
