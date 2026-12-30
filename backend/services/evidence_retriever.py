
import os
import requests

from dotenv import load_dotenv

load_dotenv()

API_URL = (
    "https://factchecktools.googleapis.com/"
    "v1alpha1/claims:search"
)


def search_fact_checks(claim, language="en"):

    api_key = os.getenv("GOOGLE_FACT_CHECK_API_KEY")

    if not api_key:
        return {
            "success": False,
            "status": "VERIFICATION_UNAVAILABLE",
            "message": "API key is missing from .env.",
            "results": []
        }

    if not claim or not claim.strip():
        return {
            "success": False,
            "status": "INVALID_QUERY",
            "message": "Please provide a claim.",
            "results": []
        }

    params = {
        "key": api_key,
        "query": claim.strip(),
        "languageCode": language,
        "pageSize": 5
    }

    try:
        response = requests.get(
            API_URL,
            params=params,
            timeout=20
        )

        response.raise_for_status()
        data = response.json()

        results = []

        for item in data.get("claims", []):

            reviews = []

            for review in item.get("claimReview", []):

                publisher = review.get("publisher", {})

                reviews.append({
                    "publisher": publisher.get("name", "Unknown"),
                    "publisher_site": publisher.get("site", ""),
                    "title": review.get("title", ""),
                    "rating": review.get("textualRating", ""),
                    "review_date": review.get("reviewDate", ""),
                    "url": review.get("url", ""),
                    "language": review.get("languageCode", "")
                })

            results.append({
                "claim": item.get("text", ""),
                "claimant": item.get("claimant", ""),
                "claim_date": item.get("claimDate", ""),
                "reviews": reviews
            })

        return {
            "success": True,
            "status": (
                "MATCHING_FACT_CHECKS_FOUND"
                if results else "NO_MATCHING_FACT_CHECKS"
            ),
            "message": (
                "Existing fact-check records retrieved."
                if results else
                "No matching fact-check records found."
            ),
            "results": results
        }

    except requests.exceptions.Timeout:

        return {
            "success": False,
            "status": "VERIFICATION_UNAVAILABLE",
            "message": "The API request timed out.",
            "results": []
        }

    except requests.exceptions.HTTPError as error:

        status_code = error.response.status_code

        return {
            "success": False,
            "status": "API_ERROR",
            "message": f"Google API returned HTTP {status_code}.",
            "results": []
        }

    except requests.exceptions.RequestException:

        return {
            "success": False,
            "status": "VERIFICATION_UNAVAILABLE",
            "message": "Could not connect to Google API.",
            "results": []
        }

    except ValueError:

        return {
            "success": False,
            "status": "INVALID_API_RESPONSE",
            "message": "Google returned an invalid response.",
            "results": []
        }
