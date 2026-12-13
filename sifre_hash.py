"""
TrendCoder lisans araci — auth_keys.json'a sifreyi DUZ YAZI yerine hash olarak yazar.

Kullanim (PyCharm terminali):
  python sifre_hash.py ekle     -> yeni musteri: kullanici adi, sifre, gun sorar, eklenecek satiri yazar
  python sifre_hash.py donustur -> mevcut auth_keys.json'daki herkese "lisans_hash" ekler
                                   (duz "lisans" GECIS icin kalir; tum musteriler 4.1'e gecince
                                    'python sifre_hash.py temizle' ile silinir)
  python sifre_hash.py temizle  -> duz "lisans" alanlarini siler (sadece hepsi 4.1+ kullaninca!)
"""
import hashlib, json, sys, datetime, secrets

DOSYA = "auth_keys.json"


def sifre_hash(kadi, sifre):
    return hashlib.sha256(f"tc4|{kadi.strip().lower()}|{sifre.strip()}".encode("utf-8")).hexdigest()


def oku():
    with open(DOSYA, encoding="utf-8") as f:
        return json.load(f)


def yaz(d):
    with open(DOSYA, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=2)
    print(f"{DOSYA} kaydedildi. GitHub'a yuklemeyi unutma.")


komut = sys.argv[1] if len(sys.argv) > 1 else "ekle"

if komut == "ekle":
    kadi = input("Kullanici adi: ").strip().lower()
    sifre = input("Sifre (bos birak = otomatik uret): ").strip() or secrets.token_hex(4)
    gun = int(input("Kac gun (7 / 30): ").strip() or "30")
    bitis = (datetime.date.today() + datetime.timedelta(days=gun)).isoformat()
    kayit = {"lisans_hash": sifre_hash(kadi, sifre), "bitis": bitis, "plan": "standart"}
    try:
        d = oku()
        d[kadi] = kayit
        yaz(d)
    except FileNotFoundError:
        print("auth_keys.json bu klasorde yok; su satiri elle ekle:")
        print(json.dumps({kadi: kayit}, indent=2))
    print(f"\nMUSTERIYE GONDER →  kullanici: {kadi}   sifre: {sifre}   bitis: {bitis}")

elif komut == "donustur":
    d = oku()
    n = 0
    for kadi, k in d.items():
        if isinstance(k, dict) and k.get("lisans") and not k.get("lisans_hash"):
            k["lisans_hash"] = sifre_hash(kadi, str(k["lisans"]))
            n += 1
    yaz(d)
    print(f"{n} kayda lisans_hash eklendi.")

elif komut == "temizle":
    d = oku()
    n = 0
    for k in d.values():
        if isinstance(k, dict) and k.get("lisans_hash") and "lisans" in k:
            del k["lisans"]
            n += 1
    yaz(d)
    print(f"{n} kayittan duz sifre silindi.")
else:
    print(__doc__)
