# Webhook & Lead Sync Automation Suite

A production-ready Python automation package designed for small and medium businesses to streamline inbound leads, webhook ingestion, data normalization, deduplication, SQLite persistence, and executive summary reporting.

---

## Features

1. **Normalized Lead Ingestion:** Standardizes messy phone numbers, lowercases email addresses, trims whitespace, and cleans names.
2. **Secure Webhook Verification:** Validates incoming webhook payloads using HMAC-SHA256 signatures.
3. **Smart Deduplication:** Identifies duplicate leads based on email or phone number to keep databases clean.
4. **SQLite Persistence:** Stores clean, structured leads in a lightweight SQLite database (`leads.db`).
5. **Clean CSV & JSON Export:** Generates clean export files and an automated JSON summary report.

---

## Fixed-Price Package Deliverables
- Automated Data Pipeline Script (`sync_tool.py`)
- Comprehensive Test Suite (`test_sync.py`)
- Automated Summary Reporting & CSV Clean Export
