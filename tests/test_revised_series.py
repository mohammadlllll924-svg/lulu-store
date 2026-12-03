import re
import unittest
from pathlib import Path

import app


ROOT = Path(__file__).resolve().parents[1]


class RevisedSeriesTests(unittest.TestCase):
    def test_all_seed_products_are_revised_series_items_with_pending_payment(self):
        self.assertEqual(len(app.SEED_PRODUCTS), 16)
        for product in app.SEED_PRODUCTS:
            self.assertTrue(
                "السلسلة المنقّحة 2026" in product["short_description"]
                or "منتج جديد قيد التجهيز" in product["short_description"]
            )
            self.assertTrue(product["download_url"].endswith(".pdf"))
            self.assertIn(product["game_type"], app.GAME_TYPE_KEYS)
            self.assertEqual(product["payment_url"], "")

    def test_all_private_pdfs_exist_and_are_valid(self):
        private_dir = ROOT / "private_downloads"
        ready_files = {
            "lulu-colors-letters-ar-tr.pdf",
            "lulu-adventures-coloring-pages.pdf",
            "lulu-preschool-worksheets.pdf",
            "lulu-trilingual-flashcards.pdf",
            "lulu-brave-little-bear.pdf",
            "lulu-numbers-ar-tr.pdf",
            "lulu-colors-shapes-ar-tr.pdf",
            "lulu-animals-ar-tr.pdf",
            "lulu-smart-numbers-ar.pdf",
            "lulu-smart-letters-words-ar.pdf",
            "lulu-smart-feelings-ar.pdf",
            "lulu-smart-nature-ar.pdf",
        }
        for product in app.SEED_PRODUCTS:
            pdf = private_dir / product["download_url"]
            if product["download_url"] in ready_files:
                self.assertTrue(pdf.is_file(), pdf)
                self.assertGreater(pdf.stat().st_size, 1024)
                self.assertEqual(pdf.read_bytes()[:5], b"%PDF-")
            else:
                self.assertFalse(pdf.exists(), pdf)

    def test_article_series_index_links_to_four_new_pages(self):
        index = (ROOT / "static/articles/index.html").read_text()
        links = re.findall(r'href="(series-[^"]+\.html)"', index)
        self.assertEqual(len(links), 4)
        for link in links:
            article = ROOT / "static/articles" / link
            self.assertTrue(article.is_file(), article)
            content = article.read_text()
            self.assertIn('dir="rtl"', content)
            self.assertIn("رحلة لولو مع الكتاب", content)
            self.assertIn("styles.css", content)


if __name__ == "__main__":
    unittest.main()
