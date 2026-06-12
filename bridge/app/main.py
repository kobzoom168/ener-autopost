from fastapi import FastAPI
from datetime import date
from .constants import DISCLAIMER_TEXT, CONTENT_TYPES
from .db import get_next_consented_scan, mark_scan_posted
from .storage import download_image
from .image_utils import strip_exif

app = FastAPI(title="Ener Autopost Bridge")

@app.get("/health")
async def health():
    return {"status": "ok"}

@app.get("/next-content")
async def next_content():
    """
    n8n เรียก endpoint นี้ตาม schedule เพื่อขอ content โพสต์ถัดไป
    หมุน content type ตามวัน: scan_result -> amulet_match -> temple_info -> ...
    """
    content_type = CONTENT_TYPES[date.today().toordinal() % len(CONTENT_TYPES)]

    if content_type == "scan_result":
        scan = await get_next_consented_scan()
        if not scan:
            # ไม่มี scan ที่ consent ค้างอยู่ -> fallback เป็น content type อื่น
            content_type = "amulet_match"
        else:
            image_bytes = await download_image(scan["storage_bucket"], scan["storage_path"])
            clean_image = strip_exif(image_bytes)
            # TODO: เรียก ENER_AI_API_URL เพื่อ generate caption จาก scan["report_payload_json"]
            # TODO: เรียก ENER_AI_API_URL อีกครั้งเพื่อ AI review + confidence score
            return {
                "content_type": "scan_result",
                "scan_result_id": scan["scan_result_id"],
                "caption": "TODO: generate caption from report_payload_json",
                "disclaimer": DISCLAIMER_TEXT,
                "score": None,
                "status": "draft",
            }

    # TODO: amulet_match / temple_info -> เรียก ENER_AI_API_URL ตามรูปแบบ content
    return {"content_type": content_type, "status": "not_implemented"}

@app.post("/mark-posted/{scan_result_id}")
async def mark_posted(scan_result_id: str):
    await mark_scan_posted(scan_result_id)
    return {"status": "ok"}
