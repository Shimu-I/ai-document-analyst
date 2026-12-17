"""Page range, choosing sections to save, the no-pictures variant, and the side-by-side check."""
import io
import unittest

from src import compare, sections, service
from src.convert import convert
from src.convert.base import ConversionError



def pdf_bytes(texts: list[str]) -> bytes:
    """A small PDF written by hand: one text line per page."""
    objs, kids = [], []
    n = 3
    for t in texts:
        kids.append(f"{n} 0 R")
        content = f"BT /F1 14 Tf 72 720 Td ({t}) Tj ET"
        objs.append(f"{n} 0 obj << /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Contents {n + 1} 0 R "
                    f"/Resources << /Font << /F1 << /Type /Font /Subtype /Type1 /BaseFont /Helvetica >> >> >> >> endobj")
        objs.append(f"{n + 1} 0 obj << /Length {len(content)} >> stream\n{content}\nendstream endobj")
        n += 2
    head = ["1 0 obj << /Type /Catalog /Pages 2 0 R >> endobj",
            f"2 0 obj << /Type /Pages /Kids [{' '.join(kids)}] /Count {len(texts)} >> endobj"]
    out, offs = "%PDF-1.4\n", []
    for o in head + objs:
        offs.append(len(out.encode()))
        out += o + "\n"
    xref = len(out.encode())
    out += f"xref\n0 {len(offs) + 1}\n0000000000 65535 f \n" + "".join(f"{o:010d} 00000 n \n" for o in offs)
    out += f"trailer << /Size {len(offs) + 1} /Root 1 0 R >>\nstartxref\n{xref}\n%%EOF\n"
    return out.encode()


def deck(n=5, with_picture=False) -> bytes:
    from pptx import Presentation
    from pptx.util import Inches
    prs = Presentation()
    for i in range(1, n + 1):
        s = prs.slides.add_slide(prs.slide_layouts[5])
        s.shapes.title.text = f"Topic {i}"
        if with_picture and i == 1:
            from PIL import Image
            b = io.BytesIO()
            Image.new("RGB", (600, 400), "green").save(b, "PNG")
            s.shapes.add_picture(io.BytesIO(b.getvalue()), Inches(1), Inches(2), width=Inches(3))
    b = io.BytesIO()
    prs.save(b)
    return b.getvalue()


class PageRangeTests(unittest.TestCase):
    def test_parse(self):
        self.assertEqual(service.parse_pages("3-10"), (3, 10))
        self.assertEqual(service.parse_pages("5"), (5, 5))
        self.assertIsNone(service.parse_pages("  "))
        for bad in ("a-b", "3-", "-4", "1-2-3"):
            with self.assertRaises(service.ServiceError):
                service.parse_pages(bad)

    def test_pdf_only_chosen_pages(self):
        data = pdf_bytes(["Alpha one", "Beta two", "Gamma three", "Delta four"])
        out = convert(data, "p.pdf", pages=(2, 3)).markdown
        self.assertIn("Beta", out)
        self.assertIn("Gamma", out)
        self.assertNotIn("Alpha", out)
        self.assertNotIn("Delta", out)

    def test_pptx_only_chosen_slides(self):
        out = convert(deck(5), "d.pptx", pages=(2, 3)).markdown
        self.assertIn("Topic 2", out)
        self.assertIn("Topic 3", out)
        self.assertNotIn("Topic 1", out)
        self.assertNotIn("Topic 4", out)

    def test_bad_range_and_note(self):
        with self.assertRaises(ConversionError):
            convert(b"x", "a.txt", pages=(0, 2))
        r = service.process(b"hello world", "a.txt", pages=(1, 2))
        self.assertIsNone(r["page_range"])
        self.assertTrue(any("PDF and PowerPoint" in w for w in r["warnings"]))
        r = service.process(deck(5), "d.pptx", pages=(2, 3))
        self.assertEqual(r["page_range"], [2, 3])
        self.assertTrue(any("only pages 2 to 3 of 5" in w for w in r["warnings"]))


