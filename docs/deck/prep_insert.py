"""Duplicate one slide of the author's deck right after itself (room for an extra new slide),
and optionally retitle a slide while keeping its formatting.
Usage: python3 prep_insert.py <in.pptx> <out.pptx> <slide no. to duplicate> [<slide no.>=<new title>]"""
import sys, subprocess, tempfile, zipfile, re, os, shutil
src, out, dup = sys.argv[1], sys.argv[2], int(sys.argv[3])
SK = "/root/.claude/skills/synced/18601906-a03b-4afe-8788-a4a8425f1dde_5a3faacd-ca7b-4221-84ce-573f3891a240/pptx/scripts"
d = tempfile.mkdtemp(); zipfile.ZipFile(src).extractall(d)
pres = open(f"{d}/ppt/presentation.xml", encoding="utf8").read()
rels = open(f"{d}/ppt/_rels/presentation.xml.rels", encoding="utf8").read()
rids = re.findall(r'<p:sldId [^>]*r:id="(rId\d+)"', pres)
target = re.search(rf'Id="{rids[dup-1]}"[^>]*Target="slides/(slide\d+\.xml)"', rels) or re.search(rf'Target="slides/(slide\d+\.xml)"[^>]*Id="{rids[dup-1]}"', rels)
name = target.group(1)
subprocess.run(["python3", f"{SK}/add_slide.py", d, name, "--after", name], check=True)
tmp = out + ".tmp.pptx"
if os.path.exists(tmp): os.remove(tmp)
subprocess.run(f'cd "{d}" && zip -qXrDy "{os.path.abspath(tmp)}" .', shell=True, check=True)
from pptx import Presentation
p = Presentation(tmp)
for arg in sys.argv[4:]:
    no, title = arg.split("=", 1)
    sl = p.slides[int(no) - 1]
    t = sl.shapes.title or next(sh for sh in sl.placeholders if sh.has_text_frame and sh.text_frame.text.strip())
    runs = [r for para in t.text_frame.paragraphs for r in para.runs]
    runs[0].text = title
    for r in runs[1:]: r.text = ""
p.save(out); os.remove(tmp); shutil.rmtree(d)
print("duplicated", name, "->", out)
