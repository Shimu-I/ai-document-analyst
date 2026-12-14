"""Pictures in decks: icons are skipped, repeated pictures reused, noise dropped, diagrams described."""
import io
import unittest

from PIL import Image, ImageDraw

from src import service
from src.convert import convert
from src.convert.assets import describe_picture, is_icon
from src.convert.picture_ocr import clean_words


def png(size, colour="white", boxes=()):
    im = Image.new("RGB", size, colour)
    d = ImageDraw.Draw(im)
    for xy, c in boxes:
        d.rectangle(xy, fill=c)
    b = io.BytesIO()
    im.save(b, "PNG")
    return b.getvalue()


def deck(*pics) -> bytes:
    from pptx import Presentation
    from pptx.util import Inches
    prs = Presentation()
    s = prs.slides.add_slide(prs.slide_layouts[5])
    s.shapes.title.text = "Sprint flow"
    for i, data in enumerate(pics):
        s.shapes.add_picture(io.BytesIO(data), Inches(0.5 + i), Inches(2), width=Inches(1.2))
    b = io.BytesIO()
    prs.save(b)
    return b.getvalue()


class IconAndDescriptionTests(unittest.TestCase):
    def test_is_icon(self):
        self.assertTrue(is_icon(png((256, 256))))
        self.assertFalse(is_icon(png((600, 300))))
        self.assertFalse(is_icon(b"not a picture"))

    def test_description_names_kind_size_colour(self):
        d = describe_picture(png((600, 300), "white", [((10, 10, 300, 200), "teal")]), "slide 3", "")
        self.assertIn("flat colours", d)
        self.assertIn("600×300 px", d)
        self.assertIn("slide 3", d)
        self.assertIn("Author's description: Team board", describe_picture(png((600, 300)), "", "Team board"))

    def test_icons_many_do_not_use_up_the_limits(self):
        icons = [png((256, 256), c) for c in ("red", "green", "blue")] * 40       # 120 icons
        out = convert(deck(png((600, 400), "white", [((50, 50, 500, 300), "blue")]), *icons), "d.pptx", assets=True)
        self.assertEqual(out.figures, 1)
        self.assertTrue(any("120 small icon" in w for w in out.warnings))
        self.assertFalse(any("unsupported format or limit" in w for w in out.warnings))

    def test_same_picture_is_saved_once(self):
        big = png((600, 400), "white", [((50, 50, 500, 300), "green")])
        out = convert(deck(big, big, big), "d.pptx", assets=True)
        self.assertEqual(out.figures, 1)
        self.assertEqual(out.markdown.count("(assets/d_s1_img1.png)"), 3)


class OcrNoiseTests(unittest.TestCase):
    def w(self, text, conf):
        return {"text": text, "conf": conf}

    def test_stray_fragments_are_dropped(self):
        words = [self.w("Sprint", 95), self.w("Backlog", 92), self.w("Q", 90), self.w("ee", 60),
                 self.w("=f!", 70), self.w("টিটি", 50), self.w("Done", 90)]
        self.assertEqual([x["text"] for x in clean_words(words)], ["Sprint", "Backlog", "Done"])

    def test_confident_bengali_in_a_bengali_picture_is_kept(self):
        words = [self.w("স্ক্রাম", 88), self.w("মাস্টার", 90), self.w("Scrum", 95)]
        self.assertEqual(len(clean_words(words)), 3)


class FileNameTests(unittest.TestCase):
    def test_output_name_keeps_the_original_and_adds_suffix(self):
        self.assertEqual(service.md_filename("Scrum, Kanban & Scrumban.pptx"),
                         "Scrum, Kanban & Scrumban-readme-format.md")


if __name__ == "__main__":
    unittest.main()
