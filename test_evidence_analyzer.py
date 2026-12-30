
from backend.services.web_evidence_retriever import search_web_evidence
from backend.services.evidence_analyzer import analyze_evidence


# Claim to investigate
claim = "India won the ICC Cricket World Cup in 2023."


def main():

    print("\n" + "=" * 65)
    print("              PEHLEPARKHO - EVIDENCE ANALYSIS")
    print("=" * 65)

    # Step 1: Retrieve evidence from the web
    print("\n[1] Searching for supporting and contradicting evidence...")

    search_result = search_web_evidence(
        claim=claim,
        max_results=7
    )

    if not search_result.get("success"):
        print("\nSearch failed!")
        print("Reason:", search_result.get("message"))
        return

    print("\nSearch completed successfully.")
    print("Retrieved results:", search_result.get("total_results", 0))

    # Step 2: Analyze and classify retrieved sources
    print("\n[2] Analyzing evidence sources...")

    analysis = analyze_evidence(
        claim=claim,
        search_results=search_result.get("results", [])
    )

    print("\n" + "-" * 65)
    print("CLAIM SUMMARY")
    print("-" * 65)

    print("Claim:", claim)
    print("Status:", analysis.get("status"))
    print("Total sources:", analysis.get("total_sources", 0))
    print("Official sources:", analysis.get("official_sources", 0))
    print(
        "Established news sources:",
        analysis.get("established_news_sources", 0)
    )

    # Step 3: Display actual evidence content
    sources = analysis.get("sources", [])

    print("\n" + "=" * 65)
    print("                 RETRIEVED EVIDENCE")
    print("=" * 65)

    if not sources:
        print("\nNo evidence sources were returned.")

    for index, source in enumerate(sources, start=1):

        print(f"\nSOURCE {index}")
        print("-" * 65)

        print("Title:", source.get("title", "Not available"))
        print("Domain:", source.get("domain", "Unknown"))
        print("Source Category:", source.get("source_type", "Unknown"))
        print("Relevance Score:", source.get("relevance_score", "N/A"))
        print("Published Date:", source.get("published_date", "Unknown"))
        print("URL:", source.get("url", "Not available"))

        print("\nACTUAL EVIDENCE CONTENT:")

        content = source.get("content", "")

        if content and content.strip():
            print(content[:1000])
        else:
            print("No content was returned for this source.")

        print("\n" + "-" * 65)

    # Step 4: Important interpretation note
    print("\nIMPORTANT:")
    print(
        "Retrieved evidence and source classifications do not "
        "automatically establish whether a claim is true or false."
    )
    print(
        "The next stage will compare the claim with the actual "
        "evidence passages."
    )

    print("\n" + "=" * 65)
    print("              EVIDENCE RETRIEVAL COMPLETED")
    print("=" * 65)


if __name__ == "__main__":
    main()
