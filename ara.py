"""Bilge ile anlamla arama: soru yaz, en yakın 3 belgeyi gör. Çıkmak için boş satır.
Önce arama modeli sunucusu açık olmalı (DEMO.md, adım 1)."""
import json, sys, urllib.request
sys.stdout.reconfigure(encoding="utf-8")
from veri import BELGELER
ONEK = "Yönerge: Bir soru verildiğinde, soruyu yanıtlayan pasajları getirin\nSorgu: "
def gom(x):
    r = urllib.request.Request("http://127.0.0.1:8091/v1/embeddings", json.dumps({"input": x}).encode(), {"Content-Type": "application/json"})
    return [d["embedding"] for d in json.load(urllib.request.urlopen(r))["data"]]
ids = list(BELGELER); D = gom([BELGELER[i] for i in ids])
print(f"{len(ids)} belge hazır. Sorunu yaz (çıkmak için Enter):")
while True:
    try: q = input("\nSoru > ").strip()
    except EOFError: break
    if not q: break
    v = gom([ONEK + q])[0]
    for s, i in sorted(((sum(a*b for a, b in zip(v, d)), i) for d, i in zip(D, ids)), reverse=True)[:3]:
        print(f"  {s:.2f}  [{i}] {BELGELER[i][:110]}…")
