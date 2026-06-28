"""
Stage 2: Classification against the approved vendor master list.

A candidate is APPROVED if its domain matches a known vendor domain on
the master list. Everything else is SHADOW -- it's talking like a
vendor (invoices, POs, payment terms) but procurement/finance never
onboarded it formally.

Public entry point: classify_candidates(candidates, approved_vendors)
"""

from __future__ import annotations
from shadow_vendors.models.schemas import CandidateVendor, ApprovedVendor, ClassifiedVendor, VendorStatus


def classify_candidates(
    candidates: list[CandidateVendor],
    approved_vendors: list[ApprovedVendor],
) -> list[ClassifiedVendor]:
    domain_index: dict[str, ApprovedVendor] = {
        v.domain.lower(): v for v in approved_vendors if v.domain
    }

    results: list[ClassifiedVendor] = []
    for candidate in candidates:
        match = domain_index.get(candidate.domain.lower())
        if match:
            results.append(
                ClassifiedVendor(
                    candidate=candidate,
                    status=VendorStatus.APPROVED,
                    matched_approved_vendor=match,
                    match_reason=f"Domain '{candidate.domain}' matches approved vendor '{match.vendor_name}'",
                )
            )
        else:
            results.append(
                ClassifiedVendor(
                    candidate=candidate,
                    status=VendorStatus.SHADOW,
                    matched_approved_vendor=None,
                    match_reason=f"Domain '{candidate.domain}' not found on approved vendor master list",
                )
            )
    return results
