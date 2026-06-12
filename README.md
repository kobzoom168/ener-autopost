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

## หมายเหตุ: Postiz + Temporal (สำคัญตอน deploy ครั้งแรก)
Postiz backend ใหม่ต้องต่อ Temporal ตั้งแต่ startup (ไม่งั้น `/api/*` ทั้งหมดจะ 502)
- ใช้ Temporal แบบ minimal (`temporal` + `temporal-postgresql`, ไม่มี Elasticsearch/UI/admin-tools)
- ต้องมีไฟล์ `dynamicconfig/development-sql.yaml` mount เข้า `/etc/temporal/config/dynamicconfig`
  (path ที่ `DYNAMIC_CONFIG_FILE_PATH` อ้างถึงไม่มีในอิมเมจ ถ้าไม่ mount เข้าไป Temporal จะไม่ขึ้น healthy)
- Temporal auto-setup จะลงทะเบียน custom search attribute ชื่อ `CustomStringField`/`CustomTextField`
  (type Text) มาเป็น default 2 ตัว ส่วน Postiz ต้องการเพิ่มอีก 2 ตัว (`organizationId`, `postId`, type Text)
  แต่ SQL visibility store จำกัด custom search attribute type Text ไว้แค่ 3 ตัว — ถ้าครบ deploy ใหม่แล้ว
  Postiz backend ค้างที่ error `Unable to create search attributes: cannot have more than 3 search
  attribute of type Text` (ไม่ขึ้น port 3000, nginx ภายใน container ตอบ 502) ให้รัน:
  ```bash
  docker compose exec temporal temporal operator search-attribute remove --address temporal:7233 --name CustomStringField --yes
  docker compose exec temporal temporal operator search-attribute remove --address temporal:7233 --name CustomTextField --yes
  docker compose restart postiz
  ```