class SectionTests(unittest.TestCase):
    MD = "# Paper\n\nabstract text\n\n## 1 Intro\n\nintro\n\n## 2 Method\n\n### 2.1 Data\n\ndata\n\n## References\n\n[1] a\n"

    def test_split_and_defaults(self):
        secs = sections.split_sections(self.MD)
        self.assertEqual([s.title for s in secs], ["Paper", "1 Intro", "2 Method", "References"])
        self.assertEqual([s.default_on for s in secs], [True, True, True, False])
        self.assertIn("### 2.1 Data", secs[2].text)               # deeper headings stay inside their section

    def test_bibliography_variants_start_off(self):
        for t in ("References", "7. References", "Bibliography", "Works Cited", "REFERENCE"):
            md = f"## A\n\nx\n\n## {t}\n\ny\n"
            self.assertFalse(sections.split_sections(md)[1].default_on, t)
        self.assertTrue(sections.split_sections("## A\n\nx\n\n## Referencing tools\n\ny\n")[1].default_on)   # only a real references title

    def test_join_keeps_only_chosen(self):
        secs = sections.split_sections(self.MD)
        out = sections.join(secs, {1, 2})
        self.assertIn("intro", out)
        self.assertIn("data", out)
        self.assertNotIn("[1] a", out)
        self.assertNotIn("abstract", out)

    def test_no_headings_is_one_section_and_fences_are_ignored(self):
        self.assertEqual(len(sections.split_sections("just text\n\nmore")), 1)
        md = "## A\n\n```\n# not a heading\n## nor this\n```\n\n## B\n\nx\n"
        self.assertEqual([s.title for s in sections.split_sections(md)], ["A", "B"])

    def test_preface_before_first_heading(self):
        secs = sections.split_sections("intro line\n\n## A\n\nx\n\n## B\n\ny\n")
        self.assertEqual(secs[0].title, "Start of the document")


class PageListTests(unittest.TestCase):
    def test_parse(self):
        self.assertEqual(sections.parse_page_list("1-3, 5; 8-9", list(range(1, 11))), [1, 2, 3, 5, 8, 9])
        self.assertEqual(sections.parse_page_list("2\u20134", [1, 2, 3, 4]), [2, 3, 4])
        self.assertEqual(sections.parse_page_list("3-99", [1, 2, 3, 4]), [3, 4])       # numbers outside the file are ignored

    def test_errors(self):
        for bad in ("a", "5-", "3-1", "", "99"):
            with self.assertRaises(ValueError):
                sections.parse_page_list(bad, [1, 2, 3])

    def test_compress(self):
        self.assertEqual(sections.compress([1, 2, 3, 5, 8, 9]), "1-3, 5, 8-9")
        self.assertEqual(sections.compress([4]), "4")

    def test_references_part_is_found(self):
        parts = ["## Intro\n\ntext", "## 5 Results\n\nx", "## References\n\n[1] a", "[2] b"]
        self.assertEqual(sections.first_reference_part(parts), 2)
        self.assertIsNone(sections.first_reference_part(["## Intro", "text mentioning references"]))
        self.assertTrue(sections.references_start_page(["a", "## References\n\n[1]"]))
        self.assertFalse(sections.references_start_page(["a", "end of text\n\n## References\n\n[1]"]))

    def test_pages_of_a_deck_line_up_with_the_markdown(self):
        data = deck(4)
        units = compare.original_units(data, "d.pptx")
        texts = compare.align(convert(data, "d.pptx").markdown, units)
        self.assertEqual(len(texts), 4)
        self.assertIn("Topic 3", texts[2])
        self.assertNotIn("Topic 3", texts[1])


class NoPicturesTests(unittest.TestCase):
    def test_strip_keeps_description_and_text(self):
        r = service.process(deck(2, with_picture=True), "d.pptx", assets=True)
        self.assertIn("![Picture", r["markdown"])
        out = sections.strip_pictures(r["markdown"])
        self.assertNotIn("![Picture", out)
        self.assertIn("Picture description", out)
        self.assertIn("Topic 1", out)

    def test_description_stays_when_images_are_off(self):
        md = service.process(deck(2, with_picture=True), "d.pptx", assets=False)["markdown"]
        self.assertNotIn("![Picture", md)
        self.assertIn("Picture (not saved) description", md)

    def test_assets_used(self):
        self.assertEqual(sections.assets_used("see assets/a.png", {"a.png": b"1", "b.png": b"2"}), {"a.png": b"1"})


