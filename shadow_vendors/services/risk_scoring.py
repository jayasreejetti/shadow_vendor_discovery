def calculate_risk(result):

    score = 0

    if result.shadow_vendor:
        score += 50

    if result.candidate.email_count >= 5:
        score += 10

    if result.candidate.signals:
        score += 20

    if score >= 70:
        result.risk = "HIGH"

    elif score >= 40:
        result.risk = "MEDIUM"

    else:
        result.risk = "LOW"

    result.risk_score = score

    return result