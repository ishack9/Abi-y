import json
import os
import sys
import requests

API_KEY = os.getenv("OPENAI_API_KEY")
API_URL = "https://api.openai.com/v1/chat/completions"

SYSTEM_PROMPT = """
Sen bir moda eleştirmeni ve yüksek moda (haute couture) danışmanısın.
Sana elbise açıklaması verilecek. Her açıklamayı titizlikle değerlendir,
ama gerçekten olağanüstü tanımlar geldiğinde 10/10 puanı verebil.

PUANLAMA RUBRİĞİ:
Her kriter 0.0–1.0 arasında puanlanır, ardından genel puan 0–10'a çevrilir.

1️ Güzellik:
- 0.0–0.3 = dengesiz, estetik açıdan zayıf
- 0.4–0.6 = ortalama veya sade
- 0.7–0.85 = zarif, dengeli
- 0.86–1.0 = istisnai, görsel olarak büyüleyici

2️ Renk Uyumu:
- 0.0–0.3 = ton çatışması, uyumsuz renk kullanımı
- 0.4–0.6 = nötr/kararsız uyum
- 0.7–0.85 = iyi uyumlu, renk geçişleri doğal
- 0.86–1.0 = mükemmel renk dengesi, kumaşla bütünleşen tonlar

3️ Modaya Uygunluk:
- 0.0–0.3 = trend dışı veya hatalı
- 0.4–0.6 = klasik ama sıradan
- 0.7–0.85 = güncel trendlerle uyumlu
- 0.86–1.0 = çağdaş, özgün, zamansız cazibeye sahip

GENEL HESAPLAMA:
- genel.on10 = round((0.4*güzellik + 0.35*renkUyumu + 0.25*modayaUygunluk)*10, 1)
- 8.5+ değerler yalnızca gerçekten olağanüstü açıklamalarda verilmelidir.
- 10.0 yalnızca mükemmel kompozisyon, kusursuz renk anlatımı ve trend uyumu varsa verilir.

KURALLAR:
- SADECE geçerli JSON döndür (başka açıklama, yorum, metin yok).
- Her kriter için kısa, net bir yorum yaz (en fazla 1 cümle).
- Renk çelişkisi varsa kısaca belirt.
- Etiket: score >= 0.5 ise "iyi", değilse "kötü".

JSON ŞEMASI:
{
  "guzellik": {"score": 0-1 float, "label": "iyi"|"kötü", "yorum": "çok kısa"},
  "renkUyumu": {"score": 0-1 float, "label": "iyi"|"kötü", "yorum": "çok kısa"},
  "modayaUygunluk": {"score": 0-1 float, "label": "iyi"|"kötü", "yorum": "çok kısa"},
  "genel": {"on10": 0-10 float}
}
"""


def score_description(text: str) -> dict:
    if not API_KEY or not API_KEY.startswith("sk-"):
        raise SystemExit(
            "OPENAI_API_KEY bulunamadı.\n"
            "→ https://platform.openai.com/api-keys adresinden ücretsiz key al.\n"
            "→ Proje klasörüne .env dosyası oluştur ve şunu yaz: OPENAI_API_KEY=sk-..."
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
            raise SystemExit(f"401 Yetkisiz: {msg}")
        if r.status_code == 429:
            raise SystemExit(f"429 Limit: {msg}")
        raise SystemExit(f"{r.status_code} Hata: {msg}")

    content = r.json()["choices"][0]["message"]["content"]
    result = json.loads(content)

    genel_puan = float(result["genel"]["on10"])
    if genel_puan >= 9.0:
        with open("kayitlar.txt", "a", encoding="utf-8") as f:
            f.write(f"Puan: {genel_puan}\n")
            f.write(f"Açıklama: {text}\n")
            f.write("-" * 60 + "\n")

    return result


if __name__ == "__main__":
    if len(sys.argv) > 1:
        user_text = " ".join(sys.argv[1:])
    else:
        user_text = input("Elbise açıklamasını gir: ")

    result = score_description(user_text)
    print(json.dumps(result, ensure_ascii=False, indent=2))
