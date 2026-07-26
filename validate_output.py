import re
import json

def extract_numbers(text: str) -> list:
    """Text me se saare numbers nikalta hai, negative sign samet."""
    cleaned = text.replace("$", "").replace(",", "").replace("%", "")
    numbers = re.findall(r"-?\d+\.?\d*", cleaned)
    return [float(n) for n in numbers]

def flatten_stats_numbers(stats: dict) -> list:
    """Stats dict ke andar se saare numeric values nikalta hai, strings ke andar chhupe numbers samet."""
    numbers = []

    def recurse(obj):
        if isinstance(obj, dict):
            for v in obj.values():
                recurse(v)
        elif isinstance(obj, list):
            for item in obj:
                recurse(item)
        elif isinstance(obj, (int, float)):
            numbers.append(float(obj))
        elif isinstance(obj, str):
            if re.match(r"^\d{4}-\d{2}-\d{2}", obj):
                return
            numbers.extend(extract_numbers(obj))

    recurse(stats)
    return numbers

def validate_summary(summary: str, stats: dict, tolerance: float = 0.5) -> dict:
    # date header line ko validation se pehle hata do
    summary_clean = re.sub(r"[A-Za-z]+ \d{1,2}[–\-,]*\s*\d{0,2},?\s*\d{4}", "", summary)
    summary_numbers = extract_numbers(summary_clean)
    stats_numbers = flatten_stats_numbers(stats)

    unmatched = []
    for num in summary_numbers:
        if abs(num) < 10:
            continue
        matched = any(abs(abs(num) - abs(s)) <= tolerance for s in stats_numbers)
        if not matched:
            unmatched.append(num)

    return {
        "total_numbers_in_summary": len(summary_numbers),
        "unmatched_numbers": unmatched,
        "is_clean": len(unmatched) == 0
    }

if __name__ == "__main__":
    with open("sample_outputs/stats_output.json") as f:
        stats = json.load(f)
    with open("sample_outputs/summary_output.txt") as f:
        summary = f.read()

    result = validate_summary(summary, stats)
    print(json.dumps(result, indent=2))

    if not result["is_clean"]:
        print("WARNING: summary me kuch numbers hain jo stats me nahi mile, hallucination ho sakta hai")
    else:
        print("Sab numbers stats se match ho gaye, koi hallucination detect nahi hua")