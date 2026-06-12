-- รันกับ DB "ener_scan" (โปรเจกต์ ener-scan แยกต่างหาก, host.docker.internal:5432)
-- เพิ่ม column สำหรับ consent โพสต์โซเชียล + flag ว่าโพสต์ไปแล้วหรือยัง
ALTER TABLE scan_results_v2 ADD COLUMN IF NOT EXISTS social_post_consent boolean NOT NULL DEFAULT false;
ALTER TABLE scan_results_v2 ADD COLUMN IF NOT EXISTS social_posted_at timestamptz;

-- สร้าง read-only role ให้ bridge service ของ ener-autopost ใช้เชื่อมต่อ
-- (เปลี่ยน password ก่อนรันจริง)
CREATE ROLE autopost_reader WITH LOGIN PASSWORD 'changeme';
GRANT CONNECT ON DATABASE ener_scan TO autopost_reader;
GRANT USAGE ON SCHEMA public TO autopost_reader;
GRANT SELECT ON scan_results_v2, scan_jobs, scan_uploads, app_users TO autopost_reader;
GRANT UPDATE (social_posted_at) ON scan_results_v2 TO autopost_reader;
