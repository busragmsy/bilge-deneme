"""İkinci tur: python tur2.py emb | uret base|kivilcim | token | baglam kivilcim"""
import json, re, sys, time, urllib.request
sys.stdout.reconfigure(encoding="utf-8")
from veri import BELGELER, SORULAR
from veri2 import *
import os
MODEL = os.environ.get("MODEL", "bilge")
ARA = "Yönerge: Bir soru verildiğinde, soruyu yanıtlayan pasajları getirin\nSorgu: "
BENZ = "Yönerge: Anlamsal olarak benzer metni getirin\nSorgu: "
SINIF = "Yönerge: Verilen metni sınıflandırın\nSorgu: "
def post(port, yol, v):
    r = urllib.request.Request(f"http://127.0.0.1:{port}{yol}", json.dumps(v).encode(), {"Content-Type": "application/json"})
    return json.load(urllib.request.urlopen(r, timeout=900))
if MODEL == "bge": ARA = BENZ = SINIF = ""
def gom(x): return [d["embedding"] for d in post(8091, "/v1/embeddings", {"input": x})["data"]]
def cos(a, b): return sum(x*y for x, y in zip(a, b))
S = {}

def emb():
    ids = list(BELGELER); D = gom([BELGELER[i] for i in ids])
    # A çapraz dil
    Q = gom([ARA + q for q, _ in INGILIZCE]); a1 = a3 = 0; satir = []
    for (q, d), v in zip(INGILIZCE, Q):
        s = [i for _, i in sorted(((cos(v, x), i) for x, i in zip(D, ids)), reverse=True)]
        a1 += s[0] == d; a3 += d in s[:3]; satir.append((q, d, s[:3]))
    print(f"A · İngilizce soru → Türkçe belge: ilk sırada {a1}/10, ilk 3'te {a3}/10")
    for x in satir:
        if x[2][0] != x[1]: print("   ıska:", x)
    S["A"] = {"ilk": a1, "ilk3": a3, "satir": satir}
    # B eş bulma
    cum = [c for e in ESLER for c in e]; V = gom([BENZ + c for c in cum]); b = 0; isk = []
    for i, v in enumerate(V):
        j = max((k for k in range(len(V)) if k != i), key=lambda k: cos(v, V[k]))
        ok = j == (i ^ 1); b += ok
        if not ok: isk.append((cum[i], cum[j]))
    print(f"B · Aynı anlamdaki eşini bulma: {b}/20"); [print("   ıska:", x) for x in isk]
    S["B"] = {"dogru": b, "iska": isk}
    # C duygu: etiket ortalamasına yakınlık (4 örnek)
    E = gom([SINIF + t for t, _ in DUYGU_ORNEK]); T = gom([SINIF + t for t, _ in DUYGU_TEST])
    mer = {}
    for (t, l), v in zip(DUYGU_ORNEK, E): mer.setdefault(l, []).append(v)
    mer = {l: [sum(c)/len(c) for c in zip(*vs)] for l, vs in mer.items()}
    c = 0; isk = []
    for (t, l), v in zip(DUYGU_TEST, T):
        p = max(mer, key=lambda k: cos(v, mer[k])); c += p == l
        if p != l: isk.append((t, l, p))
    print(f"C · Duygu (yalnız 4 örnekle, arama modeli): {c}/16"); [print("   ıska:", x) for x in isk]
    S["C_emb"] = {"dogru": c, "iska": isk}
    json.dump(S, open(f"sonuc_tur2_emb_{MODEL}.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)

def sor(kim, istem, n=200, ornek=None):
    if kim == "kivilcim":
        d = post(8092, "/v1/chat/completions", {"messages": [{"role": "user", "content": istem}], "temperature": 0.2, "max_tokens": n, "seed": 7})
        return d["choices"][0]["message"]["content"].strip()
    d = post(8092, "/completion", {"prompt": ornek + istem, "n_predict": n, "temperature": 0.2, "seed": 7, "stop": ["\n"]})
    return d["content"].strip()

def uret(kim):
    out = {}
    # C duygu
    ornek = "".join(f"Yorum: {t}\nDuygu: {l}\n\n" for t, l in DUYGU_ORNEK)
    c = 0; isk = []
    for t, l in DUYGU_TEST:
        istem = (f"Yorum: {t}\nDuygu:" if kim == "base" else f"Aşağıdaki öğrenci yorumunun duygusu olumlu mu olumsuz mu? Yalnız 'olumlu' ya da 'olumsuz' yaz.\n\nYorum: {t}")
        r = sor(kim, istem, 8, ornek).lower(); p = "olumsuz" if "olumsuz" in r else ("olumlu" if "olumlu" in r else r)
        c += p == l
        if p != l: isk.append((t, l, r))
    print(f"C · Duygu ({kim}): {c}/16"); [print("   ıska:", x) for x in isk]; out["C"] = {"dogru": c, "iska": isk}
    # D yazım
    ornek = ("Cümle: Okula bende gideceğim.\nDüzeltilmiş: Okula ben de gideceğim.\n\n"
             "Cümle: Bugün hava çok güzel.\nDüzeltilmiş: Bugün hava çok güzel.\n\n")
    c = 0; satir = []
    for t, dogru in YAZIM:
        istem = (f"Cümle: {t}\nDüzeltilmiş:" if kim == "base" else f"Aşağıdaki cümlede Türkçe yazım hatası varsa düzelt; yoksa aynen yaz. Yalnız cümleyi yaz.\n\n{t}")
        r = sor(kim, istem, 40, ornek).split("\n")[0].strip().strip('"')
        ok = r.rstrip(".") == dogru.rstrip("."); c += ok; satir.append((t, dogru, r, ok))
    print(f"D · Yazım düzeltme ({kim}): {c}/10"); [print("   ", x) for x in satir if not x[3]]; out["D"] = {"dogru": c, "satir": satir}
    # E bilgi çıkarma
    ornek = ('Metin: Gönderen: Ali Er · Alıcı: Okul Kantini · 45 TL · 01.01.2026\nJSON: {"tarih": "01.01.2026", "gonderen": "Ali Er", "alici": "Okul Kantini", "tutar": "45 TL"}\n\n'
             'Metin: Yeni yıl kampanyası başladı!\nJSON: {"tarih": null, "gonderen": null, "alici": null, "tutar": null}\n\n')
    alan = 0; satir = []
    for t, beklenen in DEKONT:
        istem = (f"Metin: {t}\nJSON:" if kim == "base" else
                 'Aşağıdaki metinden tarih, gonderen, alici, tutar alanlarını çıkar. Yalnız JSON yaz; metinde olmayan alan null olsun.\n\n' + t)
        r = sor(kim, istem, 120, ornek)
        m = re.search(r"\{.*\}", r, re.S)
        try: j = json.loads(m.group(0)) if m else {}
        except Exception: j = {}
        n = sum(1 for k, v in beklenen.items() if (j.get(k) or None) == v); alan += n; satir.append((t[:50], beklenen, j or r[:150], n))
    print(f"E · Dekont alanları ({kim}): {alan}/20"); [print("   ", x) for x in satir if x[3] < 4]; out["E"] = {"dogru": alan, "satir": satir}
    json.dump(out, open(f"sonuc_tur2_{kim}.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)

def token():
    p = PARAGRAF; kel = len(p.split())
    t = post(8092, "/tokenize", {"content": p, "with_pieces": True})["tokens"]
    print(f"F · {kel} kelime → {len(t)} token = kelime başına {len(t)/kel:.2f}")
    print("   parçalar:", " | ".join(x["piece"] for x in t[:40]))
    json.dump({"kelime": kel, "token": len(t), "parca": [x["piece"] for x in t]}, open("sonuc_tur2_token.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)

def baglam(kim):
    """Arama yok: 30 belgenin hepsi tek seferde modele verilir."""
    tum = "\n".join(f"[{i}] {b}" for i, b in BELGELER.items())
    out = []; t0 = time.time()
    for q, d in SORULAR[::3]:
        istem = ("Sen bir üniversitenin öğrenci yardım asistanısın. Aşağıda yönetmelik parçaları var.\n\n" + tum +
                 f"\n\nÖğrencinin sorusu: {q}\n\nParçalardan soruya cevap veren bilgiyi bul ve kısaca cevapla; hangi parçayı kullandığını köşeli parantezle yaz. Cevap parçalarda yoksa bunu söyle.")
        r = sor(kim, istem, 200); out.append({"soru": q, "dogru": d, "cevap": r}); print(f"\n### {q} ({d})\n{r}")
    print(f"\nsüre: {time.time()-t0:.0f} sn, istem ~{len(post(8092,'/tokenize',{'content':tum})['tokens'])} token belge")
    json.dump(out, open(f"sonuc_tur2_baglam_{kim}.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)

f = {"emb": emb, "uret": uret, "token": token, "baglam": baglam}[sys.argv[1]]
f(*sys.argv[2:])
