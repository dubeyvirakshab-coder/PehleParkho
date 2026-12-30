"""Claim -> evidence -> stance -> decision."""

from backend.services.text_analyzer import analyze_text
from backend.services.evidence_retriever import search_fact_checks
from backend.services.web_evidence_retriever import search_web_evidence
from backend.services.evidence_analyzer import analyze_evidence, get_domain
from backend.services.stance_analyzer import analyze_stance
from backend.services.decision_engine import decide_claim, decide_post, TRUSTED

MAX_CLAIMS = 3      # protects your free API quota
MAX_SOURCES = 8


def fact_check_sources(records):
    sources = []
    for record in records:
        for review in record["reviews"]:
            if not review["url"]:
                continue
            sources.append({
                "title": review["title"] or "Fact-check",
                "url": review["url"],
                "domain": get_domain(review["url"]),
                "source_type": "FACT_CHECK",
                "published_date": review["review_date"],
                "content": (
                    f"Claim reviewed: {record['claim']}. "
                    f"Rating by {review['publisher']}: {review['rating']}. {review['title']}"
                ),
            })
    return sources[:3]


def verify_claim(claim, post):
    query = claim[:400]
    facts = search_fact_checks(query)
    web = search_web_evidence(query)
    problems = [r["message"] for r in (facts, web) if not r["success"]]

    sources = fact_check_sources(facts["results"])
    if web["success"]:
        analyzed = analyze_evidence(claim, web["results"])["sources"]
        sources += [s for s in analyzed if s["source_type"] in TRUSTED]
    sources = [{**s, "content": s["content"][:1500]} for s in sources[:MAX_SOURCES]]

    result = {"claim": claim, "sources": [], "problems": problems}

    if not facts["success"] and not web["success"]:
        return {**result, "decision": "NOT_CHECKED", "reason": "Evidence search is unavailable."}

    stance = analyze_stance(claim, post, sources)
    if not stance["success"]:
        problems.append(stance["message"])
        return {**result, "sources": [{**s, "stance": "NOT_ANALYSED"} for s in sources],
                "decision": "NOT_CHECKED", "reason": "The evidence could not be analysed."}

    if not stance["checkable"]:
        return {**result, "decision": "NOTHING_TO_CHECK", "reason": "Opinion or request."}

    decision, reason = decide_claim(stance["sources"])
    if problems and decision == "LABEL":
        decision, reason = "NOT_CHECKED", "Part of the evidence search failed."
    return {**result, "sources": stance["sources"], "decision": decision, "reason": reason}


def verify_post(text):
    analysis = analyze_text(text)
    if not analysis["success"]:
        return {"success": False, "message": analysis["message"]}

    statements = [c["statement"] for c in analysis["claims"]]
    claims = [verify_claim(s, analysis["original_text"]) for s in statements[:MAX_CLAIMS]]
    skipped = statements[MAX_CLAIMS:]

    decisions = [c["decision"] for c in claims] + (["LABEL"] if skipped else [])
    return {"success": True, "decision": decide_post(decisions),
            "claims": claims, "skipped": skipped}