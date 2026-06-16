import json
import pandas as pd
# Load candidates
candidates = []

with open("candidates.jsonl", "r") as f:
    for line in f:
        candidates.append(json.loads(line))
target_skills = [
    "Fine-tuning LLMs",
    "Embeddings",
    "NLP",
    "LoRA",
    "PyTorch",
    "TensorFlow",
    "LangChain",
    "Vector Search",
    "Sentence Transformers"
]
# Skills from Job Description
def generate_reasoning(candidate):

    skills = [s["name"] for s in candidate["skills"]]

    important = []

    for skill in [
        "Fine-tuning LLMs",
        "Embeddings",
        "NLP",
        "LoRA",
        "PyTorch",
        "TensorFlow"
    ]:
        if skill in skills:
            important.append(skill)

    years = candidate["profile"]["years_of_experience"]

    return f"{years} years experience with {', '.join(important[:4])}"

results = []

for candidate in candidates:
    score = 0

    years = candidate["profile"]["years_of_experience"]

    candidate_skills = [s["name"] for s in candidate["skills"]]

    # Experience
    if 5 <= years <= 9:
        score += 30
    elif 3 <= years < 5:
        score += 15
    elif 9 < years <= 12:
        score += 10

    # Skills
    for skill in target_skills:
        if skill in candidate_skills:
            score += 15

    # Redrob signals
    signals = candidate["redrob_signals"]

    score += signals.get("profile_completeness_score", 0) * 0.05
    score += signals.get("github_activity_score", 0) * 1
    score += signals.get("saved_by_recruiters_30d", 0) * 1
    score += signals.get("interview_completion_rate", 0) * 5

    results.append({
        "candidate_id": candidate["candidate_id"],
        "score": round(score, 2),
        "candidate": candidate
    })

# Sort by score descending
results = sorted(
    results,
    key=lambda x: x["score"],
    reverse=True
)

# Print Top 10
print("\nTOP 10 CANDIDATES\n")

for r in results[:10]:
    print(r["candidate_id"], "->", r["score"])

# Show details of Top Candidate
best = results[0]

print("\n" + "=" * 50)
print("TOP RANKED CANDIDATE")
print("=" * 50)

print("Candidate ID:", best["candidate_id"])
print("Score:", best["score"])

profile = best["candidate"]["profile"]

print("\nHeadline:")
print(profile.get("headline", "N/A"))

print("\nYears of Experience:")
print(profile.get("years_of_experience", "N/A"))

print("\nSkills:")

for skill in best["candidate"]["skills"][:20]:
    print("-", skill["name"])
print("\nCreating submission.csv...")

top100 = results[:100]

for rank, item in enumerate(top100, start=1):
    item["rank"] = rank

submission = []

for item in top100:

    submission.append({
        "candidate_id": item["candidate_id"],
        "rank": item["rank"],
        "score": item["score"],
        "reasoning": generate_reasoning(item["candidate"])
    })

df = pd.DataFrame(submission)

df.to_csv("submission.csv", index=False)

print("submission.csv created successfully!")
df = pd.read_csv("submission.csv")

print("\nFirst 5 rows:")
print(df.head())

print("\nShape:")
print(df.shape)