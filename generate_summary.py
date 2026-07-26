import os
import json
from dotenv import load_dotenv
from openai import OpenAI
from compute_stats import load_data, compute_stats
from datetime import timedelta

load_dotenv()

client = OpenAI(
    api_key=os.getenv("DEEPSEEK_API_KEY"),
    base_url="https://api.deepseek.com"
)

SYSTEM_PROMPT = """You are a senior business analyst with 10 years of retail experience. 
You write sharp, numbers-backed executive summaries. You never invent numbers — 
you only use the exact figures given in the data below. If a number isn't in the 
data, don't mention it."""

def build_prompt(stats: dict) -> str:
    return f"""Given the following business performance data, write an executive summary for a business leader.

Data:
{json.dumps(stats, indent=2)}

Your summary must include:
1. A 2-sentence headline of overall performance (revenue and direction)
2. Top 3 key insights (what's driving performance, in plain language)
3. Any risks or anomalies that need attention, and why
4. 2-3 specific, actionable recommendations — tie each recommendation to a specific number from the data

Important: Do not calculate any percentages, ratios, or derived numbers yourself. Only use numbers exactly as given in the data above (e.g., use top_region_pct_of_total directly, don't compute it from revenue figures).

Keep it under 200 words. Write like a sharp analyst brief — direct, numbers-backed, no fluff."""

def generate_summary(stats: dict) -> str:
    response = client.chat.completions.create(
        model="deepseek-v4-flash",
        max_tokens=800,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": build_prompt(stats)}
        ]
    )
    return response.choices[0].message.content

if __name__ == "__main__":
    df = load_data()
    current_end = df["order_date"].max()
    current_start = current_end - timedelta(days=6)
    previous_end = current_start - timedelta(days=1)
    previous_start = previous_end - timedelta(days=6)

    stats = compute_stats(df, current_start, current_end, previous_start, previous_end)
    summary = generate_summary(stats)

    print(summary)
    print(len(summary.split()))

    with open("sample_outputs/summary_output.txt", "w") as f:
        f.write(summary)