"""
Stage 5: Shadow Vendor Detection
"""

from shadow_vendors.models.schemas import ClassificationResult


def detect_shadow_vendor(result: ClassificationResult):

    result.shadow_vendor = (
        result.is_vendor and not result.approved
    )

    return result