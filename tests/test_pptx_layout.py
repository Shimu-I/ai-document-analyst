"""PPTX slides made of loose shapes (text boxes, boxes, connector lines) must come out organised."""
import io
import unittest

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.util import Inches, Pt

from src.convert import convert


def _box(slide, text, x, y, w=1.3, h=0.8, fill=True):
    sh = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE if fill else MSO_SHAPE.RECTANGLE,
                                Inches(x), Inches(y), Inches(w), Inches(h))
    if fill:
        sh.fill.solid()
        sh.fill.fore_color.rgb = RGBColor(0xDD, 0xEE, 0xFF)
    else:
        sh.fill.background()
    sh.text_frame.text = text
    return sh


def _arrow(slide, x0, x1, y, head=True):
    c = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x0), Inches(y), Inches(x1), Inches(y))
    if head:
        ln = c.line._get_or_add_ln()
        from lxml import etree
        etree.SubElement(ln, "{http://schemas.openxmlformats.org/drawingml/2006/main}tailEnd").set("type", "triangle")
    return c


def deck() -> bytes:
    prs = Presentation()
    prs.slide_width, prs.slide_height = Inches(10), Inches(5.625)
    s = prs.slides.add_slide(prs.slide_layouts[5])
    s.shapes.title.text = "The contract"
    body = _box(s, "Intro line", 0.4, 1.4, 4.0, 2.5, fill=False)
    tf = body.text_frame
    tf.text = "Heading"
    tf.paragraphs[0].runs[0].font.bold = True
    tf.add_paragraph().text = "Point one"
    tf.add_paragraph().text = "Point two"
    _box(s, "Left diagram", 5.0, 1.0, 4.5, 0.3, fill=False)
    _box(s, "Client\nWeb", 5.0, 2.0)
    _box(s, "API\nContract", 6.9, 2.0)
    _box(s, "Service", 8.6, 2.0, w=1.0)
    _arrow(s, 6.3, 6.9, 2.4)
    _arrow(s, 8.2, 8.6, 2.4)
    _box(s, "Caption text", 5.0, 3.4, 4.5, 0.3, fill=False)
    num = s.shapes.add_textbox(Inches(9.4), Inches(5.0), Inches(0.5), Inches(0.4))
    num.text_frame.text = "7"
    buf = io.BytesIO()
    prs.save(buf)
    return buf.getvalue()


class PptxLayoutTests(unittest.TestCase):
    def setUp(self):
        self.md = convert(deck(), "d.pptx").markdown

    def test_boxes_become_a_flow(self):
        self.assertIn("**Client** (Web) → **API** (Contract) → **Service**", self.md)

    def test_label_and_caption(self):
        self.assertIn("**Left diagram**", self.md)
        self.assertIn("*Caption text*", self.md)

    def test_columns_read_left_then_right(self):
        self.assertLess(self.md.index("Heading"), self.md.index("Left diagram"))

    def test_heading_with_list(self):
        self.assertIn("**Heading**", self.md)
        self.assertIn("- Point one\n- Point two", self.md)

    def test_no_text_lost(self):
        for w in ("Client", "Web", "Contract", "Service", "Caption text", "Point two"):
            self.assertIn(w, self.md)


if __name__ == "__main__":
    unittest.main()


class SplitSlidesTests(unittest.TestCase):
    def test_split(self):
        from src.preview import split_slides
        head, parts = split_slides("intro\n\n## Slide 1: A\n\ntext a\n\n## Slide 2\n\ntext b")
        self.assertEqual(head.strip(), "intro")
        self.assertEqual(parts, [(1, "A", "text a"), (2, "", "text b")])
        self.assertEqual(split_slides("no slides")[1], [])
