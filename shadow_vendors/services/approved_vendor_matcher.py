"""
Stage 4: Approved Vendor Matching

Checks whether a classified vendor exists in the company's
approved vendor registry.
"""

from shadow_vendors.models.schemas import (
    ClassificationResult,
)


def match_vendor(
    result: ClassificationResult,
    approved_vendors: dict[str, str]
):

    company = result.candidate.candidate_name.lower()

    if company in approved_vendors:

        result.approved = True

        result.approved_vendor_name = approved_vendors[company]

        result.match_reason = "Vendor exists in approved vendor registry."

    else:

        result.approved = False

        result.approved_vendor_name = None

        result.match_reason = "Vendor not present in approved vendor registry."

    return result