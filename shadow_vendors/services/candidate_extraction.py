"""
Stage 1: Candidate extraction.

Takes raw emails, groups by sender domain, and flags domains that look
vendor-like based on language signals (invoice/PO/payment-terms keywords,
GSTIN mentions, recurring contact). This is intentionally simple keyword
matching for the prototype -- the real version would likely add an LLM
pass for subject/body classification, but the keyword layer alone catches
the large majority of real invoice/PO traffic and keeps this stage cheap
and explainable to a compliance reviewer (every flag has a visible reason).

Public entry point: extract_candidates(emails) -> list[CandidateVendor]
"""

from __future__ import annotations
import re
from collections import defaultdict
from shadow_vendors.models.schemas import EmailRecord, CandidateVendor, VendorSignal

# Domains that are obviously not vendors (newsletters, social, recruiting
# platforms acting as the platform itself rather than a contracted vendor).
# In production this would be a maintained denylist / allowlist, possibly
# per-company.
NOISE_DOMAINS = {
    "linkedin.com", "techcrunch.com", "twitter.com", "x.com",
    "google.com", "slack.com",
}

INVOICE_KEYWORDS = re.compile(r"\binvoice\b", re.IGNORECASE)
PO_KEYWORDS = re.compile(r"\b(purchase order|\bPO[-\s]?\d+|\bPO\b)\b", re.IGNORECASE)
PAYMENT_TERMS_KEYWORDS = re.compile(r"\bpayment terms?\b|\bnet\s?\d{1,3}\b", re.IGNORECASE)
GSTIN_PATTERN = re.compile(r"\b\d{2}[A-Z]{5}\d{4}[A-Z]\d[Z][A-Z\d]\b")


def _domain_signals(emails: list[EmailRecord]) -> tuple[list[VendorSignal], str | None]:
    """Scan a domain's emails for vendor-language signals and any GSTIN."""
    signals: set[VendorSignal] = set()
    extracted_gstin = None

    for e in emails:
        text = f"{e.subject} {e.body}"
        if INVOICE_KEYWORDS.search(text):
            signals.add(VendorSignal.INVOICE_KEYWORD)
        if PO_KEYWORDS.search(text):
            signals.add(VendorSignal.PO_KEYWORD)
        if PAYMENT_TERMS_KEYWORDS.search(text):
            signals.add(VendorSignal.PAYMENT_TERMS)
        gstin_match = GSTIN_PATTERN.search(text)
        if gstin_match:
            signals.add(VendorSignal.GSTIN_MENTIONED)
            extracted_gstin = gstin_match.group(0)

    if len(emails) >= 2:
        signals.add(VendorSignal.RECURRING_SENDER)

    return list(signals), extracted_gstin


def _candidate_name_from_domain(domain: str) -> str:
    """Best-effort human-readable name from a domain, until entity
    resolution (stage 3) finds the real registered legal name."""
    base = domain.split(".")[0]
    return base.replace("-", " ").title()


def extract_candidates(emails: list[EmailRecord]) -> list[CandidateVendor]:
    by_domain: dict[str, list[EmailRecord]] = defaultdict(list)
    for e in emails:
        if e.sender_domain in NOISE_DOMAINS:
            continue
        by_domain[e.sender_domain].append(e)

    candidates: list[CandidateVendor] = []
    for domain, domain_emails in by_domain.items():
        signals, gstin = _domain_signals(domain_emails)

        # Require at least one vendor-language signal to qualify as a
        # candidate at all -- otherwise routine business correspondence
        # (e.g. a one-off intro email) would flood the queue.
        if not signals:
            continue

        dates = sorted(e.date for e in domain_emails)
        candidates.append(
            CandidateVendor(
                candidate_name=_candidate_name_from_domain(domain),
                domain=domain,
                email_count=len(domain_emails),
                first_seen=dates[0],
                last_seen=dates[-1],
                sample_senders=sorted({e.sender for e in domain_emails})[:5],
                signals=signals,
                extracted_gstin=gstin,
            )
        )

    return candidates
