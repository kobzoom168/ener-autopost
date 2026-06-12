import os
import asyncpg

PG_CONFIG = dict(
    host=os.environ["ENER_SCAN_PG_HOST"],
    port=int(os.environ["ENER_SCAN_PG_PORT"]),
    database=os.environ["ENER_SCAN_PG_DB"],
    user=os.environ["ENER_SCAN_PG_USER"],
    password=os.environ["ENER_SCAN_PG_PASSWORD"],
)

async def get_next_consented_scan():
    """
    ดึง scan ล่าสุดที่ลูกค้า consent ให้นำไปโพสต์ และยังไม่เคยถูกโพสต์
    NOTE: ต้องมีคอลัมน์ social_post_consent / social_posted_at บน scan_results_v2
    (ดู migrations/ener_scan_social_consent.sql — ต้องรันกับ DB ener-scan ก่อนใช้งานจริง)
    """
    conn = await asyncpg.connect(**PG_CONFIG)
    try:
        row = await conn.fetchrow(
            """
            SELECT
                sr.id AS scan_result_id,
                sr.report_payload_json,
                sr.quality_tier,
                sr.created_at,
                su.storage_bucket,
                su.storage_path
            FROM scan_results_v2 sr
            JOIN scan_jobs sj ON sj.result_id = sr.id
            JOIN scan_uploads su ON su.id = sj.upload_id
            WHERE sr.social_post_consent = true
              AND sr.social_posted_at IS NULL
            ORDER BY sr.created_at DESC
            LIMIT 1
            """
        )
        return dict(row) if row else None
    finally:
        await conn.close()

async def mark_scan_posted(scan_result_id: str):
    conn = await asyncpg.connect(**PG_CONFIG)
    try:
        await conn.execute(
            "UPDATE scan_results_v2 SET social_posted_at = now() WHERE id = $1",
            scan_result_id,
        )
    finally:
        await conn.close()
