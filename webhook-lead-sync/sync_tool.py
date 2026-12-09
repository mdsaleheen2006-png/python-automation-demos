#!/usr/bin/env python3
"""
Webhook & Lead Sync Automation Tool
Standard library only: csv, json, sqlite3, hashlib, hmac, pathlib, logging, datetime
"""

import csv
import json
import sqlite3
import hashlib
import hmac
from pathlib import Path
from datetime import datetime
import logging

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("LeadSync")

class LeadSyncAutomation:
    def __init__(self, db_path: str = "leads.db"):
        self.db_path = Path(db_path)
        self.init_db()

    def init_db(self):
        """Initialize SQLite database schema."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS leads (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT UNIQUE NOT NULL,
                phone TEXT,
                source TEXT,
                created_at TEXT
            )
        """)
        conn.commit()
        conn.close()

    def normalize_phone(self, phone: str) -> str:
        """Clean and format phone number (digits only or standard format)."""
        if not phone:
            return ""
        digits = "".join(filter(str.isdigit, phone))
        if len(digits) == 10:
            return f"+1-{digits[:3]}-{digits[3:6]}-{digits[6:]}"
        elif len(digits) == 11 and digits.startswith("1"):
            return f"+{digits[0]}-{digits[1:4]}-{digits[4:7]}-{digits[7:]}"
        return phone.strip()

    def normalize_lead(self, raw_lead: dict) -> dict:
        """Normalize lead fields: name title case, lowercase email, normalize phone."""
        name = raw_lead.get("name", "").strip().title()
        email = raw_lead.get("email", "").strip().lower()
        phone = self.normalize_phone(raw_lead.get("phone", ""))
        source = raw_lead.get("source", "direct").strip().lower()
        created_at = raw_lead.get("created_at", datetime.utcnow().isoformat())

        return {
            "name": name,
            "email": email,
            "phone": phone,
            "source": source,
            "created_at": created_at
        }

    def verify_hmac_signature(self, secret: str, payload_bytes: bytes, received_sig: str) -> bool:
        """Verify HMAC-SHA256 webhook signature."""
        computed = hmac.new(secret.encode("utf-8"), payload_bytes, hashlib.sha256).hexdigest()
        return hmac.compare_digest(computed, received_sig)

    def process_and_store(self, raw_leads: list) -> dict:
        """Deduplicate, normalize, and store leads in SQLite. Returns summary stats."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        processed_count = 0
        inserted_count = 0
        duplicate_count = 0
        errors = 0

        seen_emails = set()

        for raw in raw_leads:
            try:
                lead = self.normalize_lead(raw)
                if not lead["email"] or "@" not in lead["email"]:
                    errors += 1
                    continue

                if lead["email"] in seen_emails:
                    duplicate_count += 1
                    continue
                seen_emails.add(lead["email"])

                cursor.execute("""
                    INSERT OR IGNORE INTO leads (name, email, phone, source, created_at)
                    VALUES (?, ?, ?, ?, ?)
                """, (lead["name"], lead["email"], lead["phone"], lead["source"], lead["created_at"]))

                if cursor.rowcount > 0:
                    inserted_count += 1
                else:
                    duplicate_count += 1

                processed_count += 1
            except Exception as e:
                logger.error(f"Error processing lead {raw}: {e}")
                errors += 1

        conn.commit()
        conn.close()

        summary = {
            "processed": processed_count,
            "inserted": inserted_count,
            "duplicates": duplicate_count,
            "errors": errors,
            "timestamp": datetime.utcnow().isoformat()
        }
        return summary

    def export_to_csv(self, output_path: str) -> int:
        """Export all leads from SQLite to clean CSV."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("SELECT id, name, email, phone, source, created_at FROM leads")
        rows = cursor.fetchall()

        out_file = Path(output_path)
        out_file.parent.mkdir(parents=True, exist_ok=True)

        with open(out_file, mode="w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["ID", "Name", "Email", "Phone", "Source", "CreatedAt"])
            writer.writerows(rows)

        conn.close()
        return len(rows)

if __name__ == "__main__":
    print("LeadSync Automation Tool loaded successfully.")
