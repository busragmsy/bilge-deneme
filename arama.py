"""Arama testi: Bilge embedding (anlamla) vs BM25 (kelimeyle). Sunucu: llama-server --embedding, port 8091."""
import json, math, re, sys, urllib.request, time
sys.stdout.reconfigure(encoding="utf-8")
from veri import BELGELER, SORULAR, CEVAPSIZ
import os
MODEL = os.environ.get("MODEL", "bilge")
ONEK = "" if MODEL == "bge" else "Yönerge: Bir soru verildiğinde, soruyu yanıtlayan pasajları getirin\nSorgu: "

def gom(metinler):
    req = urllib.request.Request("http://127.0.0.1:8091/v1/embeddings",
        json.dumps({"input": metinler}).encode(), {"Content-Type": "application/json"})
    return [d["embedding"] for d in json.load(urllib.request.urlopen(req))["data"]]

def kucuk(s): return s.replace("I", "ı").replace("İ", "i").lower()
def kelimeler(s, kok=0):
    k = re.findall(r"\w+", kucuk(s))
    return [w[:kok] if kok else w for w in k]

def bm25(sorgu, kok=0, k1=1.5, b=0.75):
    ids = list(BELGELER); dok = {i: kelimeler(BELGELER[i], kok) for i in ids}
    ort = sum(map(len, dok.values())) / len(ids)
    df = {}
    for t in dok.values():
        for w in set(t): df[w] = df.get(w, 0) + 1
    p = {}
    for i in ids:
        s = 0
        for w in kelimeler(sorgu, kok):
            f = dok[i].count(w)
            if f: s += math.log(1 + (len(ids) - df[w] + .5) / (df[w] + .5)) * f * (k1 + 1) / (f + k1 * (1 - b + b * len(dok[i]) / ort))
        p[i] = s
    return sorted(ids, key=lambda i: -p[i])

ids = list(BELGELER)
t0 = time.time(); D = gom([BELGELER[i] for i in ids]); t_dok = time.time() - t0
Q = gom([ONEK + q for q, _ in SORULAR] + [ONEK + q for q in CEVAPSIZ])
def sirala(v): return sorted(((sum(a*b for a, b in zip(v, d)), i) for d, i in zip(D, ids)), reverse=True)

sonuc = {"bilge": [0, 0], "bm25": [0, 0], "bm25_kok5": [0, 0]}; satirlar = []
for (q, dogru), v in zip(SORULAR, Q):
    s = sirala(v); b = [i for _, i in s]
    r = {"bilge": b, "bm25": bm25(q), "bm25_kok5": bm25(q, 5)}
    for k, l in r.items():
        sonuc[k][0] += l[0] == dogru; sonuc[k][1] += dogru in l[:3]
    satirlar.append({"soru": q, "dogru": dogru, "bilge": b[:3], "skor": round(s[0][0], 3),
                     "bm25": r["bm25"][:3], "bm25_kok5": r["bm25_kok5"][:3]})
cevapsiz = [{"soru": q, "en_yakin": sirala(v)[0][1], "skor": round(sirala(v)[0][0], 3)} for q, v in zip(CEVAPSIZ, Q[len(SORULAR):])]
n = len(SORULAR)
print(f"30 belge gömme süresi: {t_dok:.2f} sn")
for k, (a, b) in sonuc.items(): print(f"{(MODEL if k=="bilge" else k):10s} ilk sırada doğru: {a}/{n}   ilk 3'te: {b}/{n}")
print("\nBilge'nin ıskaladıkları:")
for s in satirlar:
    if s["bilge"][0] != s["dogru"]: print(" ", s)
print("\nBM25'in ıskalayıp Bilge'nin bildiği:", sum(1 for s in satirlar if s["bilge"][0]==s["dogru"] and s["bm25_kok5"][0]!=s["dogru"]))
print("Doğru bulunan sorularda en yüksek skor (ort/min):", round(sum(s["skor"] for s in satirlar)/n,3), min(s["skor"] for s in satirlar))
print("Cevapsız sorular:", cevapsiz)
json.dump({"ozet": sonuc, "satirlar": satirlar, "cevapsiz": cevapsiz}, open(f"sonuc_arama{'_'+MODEL if MODEL!='bilge' else ''}.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
