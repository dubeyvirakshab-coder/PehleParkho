"""Transparent rules that turn evidence into a publishing decision."""

TRUSTED = {"FACT_CHECK", "OFFICIAL", "GOVERNMENT", "ESTABLISHED_NEWS"}
STRONG = {"FACT_CHECK", "OFFICIAL", "GOVERNMENT"}

# Higher number = more serious; the post takes its most serious claim.
SEVERITY = {"NOTHING_TO_CHECK": 0, "PUBLISH": 1, "LABEL": 2, "NOT_CHECKED": 3, "HOLD": 4}


def decide_claim(sources):
    trusted = [s for s in sources if s["source_type"] in TRUSTED]
    support = [s for s in trusted if s["stance"] == "SUPPORTS"]
    against = [s for s in trusted if s["stance"] == "CONTRADICTS"]

    if against and not support:
        return "HOLD", "A trusted source contradicts this claim."
    if against and support:
        return "LABEL", "Trusted sources disagree."
    if any(s["source_type"] in STRONG for s in support):
        return "PUBLISH", "An official or fact-check source supports this claim."
    if len({s["domain"] for s in support}) >= 2:
        return "PUBLISH", "Two or more established news sources support this claim."
    return "LABEL", "Not enough trusted evidence. This does not mean it is false."


def decide_post(decisions):
    return max(decisions, key=SEVERITY.get, default="NOTHING_TO_CHECK")