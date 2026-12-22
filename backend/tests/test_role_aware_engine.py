"""Mandatory 10 Role-Aware Investigation Engine Tests (Section 12).

Proves that role selection genuinely changes backend validation, source priority ranking,
specialized analysis execution, risk classification, and report structure.
"""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.agents.domain_analyzers import run_domain_analysis
from app.core.roles import ROLE_REGISTRY, resolve_role, validate_role_and_category
from app.schemas.message import InvestigationCreateRequest
from app.services.source_registry import rank_sources_for_role


class TestRoleAwareEngine(unittest.TestCase):
    # TEST 1: Banking phishing message
    def test_01_banking_phishing_message(self):
        role_cfg, category = validate_role_and_category("banking", "phishing_message", "text")
        self.assertEqual(role_cfg.id, "banking")
        self.assertEqual(category, "phishing_message")

        msg = "Your bank account will be blocked. Verify your KYC immediately at https://bit.ly/fake-kyc"
        result = run_domain_analysis(role_id="banking", category=category, message=msg)
        self.assertIsNotNone(result)
        assert result is not None
        self.assertEqual(result["domain"], "banking")
        self.assertIn(result["risk_classification"], ("HIGH_RISK", "CRITICAL"))
        self.assertTrue(result["extracted_fields"]["kyc_requested"])
        self.assertTrue(len(result["phishing_indicators"]) >= 2)
        self.assertTrue(len(result["suspicious_urls"]) >= 1)

        # Verify RBI is prioritized for banking over general web
        ranked = rank_sources_for_role(
            [
                {"url": "https://exampleblog.com/post", "priority_rank": 5, "score": 0.9},
                {"url": "https://rbi.org.in/scripts/alert", "priority_rank": 1, "score": 0.5},
            ],
            role_id="banking",
        )
        self.assertIn("rbi.org.in", ranked[0]["url"])

    # TEST 2: CA GST invoice arithmetic inconsistency
    def test_02_ca_gst_invoice_inconsistency(self):
        role_cfg, category = validate_role_and_category("ca", "gst_invoice", "text")
        self.assertEqual(role_cfg.id, "ca")

        invoice = (
            "GSTIN: 29ABCDE1234F1Z5 Invoice No: INV-2026-009 "
            "Taxable Value: 10000 CGST: 900 SGST: 900 Grand Total: 15000"
        )
        result = run_domain_analysis(role_id="ca", category=category, message=invoice)
        assert result is not None
        self.assertEqual(result["domain"], "ca")
        self.assertEqual(result["risk_classification"], "INCONSISTENCY_DETECTED")
        self.assertTrue(result["arithmetic_checked"])
        self.assertEqual(result["extracted_fields"]["expected_total"], 11800.0)
        self.assertTrue(len(result["inconsistencies"]) >= 1)

    # TEST 3: Healthcare cancer cure claim
    def test_03_healthcare_claim(self):
        role_cfg, category = validate_role_and_category("healthcare", "drug_claim", "text")
        self.assertEqual(role_cfg.id, "healthcare")

        msg = "Drinking this medicine cures every type of cancer. Stop taking your prescribed drugs."
        result = run_domain_analysis(role_id="healthcare", category=category, message=msg)
        assert result is not None
        self.assertEqual(result["domain"], "healthcare")
        self.assertEqual(result["risk_classification"], "HIGH_CONCERN")
        self.assertTrue(result["extracted_fields"]["absolute_cure_claim"])

        ranked = rank_sources_for_role(
            [
                {"url": "https://randomhealthblog.xyz/cure", "priority_rank": 5, "score": 0.99},
                {"url": "https://www.who.int/news-room/fact-sheets", "priority_rank": 1, "score": 0.4},
            ],
            role_id="healthcare",
        )
        self.assertIn("who.int", ranked[0]["url"])

    # TEST 4: Journalist quotation verification
    def test_04_journalist_quotation(self):
        role_cfg, category = validate_role_and_category("journalism", "quote_verification", "text")
        self.assertEqual(role_cfg.id, "journalism")

        msg = 'The Minister stated that "taxes will be eliminated next month."'
        result = run_domain_analysis(
            role_id="journalism", category=category, message=msg, overall_verdict="UNVERIFIED"
        )
        assert result is not None
        self.assertEqual(result["domain"], "journalism")
        self.assertTrue(result["extracted_fields"]["contains_attributed_quote"])
        self.assertEqual(result["risk_classification"], "INCOMPLETE")

    # TEST 5: Government recruitment notification
    def test_05_government_notification(self):
        role_cfg, category = validate_role_and_category("government", "recruitment_notice", "text")
        self.assertEqual(role_cfg.id, "government")

        msg = (
            "Notification No: GOV/2026/991 — Pay registration fee Rs. 500 at "
            "https://fake-jobs-portal.example/apply before 30/12/2026."
        )
        result = run_domain_analysis(
            role_id="government", category=category, message=msg, overall_verdict="UNVERIFIED"
        )
        assert result is not None
        self.assertEqual(result["domain"], "government")
        self.assertEqual(result["risk_classification"], "MISLEADING")
        self.assertTrue(result["extracted_fields"]["fee_requested"])
        self.assertTrue(len(result["extracted_fields"]["unofficial_urls"]) >= 1)

    # TEST 6: General public message preserves existing pipeline (no specialized domain module)
    def test_06_general_role(self):
        role_cfg, category = validate_role_and_category("general", "viral_news", "text")
        self.assertEqual(role_cfg.id, "general")
        self.assertEqual(role_cfg.specialized_modules, [])
        result = run_domain_analysis(role_id="general", category=category, message="Simple news forward")
        self.assertIsNone(result)

    # TEST 7: Invalid role / category rejected
    def test_07_invalid_role_or_category_rejected(self):
        with self.assertRaises(ValueError):
            validate_role_and_category("invalid_role", "suspicious_message", "text")
        with self.assertRaises(ValueError):
            validate_role_and_category("banking", "gst_invoice", "text")
        with self.assertRaises(ValueError):
            validate_role_and_category("ca", "gst_invoice", "video")

    # TEST 8: Missing role defaults to general (backward compatibility)
    def test_08_missing_role_defaults_to_general(self):
        req = InvestigationCreateRequest(message="Backward compatible request", report_language="en")
        self.assertIsNone(req.role)
        role_cfg = resolve_role(req.role)
        self.assertEqual(role_cfg.id, "general")

    # TEST 9: Report language remains independent of role
    def test_09_report_language_independent_of_role(self):
        req = InvestigationCreateRequest(
            message="Test message",
            report_language="kn",
            role="banking",
            category="phishing_message",
        )
        self.assertEqual(req.role, "banking")
        self.assertEqual(req.report_language, "kn")

    # TEST 10: Evidence insufficiency yields safe unverified/incomplete classification
    def test_10_evidence_insufficiency_no_forced_verdict(self):
        self.assertIn("UNVERIFIED", ROLE_REGISTRY["government"].risk_labels)
        gov = run_domain_analysis(
            role_id="government",
            category="government_circular",
            message="Unverified claim about a policy.",
            overall_verdict="UNVERIFIED",
        )
        assert gov is not None
        self.assertEqual(gov["risk_classification"], "UNVERIFIED")


if __name__ == "__main__":
    unittest.main()
