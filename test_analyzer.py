
from backend.services.text_analyzer import analyze_text

sample_text = """
Heavy rainfall caused flooding in Jammu on December 25, 2026.
More than 500 people were affected.
I think this is the worst situation ever.
"""

result = analyze_text(sample_text)

print("\n========== PEHLEPARKHO TEXT ANALYSIS ==========\n")

print("Status:", result["verification_status"])
print("Total sentences:", result["total_sentences"])

for claim in result["claims"]:
    print("\nClaim ID:", claim["claim_id"])
    print("Statement:", claim["statement"])
    print("Type:", claim["type"])
    print("Dates:", claim["dates"])
    print("Numbers:", claim["numbers"])

print("\nMessage:", result["message"])
