import json
import re
import random
from pathlib import Path
from deep_translator import GoogleTranslator
from scorer2 import score_description

BASE_DIR = Path(__file__).parent
DATA_FILE = BASE_DIR / "abiye-data.json"
OUTPUT_FILE = BASE_DIR / "New_Dress.txt"
RECORDS_FILE = BASE_DIR / "records.txt"


def load_data() -> list:
    raw_data = DATA_FILE.read_bytes()
    clean_data = re.sub(rb'[\x00-\x1f\x7f]', b'', raw_data)
    data = json.loads(clean_data.decode('utf-8'))
    return data['elbiseler']


def pick_field(elbiseler: list, field: str) -> tuple[str, int]:
    index = random.randint(0, len(elbiseler) - 1)
    return elbiseler[index][field], int(elbiseler[index]["başlık"])


def translate(text: str) -> str:
    """Translates Turkish dress description to English using Google Translate."""
    return GoogleTranslator(source="tr", target="en").translate(text)


def run():
    try:
        elbiseler = load_data()

        renk_ve_kumas, idx_a = pick_field(elbiseler, "renkVeKumaş")
        kesim_ve_stil, idx_b = pick_field(elbiseler, "kesimVeStil")
        suslemeler,    idx_c = pick_field(elbiseler, "süslemeler")
        genel_gorunum, idx_d = pick_field(elbiseler, "genelGörünüm")

        model_tr = [renk_ve_kumas, kesim_ve_stil, suslemeler, genel_gorunum]

        print(f"\n[+] Selected indexes → Color:{idx_a}  Cut:{idx_b}  Embellishment:{idx_c}  General:{idx_d}\n")
        print("[+] Translating to English...\n")

        model_en = [translate(line) for line in model_tr]

        print("[+] New dress generated:\n")
        for line in model_en:
            print(" •", line)

        with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
            for line in model_en:
                f.write(line + "\n")

        full_description = " ".join(model_en)
        print("\n[+] Scoring...\n")
        result = score_description(full_description)

        print(json.dumps(result, ensure_ascii=False, indent=2))

        score = float(result["genel"]["on10"])
        if score >= 9.0:
            with open(RECORDS_FILE, "a", encoding="utf-8") as f:
                f.write(f"Score: {score}\n")
                f.write(f"Description: {full_description}\n")
                f.write("-" * 60 + "\n")

    except UnicodeDecodeError as e:
        print(f"UnicodeDecodeError: {e}")
    except json.JSONDecodeError as e:
        print(f"JSONDecodeError: {e}")
    except StopIteration:
        print("Error: Title not found in JSON.")


if __name__ == "__main__":
    run()
