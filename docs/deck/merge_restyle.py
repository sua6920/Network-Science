"""Put the restyled slides 16–26 (build_restyle.js output) into the author's edited deck.
Author's slides 1–15 and appendices 27–29 stay exactly as they are; speaker notes stay the author's.
Usage: python3 merge_restyle.py <author deck> <restyle_raw.pptx> <out.pptx>"""
import copy, io, sys
from pptx import Presentation
from pptx.oxml.ns import qn

src_path, new_path, out_path = sys.argv[1:4]
deck, new = Presentation(src_path), Presentation(new_path)
R_ATTRS = [qn("r:embed"), qn("r:link"), qn("r:id")]
SHAPE_TAGS = {qn("p:sp"), qn("p:pic"), qn("p:grpSp"), qn("p:cxnSp"), qn("p:graphicFrame")}
FIRST = 16  # deck slide number that the first restyled slide replaces

def replace_shapes(s_slide, d_slide):
    d_tree = d_slide.shapes._spTree
    for el in [e for e in d_tree if e.tag in SHAPE_TAGS]:
        d_tree.remove(el)
    for shp in s_slide.shapes:
        el = copy.deepcopy(shp._element)
        for node in el.iter():
            for a in R_ATTRS:
                rid = node.get(a)
                if rid and rid in s_slide.part.rels:
                    rel = s_slide.part.rels[rid]
                    if not rel.reltype.endswith("/image"):
                        raise SystemExit(f"unsupported rel {rel.reltype}")
                    _, nid = d_slide.part.get_or_add_image_part(io.BytesIO(rel.target_part.blob))
                    node.set(a, nid)
        d_tree.append(el)

for k, s in enumerate(new.slides):
    replace_shapes(s, deck.slides[FIRST - 1 + k])
deck.save(out_path)
print("replaced slides", FIRST, "to", FIRST + len(new.slides) - 1, "->", out_path)
