#!/usr/bin/env python3
"""
Partner Product Feed Normalizer Tool
Python 3 Standard Library only: csv, json, sqlite3, pathlib, logging
"""

import csv
import json
import sqlite3
from pathlib import Path
import logging

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("FeedNormalizer")

class FeedNormalizer:
    def __init__(self, db_path: str = "catalog.db"):
        self.db_path = Path(db_path)
        self.init_db()

    def init_db(self):
        """Initialize SQLite database schema for products."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS products (
                sku TEXT PRIMARY KEY,
                title TEXT NOT NULL,
                price REAL NOT NULL,
                currency TEXT NOT NULL,
                category TEXT,
                in_stock INTEGER
            )
        """)
        conn.commit()
        conn.close()

    def normalize_price(self, raw_price) -> float:
        """Clean and convert price to float."""
        if isinstance(raw_price, (int, float)):
            return float(raw_price)
        if not raw_price:
            return 0.0
        cleaned = "".join(c for c in str(raw_price) if c.isdigit() or c == ".")
        try:
            return float(cleaned)
        except ValueError:
            return 0.0

    def normalize_product(self, raw: dict) -> dict:
        """Normalize product fields."""
        sku = str(raw.get("sku", "")).strip().upper()
        title = str(raw.get("title", "")).strip().title()
        price = self.normalize_price(raw.get("price", 0))
        currency = str(raw.get("currency", "USD")).strip().upper()
        category = str(raw.get("category", "General")).strip().title()
        in_stock = 1 if str(raw.get("in_stock", True)).lower() in ("true", "1", "yes") else 0

        return {
            "sku": sku,
            "title": title,
            "price": price,
            "currency": currency,
            "category": category,
            "in_stock": in_stock
        }

    def process_feed(self, raw_items: list) -> dict:
        """Deduplicate and upsert products into SQLite database."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        processed = 0
        upserted = 0
        errors = 0

        for item in raw_items:
            try:
                prod = self.normalize_product(item)
                if not prod["sku"] or not prod["title"]:
                    errors += 1
                    continue

                cursor.execute("""
                    INSERT INTO products (sku, title, price, currency, category, in_stock)
                    VALUES (?, ?, ?, ?, ?, ?)
                    ON CONFLICT(sku) DO UPDATE SET
                        title=excluded.title,
                        price=excluded.price,
                        currency=excluded.currency,
                        category=excluded.category,
                        in_stock=excluded.in_stock
                """, (prod["sku"], prod["title"], prod["price"], prod["currency"], prod["category"], prod["in_stock"]))

                upserted += 1
                processed += 1
            except Exception as e:
                logger.error(f"Error processing item {item}: {e}")
                errors += 1

        conn.commit()
        conn.close()

        return {
            "processed": processed,
            "upserted": upserted,
            "errors": errors
        }

if __name__ == "__main__":
    print("FeedNormalizer loaded successfully.")
