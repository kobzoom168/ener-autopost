import io
from PIL import Image

def strip_exif(image_bytes: bytes) -> bytes:
    """ลบ EXIF (GPS/ข้อมูลอุปกรณ์) ออกจากรูปลูกค้าก่อนนำไปโพสต์"""
    img = Image.open(io.BytesIO(image_bytes))
    data = list(img.getdata())
    clean = Image.new(img.mode, img.size)
    clean.putdata(data)
    out = io.BytesIO()
    clean.save(out, format=img.format or "JPEG")
    return out.getvalue()
