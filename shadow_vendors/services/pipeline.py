from shadow_vendors.services.candidate_extraction import extract_candidates
from shadow_vendors.services.classification import classify_candidate
from shadow_vendors.services.entity_resolution import resolve_entity
from shadow_vendors.services.approved_vendor_matcher import match_vendor
from shadow_vendors.services.shadow_vendor_detector import detect_shadow_vendor
from shadow_vendors.services.risk_scoring import calculate_risk
from datetime import datetime,UTC

from shadow_vendors.models.schemas import (
    DiscoveryRunResult,
    DiscoveryRunSummary,
)

def run_pipeline(emails, approved_vendors):

    candidates = extract_candidates(emails)

    results = []

    summary = {
        "emails_scanned": len(emails),
        "candidate_vendors": len(candidates),
        "classified_vendors": 0,
        "approved_vendors": 0,
        "shadow_vendors": 0,
        "high_risk": 0,
    }

    for candidate in candidates:

        classified = classify_candidate(candidate)

        # Save non-vendors too
        if not classified.is_vendor:
            results.append(classified)
            continue

        summary["classified_vendors"] += 1

        resolved = resolve_entity(classified)

        matched = match_vendor(
            resolved,
            approved_vendors
        )

        if matched.approved:
            summary["approved_vendors"] += 1

        shadow = detect_shadow_vendor(matched)

        if shadow.shadow_vendor:
            summary["shadow_vendors"] += 1

        risk = calculate_risk(shadow)

        if getattr(risk, "risk", None) == "HIGH":
            summary["high_risk"] += 1

        results.append(risk)

    return DiscoveryRunResult(
        summary=DiscoveryRunSummary(
            run_id="temp",
            emails_scanned=summary["emails_scanned"],
            candidate_vendors=summary["candidate_vendors"],
            approved_count=summary["approved_vendors"],
            shadow_count=summary["shadow_vendors"],
            high_risk_count=summary["high_risk"],
            started_at=datetime.now(UTC),
            completed_at=datetime.now(UTC),
        ),
        shadow_vendors=[]
    )
def run_discovery(emails, approved_vendors):
    """
    Entry point used by the router.
    """
    return run_pipeline(
        emails,
        approved_vendors
    )