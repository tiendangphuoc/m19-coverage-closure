"""Kiểm tra bản có lỗi cấy: bỏ mọi khối `ifdef BUG_n` (giữ nhánh `else`) phải ra đúng RTL gốc upstream/.
Dùng: python duts/uart_oss/strip_bugs.py  (in OK nếu trùng từng byte)"""
import os, re, sys
D = os.path.dirname(os.path.abspath(__file__))


def strip(text):
    out, stack = [], []          # stack: phần tử True nếu dòng hiện tại thuộc nhánh giữ lại
    for line in text.splitlines(keepends=True):
        s = line.strip()
        m = re.match(r"`(ifdef|ifndef|elsif)\s+(\S+)", s)
        if m and m.group(2).startswith("BUG_"):
            if m.group(1) == "ifdef": stack.append(False)
            else: stack[-1] = False
            continue
        if s == "`else" and stack: stack[-1] = True; continue
        if s == "`endif" and stack: stack.pop(); continue
        if all(stack): out.append(line)
    return "".join(out)


import glob
FILES = sorted(os.path.basename(p) for p in glob.glob(os.path.join(D, 'upstream', '*')) if not p.endswith('.txt'))
ok = True
for f in FILES:
    a = strip(open(os.path.join(D, f)).read()); b = open(os.path.join(D, "upstream", f)).read()
    print(f, "OK" if a == b else "KHÁC"); ok &= a == b
sys.exit(0 if ok else 1)
