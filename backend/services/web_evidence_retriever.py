
import os
import requests
from dotenv import load_dotenv
from urllib.parse import urlparse

load_dotenv()

TAVILY_API_URL = "https://api.tavily.com/search"

TRUSTED_DOMAINS = [
    "icc-cricket.com",
    "bcci.tv",
    "pib.gov.in",
    "reuters.com",
    "apnews.com",
    "bbc.com",
    "bbc.co.uk",
    "thehindu.com",
    "indianexpress.com",
    "who.int",
    "un.org",
    "nasa.gov",
    "olympics.com"
]


def get_domain(url):
    """Extract and normalize the domain from a URL."""

    hostname = urlparse(url).hostname or ""

    return hostname.lower().removeprefix("www.")


def perform_search(
    claim,
    api_key,
    domains=None,
    mode=None,
    max_results=7
):
    """Perform one Tavily search."""

    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }

    payload = {
        "query": claim,
        "search_depth": "advanced",
        "topic": "general",
        "max_results": max_results,
        "include_answer": False,
        "include_raw_content": False,
        "include_usage": True,
        "country": "india"
    }

    if domains:
        payload["include_domains"] = domains

        if mode:
            payload["include_domains_mode"] = mode

    response = requests.post(
        TAVILY_API_URL,
        headers=headers,
        json=payload,
        timeout=40
    )

    response.raise_for_status()

    return response.json()


def search_web_evidence(claim, max_results=7):
    """
    Search trusted domains and the broader web.

    Returns normalized evidence records compatible
    with evidence_analyzer.py.
    """

    api_key = os.getenv("TAVILY_API_KEY")

    if not api_key:
        return {
            "success": False,
            "status": "VERIFICATION_UNAVAILABLE",
            "message": "Tavily API key is missing from .env.",
            "results": []
        }

    if not isinstance(claim, str) or not claim.strip():
        return {
            "success": False,
            "status": "INVALID_QUERY",
            "message": "Please provide a valid claim.",
            "results": []
        }

    try:

        clean_claim = claim.strip()

        # Search 1: Trusted domains only
        trusted_data = perform_search(
            claim=clean_claim,
            api_key=api_key,
            domains=TRUSTED_DOMAINS,
            mode="restrict",
            max_results=max_results
        )

        # Search 2: Broader web
        broad_data = perform_search(
            claim=clean_claim,
            api_key=api_key,
            max_results=max_results
        )

        combined_results = {}

        search_batches = [
            ("TRUSTED_SEARCH", trusted_data),
            ("BROAD_SEARCH", broad_data)
        ]

        # Combine and deduplicate results
        for search_type, data in search_batches:

            for item in data.get("results", []):

                url = (item.get("url") or "").strip()

                if not url:
                    continue

                content = item.get("content") or ""

                score = item.get("score", 0)

                try:
                    score = float(score)
                except (TypeError, ValueError):
                    score = 0.0

                published_date = (
                    item.get("published_date") or ""
                )

                if url not in combined_results:

                    combined_results[url] = {
                        "title": item.get("title") or "Untitled",
                        "url": url,
                        "content": content,
                        "score": score,
                        "published_date": published_date,
                        "domain": get_domain(url),
                        "search_sources": [search_type]
                    }

                else:

                    existing = combined_results[url]

                    if search_type not in existing["search_sources"]:
                        existing["search_sources"].append(search_type)

                    # Preserve the longer available passage
                    if len(content) > len(existing["content"]):
                        existing["content"] = content

                    # Preserve the highest search relevance score
                    existing["score"] = max(
                        existing["score"],
                        score
                    )

                    # Preserve publication date if available
                    if not existing["published_date"] and published_date:
                        existing["published_date"] = published_date

        results = list(combined_results.values())

        # Sort by relevance score
        results.sort(
            key=lambda item: item["score"],
            reverse=True
        )

        usage = {
            "trusted_search": trusted_data.get("usage", {}),
            "broad_search": broad_data.get("usage", {})
        }

        return {
            "success": True,
            "status": (
                "EVIDENCE_FOUND"
                if results
                else "NO_EVIDENCE_FOUND"
            ),
            "message": (
                "Trusted and broad web searches completed successfully."
                if results
                else "No relevant web results were returned."
            ),
            "query": clean_claim,
            "total_results": len(results),
            "results": results,
            "usage": usage
        }

    except requests.exceptions.Timeout:

        return {
            "success": False,
            "status": "VERIFICATION_UNAVAILABLE",
            "message": "The web search request timed out.",
            "results": []
        }

    except requests.exceptions.HTTPError as error:

        status_code = (
            error.response.status_code
            if error.response is not None
            else "Unknown"
        )

        return {
            "success": False,
            "status": "API_ERROR",
            "message": f"Tavily API returned HTTP {status_code}.",
            "results": []
        }

    except requests.exceptions.RequestException:

        return {
            "success": False,
            "status": "VERIFICATION_UNAVAILABLE",
            "message": "Could not connect to Tavily.",
            "results": []
        }

    except (ValueError, TypeError):

        return {
            "success": False,
            "status": "INVALID_API_RESPONSE",
            "message": "Tavily returned an invalid response.",
            "results": []
        }
