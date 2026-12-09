import unittest
import os
from feed_normalizer import FeedNormalizer

class TestFeedNormalizer(unittest.TestCase):
    def setUp(self):
        self.test_db = "test_catalog.db"
        if os.path.exists(self.test_db):
            os.remove(self.test_db)
        self.normalizer = FeedNormalizer(db_path=self.test_db)

    def tearDown(self):
        if os.path.exists(self.test_db):
            os.remove(self.test_db)

    def test_price_normalization(self):
        self.assertEqual(self.normalizer.normalize_price("$1,299.99"), 1299.99)
        self.assertEqual(self.normalizer.normalize_price("49.50 USD"), 49.50)
        self.assertEqual(self.normalizer.normalize_price(100), 100.0)

    def test_product_normalization(self):
        raw = {
            "sku": " sku-101 ",
            "title": "  wireless mouse  ",
            "price": "$29.99",
            "currency": "usd",
            "category": " electronics ",
            "in_stock": "true"
        }
        norm = self.normalizer.normalize_product(raw)
        self.assertEqual(norm["sku"], "SKU-101")
        self.assertEqual(norm["title"], "Wireless Mouse")
        self.assertEqual(norm["price"], 29.99)
        self.assertEqual(norm["currency"], "USD")
        self.assertEqual(norm["category"], "Electronics")
        self.assertEqual(norm["in_stock"], 1)

    def test_feed_upsert_and_deduplication(self):
        items = [
            {"sku": "A1", "title": "Widget 1", "price": "10.00"},
            {"sku": "A1", "title": "Widget 1 Updated", "price": "12.00"}, # upsert test
            {"sku": "A2", "title": "Widget 2", "price": "20.00"}
        ]
        result = self.normalizer.process_feed(items)
        self.assertEqual(result["upserted"], 3)

if __name__ == "__main__":
    unittest.main()
