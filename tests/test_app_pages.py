"""Guards for the Streamlit page scripts.

Streamlit reads the source of each statement on its own. A backslash line continuation or a bare
`a if x else b` statement split over lines made the Dashboard page fail with "unexpected EOF while
parsing" on a real Streamlit, even though the file is valid Python. These checks keep the pages
free of both forms."""
import ast
import io
import pathlib
import tokenize
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
PAGES = sorted(p for p in (ROOT / "app").rglob("*.py"))


class PageStyleTests(unittest.TestCase):
    def test_pages_found(self):
        self.assertTrue(any(p.name == "dashboard.py" for p in PAGES))

    def test_no_backslash_continuations(self):
        for path in PAGES:
            src = path.read_text(encoding="utf-8")
            for tok in tokenize.generate_tokens(io.StringIO(src).readline):
                if tok.type == tokenize.OP or tok.type == tokenize.NAME:
                    line = tok.line.rstrip("\n")
                    self.assertFalse(line.endswith("\\") and tok.start[0] == tok.end[0] and tok.end[1] >= len(line.rstrip("\\ ")) ,
                                     f"{path.name}:{tok.start[0]} ends with a backslash continuation")

    def test_no_bare_conditional_expression_statements(self):
        for path in PAGES:
            tree = ast.parse(path.read_text(encoding="utf-8"))
            for node in ast.walk(tree):
                if isinstance(node, ast.Expr) and isinstance(node.value, ast.IfExp):
                    self.fail(f"{path.name}:{node.lineno} is a bare 'a if x else b' statement; use if/else")


if __name__ == "__main__":
    unittest.main()
