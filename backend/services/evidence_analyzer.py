
from urllib.parse import urlparse


# ==================================================
# SOURCE CREDIBILITY CLASSIFICATION
# ==================================================

OFFICIAL_DOMAINS = {
    "icc-cricket.com",
    "bcci.tv",
    "pib.gov.in",
    "gov.in",
    "who.int",
    "un.org",
    "nasa.gov",
    "ec.europa.eu",
    "olympics.com"
}

NEWS_DOMAINS = {
    "reuters.com",
    "apnews.com",
    "bbc.com",
    "bbc.co.uk",
    "thehindu.com",
    "indianexpress.com",
    "ndtv.com",
    "cnbctv18.com"
}


def get_domain(url):

    try:
        hostname = urlparse(url).hostname or ""
        return hostname.lower().removeprefix("www.")

    except Exception:
        return ""


def classify_source(url):

    domain = get_domain(url)

    if not domain:
        return "UNKNOWN"

    for official in OFFICIAL_DOMAINS:

        if domain == official or domain.endswith("." + official):
            return "OFFICIAL"

    for news in NEWS_DOMAINS:

        if domain == news or domain.endswith("." + news):
            return "ESTABLISHED_NEWS"

    if domain.endswith(".gov") or domain.endswith(".gov.in"):
        return "GOVERNMENT"

    return "OTHER"


# ==================================================
# EVIDENCE ANALYSIS
# ==================================================

def analyze_evidence(claim, search_results):

    if not claim or not claim.strip():

        return {
            "success": False,
            "status": "INVALID_CLAIM",
            "message": "A valid claim is required.",
            "sources": []
        }

    if not search_results:

        return {
            "success": True,
            "status": "NO_EVIDENCE_FOUND",
            "message": (
                "No external evidence was retrieved. "
                "The claim cannot be verified."
            ),
            "sources": []
        }

    analyzed_sources = []

    for item in search_results:

        url = item.get("url", "")
        source_type = classify_source(url)

        analyzed_sources.append({
            "title": item.get("title", "Untitled"),
            "url": url,
            "content": item.get("content", ""),
            "relevance_score": item.get("score", 0),
            "published_date": item.get("published_date", ""),
            "domain": get_domain(url),
            "source_type": source_type
        })

    priority = {
        "OFFICIAL": 1,
        "GOVERNMENT": 2,
        "ESTABLISHED_NEWS": 3,
        "OTHER": 4,
        "UNKNOWN": 5
    }

    analyzed_sources.sort(
        key=lambda source: (
            priority[source["source_type"]],
            -source["relevance_score"]
        )
    )

    official_count = sum(
        1 for source in analyzed_sources
        if source["source_type"] in ("OFFICIAL", "GOVERNMENT")
    )

    news_count = sum(
        1 for source in analyzed_sources
        if source["source_type"] == "ESTABLISHED_NEWS"
    )

    return {
        "success": True,
        "status": "EVIDENCE_RETRIEVED",
        "message": (
            "Evidence retrieved and sources classified. "
            "An automatic truth verdict has not been generated."
        ),
        "claim": claim,
        "total_sources": len(analyzed_sources),
        "official_sources": official_count,
        "established_news_sources": news_count,
        "sources": analyzed_sources
    }
