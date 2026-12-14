"""Copy the author's own hand-made slides (neural-net intro, v1 setup, network definition)
from their edited deck into the generated deck, keeping their shapes and images as they are."""
import copy, io, sys
from pptx import Presentation
from pptx.oxml.ns import qn

src_path, dst_path, out_path = sys.argv[1:4]
src, dst = Presentation(src_path), Presentation(dst_path)
R_ATTRS = [qn("r:embed"), qn("r:link"), qn("r:id")]
SHAPE_TAGS = {qn("p:sp"), qn("p:pic"), qn("p:grpSp"), qn("p:cxnSp"), qn("p:graphicFrame")}

def copy_shapes(s_slide, d_slide, skip=(), replace=True):
    d_tree = d_slide.shapes._spTree
    if replace:
        for el in [e for e in d_tree if e.tag in SHAPE_TAGS]:
            d_tree.remove(el)
    for shp in s_slide.shapes:
        if shp.name in skip:
            continue
        el = copy.deepcopy(shp._element)
        for node in el.iter():
            for a in R_ATTRS:
                rid = node.get(a)
                if rid and rid in s_slide.part.rels:
                    rel = s_slide.part.rels[rid]
                    if rel.reltype.endswith("/image"):
                        _, new = d_slide.part.get_or_add_image_part(io.BytesIO(rel.target_part.blob))
                        node.set(a, new)
                    else:
                        raise SystemExit(f"unsupported rel {rel.reltype}")
        d_tree.append(el)

# new deck slide no. <- author's slide no.
for d_no, s_no in [(3, 3), (4, 4), (5, 5), (6, 6)]:
    copy_shapes(src.slides[s_no - 1], dst.slides[d_no - 1])
# network definition: keep the generated title and right-hand content, add the author's figure and numbering
copy_shapes(src.slides[10], dst.slides[7], skip={"제목 1", "TextBox 17"}, replace=False)
dst.save(out_path)
print("saved", out_path)
