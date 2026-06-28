"""
Stage 2: Candidate Classification

Given a CandidateVendor, determine whether it is actually acting as
a vendor or belongs to another category such as Recruitment,
Learning, Community, Identity, etc.

This stage does NOT decide shadow vendor.
"""
from shadow_vendors.models.schemas import (
    CandidateVendor,
    ClassificationResult,
    VendorCategory,
)

RECRUITMENT_DOMAINS = {
    "naukri.com",
    "monsterindia.com",
    "glassdoor.com",
    "wellfound.com",
    "myworkday.com",
}

LEARNING_DOMAINS = {
    "leetcode.com",
    "codeforces.com",
    "nptel.iitm.ac.in",
    "talentsprint.com",
}

COMMUNITY_DOMAINS = {
    "redditmail.com",
}

IDENTITY_DOMAINS = {
    "accounts.google.com",
}

DEVELOPER_DOMAINS = {
    "github.com",
}

SOFTWARE_DOMAINS = {
    "adobe.com",
    "slack.com",
    "zoom.us",
    "notion.so",
    "figma.com",
    "atlassian.com",
}


def classify_candidate(candidate: CandidateVendor):

    domain = candidate.domain.lower()

    # Recruitment
    if any(domain.endswith(d) for d in RECRUITMENT_DOMAINS):
        return ClassificationResult(
            candidate=candidate,
            is_vendor=False,
            category=VendorCategory.RECRUITMENT,
            confidence=0.99,
            reason="Recruitment platform"
        )
    # Learning
    if any(domain.endswith(d) for d in LEARNING_DOMAINS):
        return ClassificationResult(
            candidate=candidate,
            is_vendor=False,
            category=VendorCategory.LEARNING,
            confidence=0.98,
            reason="Learning platform"
        )

        # Community
    if any(domain.endswith(d) for d in COMMUNITY_DOMAINS):
        return ClassificationResult(
            candidate=candidate,
            is_vendor=False,
            category=VendorCategory.COMMUNITY,
            confidence=0.98,
            reason="Community platform"
        )

# Identity
    if any(domain.endswith(d) for d in IDENTITY_DOMAINS):
        return ClassificationResult(
            candidate=candidate,
            is_vendor=False,
            category=VendorCategory.IDENTITY,
            confidence=0.99,
            reason="Identity provider"
            )    

    # Developer Tools
    if any(domain.endswith(d) for d in DEVELOPER_DOMAINS):
        return ClassificationResult(
            candidate=candidate,
            is_vendor=True,
            category=VendorCategory.VENDOR,
            confidence=0.95,
            reason="Developer platform used by engineering teams"
        )

    # SaaS
    if any(domain.endswith(d) for d in SOFTWARE_DOMAINS):
        return ClassificationResult(
            candidate=candidate,
            is_vendor=True,
            category=VendorCategory.VENDOR,
            confidence=0.95,
            reason="Software vendor"
        )

    # Invoice signals
    if candidate.signals:
        return ClassificationResult(
            candidate=candidate,
            is_vendor=True,
            category=VendorCategory.VENDOR,
            confidence=0.80,
            reason="Invoice/PO/payment signals detected"
        )

    return ClassificationResult(
        candidate=candidate,
        is_vendor=False,
        category=VendorCategory.UNKNOWN,
        confidence=0.50,
        reason="No clear vendor evidence"
    )