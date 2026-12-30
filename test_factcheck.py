
from backend.services.evidence_retriever import search_fact_checks

claim = "India won the ICC Cricket World Cup in 2023."

result = search_fact_checks(claim)

print("\n===== PEHLEPARKHO FACT CHECK TEST =====")

print("Success:", result["success"])
print("Status:", result["status"])
print("Message:", result["message"])

for item in result.get("results", []):

    print("\nClaim:", item["claim"])

    for review in item["reviews"]:
        print("Publisher:", review["publisher"])
        print("Rating:", review["rating"])
        print("Review:", review["title"])
        print("URL:", review["url"])
