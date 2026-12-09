import unittest
import os
import json
import hmac
import hashlib
from pathlib import Path
from sync_tool import LeadSyncAutomation

class TestLeadSyncAutomation(unittest.TestCase):
    def setUp(self):
        self.test_db = "test_leads.db"
        if os.path.exists(self.test_db):
            os.remove(self.test_db)
        self.syncer = LeadSyncAutomation(db_path=self.test_db)

    def tearDown(self):
        if os.path.exists(self.test_db):
            os.remove(self.test_db)
        csv_export = Path("test_export.csv")
        if csv_export.exists():
            csv_export.unlink()

    def test_normalization(self):
        raw = {
            "name": "  john doe  ",
            "email": "  John.Doe@Example.COM  ",
            "phone": "5551234567",
            "source": "WEB"
        }
        normalized = self.syncer.normalize_lead(raw)
        self.assertEqual(normalized["name"], "John Doe")
        self.assertEqual(normalized["email"], "john.doe@example.com")
        self.assertEqual(normalized["phone"], "+1-555-123-4567")
        self.assertEqual(normalized["source"], "web")

    def test_deduplication_and_storage(self):
        raw_leads = [
            {"name": "Alice Smith", "email": "alice@example.com", "phone": "1234567890"},
            {"name": "Alice Duplicate", "email": "ALICE@example.com", "phone": "1234567890"}, # duplicate email
            {"name": "Bob Jones", "email": "bob@example.com", "phone": "9876543210"}
        ]
        summary = self.syncer.process_and_store(raw_leads)
        self.assertEqual(summary["inserted"], 2)
        self.assertEqual(summary["duplicates"], 1)

    def test_hmac_verification(self):
        secret = "secret123"
        payload = b'{"event": "lead.created"}'
        sig = hmac.new(secret.encode("utf-8"), payload, hashlib.sha256).hexdigest()
        
        self.assertTrue(self.syncer.verify_hmac_signature(secret, payload, sig))
        self.assertFalse(self.syncer.verify_hmac_signature(secret, payload, "invalid_sig"))

    def test_csv_export(self):
        raw_leads = [
            {"name": "Charlie Brown", "email": "charlie@example.com", "phone": "5550001111"}
        ]
        self.syncer.process_and_store(raw_leads)
        count = self.syncer.export_to_csv("test_export.csv")
        self.assertEqual(count, 1)
        self.assertTrue(os.path.exists("test_export.csv"))

if __name__ == "__main__":
    unittest.main()