class CompareTests(unittest.TestCase):
    def test_matching_deck_is_complete(self):
        data = deck(4)
        rep = compare.compare(data, "d.pptx", convert(data, "d.pptx").markdown)
        self.assertEqual(rep.coverage, 1.0)
        self.assertEqual(len(rep.units), 4)
        self.assertEqual(rep.missing, [])

    def test_lost_text_is_found_and_marked(self):
        data = deck(3)
        md = convert(data, "d.pptx").markdown.replace("Topic 2", "")
        rep = compare.compare(data, "d.pptx", md)
        self.assertLess(rep.coverage, 1.0)
        self.assertIn("topic", [w for w, _ in rep.missing])
        weak = [u for u in rep.units if u.coverage < 1.0]
        self.assertEqual([u.label for u in weak], ["Slide 2"])
        self.assertIn('<mark class="miss">Topic</mark>', weak[0].original_html)

    def test_changed_and_added_words_are_marked_in_markdown(self):
        data = deck(2)
        md = convert(data, "d.pptx").markdown.replace("Topic 1", "Topic 1 invented")
        rep = compare.compare(data, "d.pptx", md)
        self.assertIn("invented", [w for w, _ in rep.added])
        self.assertIn('<mark class="add">invented</mark>', rep.units[0].markdown_html)

    def test_converter_own_lines_are_not_differences(self):
        data = deck(2, with_picture=True)
        rep = compare.compare(data, "d.pptx", convert(data, "d.pptx", assets=True).markdown)
        self.assertEqual(rep.added, [])

    def test_pdf_pages_follow_reading_order(self):
        data = pdf_bytes(["Alpha one", "Beta two", "Gamma three"])
        md = convert(data, "p.pdf").markdown
        rep = compare.compare(data, "p.pdf", md)
        self.assertEqual([u.label for u in rep.units], ["Page 1", "Page 2", "Page 3"])
        self.assertEqual(rep.coverage, 1.0)
        self.assertIn("Beta", rep.units[1].markdown_html)
        self.assertNotIn("Beta", rep.units[0].markdown_html)

    def test_repeated_words_do_not_pull_a_page_away(self):
        data = pdf_bytes(["Scrum master", "Sprint planning", "Scrum master", "Sprint planning review"])
        rep = compare.compare(data, "p.pdf", convert(data, "p.pdf").markdown)
        self.assertEqual([round(u.coverage, 2) for u in rep.units], [1.0, 1.0, 1.0, 1.0])
        self.assertTrue(all(u.markdown_html.strip() for u in rep.units))

    def test_page_range_limits_the_original_too(self):
        data = pdf_bytes(["Alpha one", "Beta two", "Gamma three"])
        md = convert(data, "p.pdf", pages=(2, 2)).markdown
        rep = compare.compare(data, "p.pdf", md, (2, 2))
        self.assertEqual(rep.coverage, 1.0)
        self.assertEqual(len(rep.units), 1)

    def test_words_split_by_the_extractor_are_not_lost_words(self):
        from collections import Counter
        o, m = compare._reconcile(Counter({"remain": 1, "ing": 1, "x": 1}), Counter({"remaining": 1, "x": 1}))
        self.assertEqual(compare._diff(o, m), Counter())
        self.assertEqual(compare._diff(m, o), Counter())

    def test_total_counts_the_original_words(self):
        data = pdf_bytes(["Alpha one", "Beta two"])
        self.assertEqual(compare.compare(data, "p.pdf", convert(data, "p.pdf").markdown).total, 4)

    def test_original_as_pdf(self):
        pdf = pdf_bytes(["Alpha"])
        self.assertEqual(compare.as_pdf(pdf, "a.pdf"), pdf)
        self.assertIsNone(compare.as_pdf(b"x", "a.csv"))
        self.assertEqual(compare.pdf_page_count(pdf), 1)

    def test_supported_and_page_picture(self):
        self.assertTrue(compare.supported("a.PDF"))
        self.assertFalse(compare.supported("a.json"))
        png = compare.pdf_page_png(pdf_bytes(["Alpha"]), 1)
        self.assertTrue(png is None or png[:4] == b"\x89PNG")

    def test_soft_line_break_does_not_glue_words(self):
        from pptx import Presentation
        from pptx.util import Inches
        prs = Presentation()
        s = prs.slides.add_slide(prs.slide_layouts[6])
        tb = s.shapes.add_textbox(Inches(1), Inches(1), Inches(4), Inches(1))
        tb.text_frame.text = "Product\x0bSprint"
        b = io.BytesIO()
        prs.save(b)
        md = convert(b.getvalue(), "d.pptx").markdown
        self.assertIn("Product Sprint", md)


if __name__ == "__main__":
    unittest.main()
