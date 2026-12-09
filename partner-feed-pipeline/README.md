# Partner Product Feed Normalizer

A production-ready Python automation package designed to ingest, clean, normalize, and store supplier and partner product feeds (JSON/CSV) into a local SQLite database with robust SKU deduplication and currency normalization.

---

## Features
1. **Multi-Format Ingestion:** Supports both JSON and CSV partner product feeds.
2. **Price & Currency Normalization:** Cleans price strings, standardizes currencies, and formats prices consistently.
3. **SKU Deduplication & Upsert:** Uses unique supplier SKUs to prevent duplicate catalog entries.
4. **SQLite Persistence:** Stores structured product catalogs in `catalog.db`.
5. **Comprehensive Tests:** Fully covered by automated unit tests.
