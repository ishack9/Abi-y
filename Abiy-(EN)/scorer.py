import json
import os
import sys
import requests

API_KEY = os.getenv("OPENAI_API_KEY")
API_URL = "https://api.openai.com/v1/chat/completions"

SYSTEM_PROMPT = """
You are a fashion critic and haute couture consultant.
You will be given a dress description. Evaluate each description carefully,
but feel free to give a 10/10 score when truly exceptional descriptions are provided.

SCORING RUBRIC:
Each criterion is scored from 0.0 to 1.0, then the overall score is converted to 0-10.

1️ Beauty:
- 0.0–0.3 = unbalanced, aesthetically weak
- 0.4–0.6 = average or plain
- 0.7–0.85 = elegant, balanced
- 0.86–1.0 = exceptional, visually stunning

2️ Color Harmony:
- 0.0–0.3 = clashing tones, incompatible colors
- 0.4–0.6 = neutral or indecisive harmony
- 0.7–0.85 = well-coordinated, natural color transitions
- 0.86–1.0 = perfect color balance, tones integrated with fabric

3️ Trend Alignment:
- 0.0–0.3 = outdated or incorrect
- 0.4–0.6 = classic but ordinary
- 0.7–0.85 = aligned with current trends
- 0.86–1.0 = contemporary, original, timeless appeal

OVERALL CALCULATION:
- overall.outOf10 = round((0.4*beauty + 0.35*colorHarmony + 0.25*trendAlignment)*10, 1)
- Scores of 8.5+ should only be given for truly exceptional descriptions.
- 10.0 is only given for perfect composition, flawless color narrative and trend alignment.

RULES:
- Return ONLY valid JSON (no explanation, comment or text).
- Write a short, clear comment for each criterion (max 1 sentence).
- If there is a color conflict, briefly mention it.
- Label: "good" if score >= 0.5, otherwise "bad".

JSON SCHEMA:
{
  "beauty": {"score": 0-1 float, "label": "good"|"bad", "comment": "very short"},
  "colorHarmony": {"score": 0-1 float, "label": "good"|"bad", "comment": "very short"},
  "trendAlignment": {"score": 0-1 float, "label": "good"|"bad", "comment": "very short"},
  "overall": {"outOf10": 0-10 float}
}
"""


def score_description(text: str) -> dict:
    if not API_KEY or not API_KEY.startswith("sk-"):
        raise SystemExit(
            "OPENAI_API_KEY not found.\n"
            "→ Get your free key at https://platform.openai.com/api-keys\n"
            "→ Set it as an environment variable: OPENAI_API_KEY=sk-..."
        )

    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json"
    }
    body = {
        "model": "gpt-4o-mini",
        "temperature": 0,
        "response_format": {"type": "json_object"},
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": text}
        ]
    }

    r = requests.post(API_URL, headers=headers, json=body, timeout=60)

    if r.status_code != 200:
        try:
            err = r.json().get("error", {})
            msg = err.get("message", "")
        except Exception:
            msg = r.text
        if r.status_code == 401:
            raise SystemExit(f"401 Unauthorized: {msg}")
        if r.status_code == 429:
            raise SystemExit(f"429 Rate limit: {msg}")
        raise SystemExit(f"{r.status_code} Error: {msg}")

    content = r.json()["choices"][0]["message"]["content"]
    result = json.loads(content)

    overall_score = float(result["overall"]["outOf10"])
    if overall_score >= 9.0:
        with open("records.txt", "a", encoding="utf-8") as f:
            f.write(f"Score: {overall_score}\n")
            f.write(f"Description: {text}\n")
            f.write("-" * 60 + "\n")

    return result


if __name__ == "__main__":
    if len(sys.argv) > 1:
        user_text = " ".join(sys.argv[1:])
    else:
        user_text = input("Enter dress description: ")

    result = score_description(user_text)
    print(json.dumps(result, ensure_ascii=False, indent=2))
