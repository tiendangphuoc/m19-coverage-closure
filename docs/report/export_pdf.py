# Mở .docx bằng LibreOffice, cập nhật mục lục/danh sách hình/bảng, lưu lại .docx và xuất PDF.
import subprocess, sys, time, os, uno
from com.sun.star.beans import PropertyValue
src, out_docx, out_pdf = [x if x == "-" else os.path.abspath(x) for x in sys.argv[1:4]]
p = subprocess.Popen(["soffice", "--headless", "--norestore", "--accept=socket,host=localhost,port=2002;urp;"])
ctx = None
for _ in range(60):
    try:
        r = uno.getComponentContext().ServiceManager.createInstanceWithContext("com.sun.star.bridge.UnoUrlResolver", uno.getComponentContext())
        ctx = r.resolve("uno:socket,host=localhost,port=2002;urp;StarOffice.ComponentContext"); break
    except Exception: time.sleep(1)
desk = ctx.ServiceManager.createInstanceWithContext("com.sun.star.frame.Desktop", ctx)
def pv(n, v): x = PropertyValue(); x.Name = n; x.Value = v; return x
doc = desk.loadComponentFromURL("file://" + src, "_blank", 0, (pv("Hidden", True),))
for _ in range(2):
    idx = doc.getDocumentIndexes()
    for i in range(idx.getCount()): idx.getByIndex(i).update()
    doc.refresh()
print("indexes:", doc.getDocumentIndexes().getCount())
if out_docx != "-": doc.storeToURL("file://" + out_docx, (pv("FilterName", "MS Word 2007 XML"),))
doc.storeToURL("file://" + out_pdf, (pv("FilterName", "writer_pdf_Export"),))
doc.close(True)
try: desk.terminate()
except Exception: pass
p.wait(timeout=30)
