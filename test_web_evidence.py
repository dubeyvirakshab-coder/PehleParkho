
from backend.services.web_evidence_retriever import search_web_evidence


# Claim to search
claim = "India won the ICC Cricket World Cup in 2023."


def main():

    print("\n" + "=" * 65)
    print("             PEHLEPARKHO - WEB EVIDENCE TEST")
    print("=" * 65)

    print("\nClaim:", claim)

    # Step 1: Search the web using Tavily
    print("\n[1] Searching the web for evidence...")

    result = search_web_evidence(
        claim=claim,
        max_results=7
    )

    # Step 2: Check search status
    if not result.get("success"):

        print("\nSearch failed!")
        print("Status:", result.get("status"))
        print("Message:", result.get("message"))
        return

    print("\nSearch completed successfully!")
    print("Status:", result.get("status"))
    print("Total results:", result.get("total_results", 0))

    # Step 3: Display retrieved sources
    sources = result.get("results", [])

    print("\n" + "=" * 65)
    print("                 WEB SEARCH RESULTS")
    print("=" * 65)

    if not sources:
        print("\nNo sources found.")

    for index, source in enumerate(sources, start=1):

        print(f"\nSOURCE {index}")
        print("-" * 65)

        print("Title:", source.get("title", "Not available"))
        print("Domain:", source.get("domain", "Unknown"))
        print("Relevance Score:", source.get("score", "N/A"))
        print("Published Date:", source.get("published_date", "Unknown"))
        print("Search Sources:", source.get("search_sources", []))
        print("URL:", source.get("url", "Not available"))

        print("\nACTUAL EVIDENCE CONTENT:")

        content = source.get("content", "")

        if content and content.strip():
            print(content[:1000])
        else:
            print("No content available.")

        print("-" * 65)

    # Step 4: Display search usage if available
    print("\n" + "=" * 65)
    print("                 SEARCH SUMMARY")
    print("=" * 65)

    print("Claim:", claim)
    print("Sources retrieved:", len(sources))
    print("API usage:", result.get("usage", "Not available"))

    print("\nNote: Search relevance does not indicate whether a claim is true.")

    print("\n" + "=" * 65)
    print("              WEB EVIDENCE TEST COMPLETED")
    print("=" * 65)


if __name__ == "__main__":
    main()
