import json

# Replace line 144 (#print("all results before sorting", matches))
with open("before_sorting.json", "w", encoding="utf-8") as f:
    json.dump([{"score": float(s), "content": d.page_content, "meta": d.metadata} for d, s in results], f, indent=2, ensure_ascii=False)

# Step 2: keep the 10 best matches overall
results = sorted(results, key=get_score, reverse=True)[:10]

# Replace line 151 (#print("my top 10 result", results))
with open("top_10_results.json", "w", encoding="utf-8") as f:
    json.dump([{"score": float(s), "content": d.page_content, "meta": d.metadata} for d, s in results], f, indent=2, ensure_ascii=False)
