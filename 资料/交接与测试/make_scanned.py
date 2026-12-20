"""把矢量 PDF 转成「纯图像扫描件」PDF（无文本层），用于验证应用的 OCR 链路。

用法: python make_scanned.py <src.pdf> <dst.pdf> [dpi]
"""
import sys
import io

import pypdfium2 as pdfium
from PIL import Image
from reportlab.pdfgen import canvas


def main():
    src = sys.argv[1]
    dst = sys.argv[2]
    dpi = int(sys.argv[3]) if len(sys.argv) > 3 else 150

    pdf = pdfium.PdfDocument(src)
    n = len(pdf)
    c = canvas.Canvas(dst)
    for i in range(n):
        page = pdf[i]
        w_pt, h_pt = page.get_size()
        bitmap = page.render(scale=dpi / 72.0)
        img = bitmap.to_pil().convert("L")
        buf = io.BytesIO()
        img.save(buf, format="JPEG", quality=80)
        buf.seek(0)
        from reportlab.lib.utils import ImageReader
        c.setPageSize((w_pt, h_pt))
        c.drawImage(ImageReader(buf), 0, 0, width=w_pt, height=h_pt)
        c.showPage()
    c.save()
    print("pages=%d dpi=%d -> %s" % (n, dpi, dst))


if __name__ == "__main__":
    main()
