import json
import re
import random
from pathlib import Path
from scorer import score_description

BASE_DIR = Path(__file__).parent
DATA_FILE = BASE_DIR / "abiye-data.json"
OUTPUT_FILE = BASE_DIR / "Yeni_Abiye.txt"


def load_data() -> list:
    raw_data = DATA_FILE.read_bytes()
    clean_data = re.sub(rb'[\x00-\x1f\x7f]', b'', raw_data)
    data = json.loads(clean_data.decode('utf-8'))
    return data['elbiseler']


def pick_field(elbiseler: list, field: str) -> tuple[str, int]:
    index = random.randint(0, len(elbiseler) - 1)
    return elbiseler[index][field], int(elbiseler[index]["başlık"])


def run():
    try:
        elbiseler = load_data()

        renk_ve_kumas,   idx_a = pick_field(elbiseler, "renkVeKumaş")
        kesim_ve_stil,   idx_b = pick_field(elbiseler, "kesimVeStil")
        suslemeler,      idx_c = pick_field(elbiseler, "süslemeler")
        genel_gorunum,   idx_d = pick_field(elbiseler, "genelGörünüm")

        model = [renk_ve_kumas, kesim_ve_stil, suslemeler, genel_gorunum]

        print(f"\n[+] Seçilen indeksler → Renk:{idx_a}  Kesim:{idx_b}  Süsleme:{idx_c}  Genel:{idx_d}\n")

        with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
            for satir in model:
                f.write(satir + "\n")

        print("[+] Yeni abiye oluşturuldu:\n")
        for satir in model:
            print(" •", satir)

        # Puanlama
        tam_aciklama = " ".join(model)
        print("\n[+] Puanlanıyor...\n")
        sonuc = score_description(tam_aciklama)

        import json as _json
        print(_json.dumps(sonuc, ensure_ascii=False, indent=2))

    except UnicodeDecodeError as e:
        print(f"UnicodeDecodeError: {e}")
    except json.JSONDecodeError as e:
        print(f"JSONDecodeError: {e}")
    except StopIteration:
        print("Hata: Belirtilen başlık JSON'da bulunamadı.")


if __name__ == "__main__":
    run()
