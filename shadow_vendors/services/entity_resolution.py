"""
Stage 3: Entity Resolution

Normalize different domains/subdomains into a canonical company.
"""

from shadow_vendors.models.schemas import ClassificationResult


DOMAIN_MAP = {

    "github.com": "GitHub",

    "support.github.com": "GitHub",

    "mail.github.com": "GitHub",

    "adobe.com": "Adobe",

    "mail.adobe.com": "Adobe",

    "zoom.us": "Zoom",

    "notion.so": "Notion",

    "slack.com": "Slack",

    "figma.com": "Figma",

    "atlassian.com": "Atlassian",

    "amazonaws.com": "Amazon Web Services",

    "aws.amazon.com": "Amazon Web Services",

}


def resolve_entity(result: ClassificationResult):

    domain = result.candidate.domain.lower()

    company = DOMAIN_MAP.get(
        domain,
        result.candidate.candidate_name
    )

    result.candidate.candidate_name = company

    return result
