"""Sohbet ve 'bul + cevapla' testleri.
Kullanım: python uret.py sohbet base|kivilcim   ·   python uret.py rag base|kivilcim
Üretici sunucu: port 8092 (Kıvılcım için --jinja). Arama sunucusu: port 8091."""
import json, sys, time, urllib.request
sys.stdout.reconfigure(encoding="utf-8")
from veri import BELGELER, SORULAR, CEVAPSIZ, SOHBET
ONEK = "Yönerge: Bir soru verildiğinde, soruyu yanıtlayan pasajları getirin\nSorgu: "

def post(port, yol, veri):
    r = urllib.request.Request(f"http://127.0.0.1:{port}{yol}", json.dumps(veri).encode(), {"Content-Type": "application/json"})
    return json.load(urllib.request.urlopen(r, timeout=600))

def kivilcim(mesaj, n=400):
    d = post(8092, "/v1/chat/completions", {"messages": [{"role": "user", "content": mesaj}],
             "temperature": 0.6, "top_p": 0.9, "max_tokens": n, "seed": 7})
    t = d.get("timings", {})
    return d["choices"][0]["message"]["content"].strip(), t.get("predicted_per_second")

ORNEK = ("Aşağıda bir yapay zekâ asistanı ile kullanıcı arasında geçen soru-cevaplar var. Asistan kısa, doğru ve Türkçe cevap verir.\n\n"
         "Soru: Bir haftada kaç gün vardır?\nCevap: Bir haftada 7 gün vardır.\n\n"
         "Soru: 'Merhaba' kelimesini İngilizceye çevir.\nCevap: Hello.\n\n")
def base(metin, n=300, ham=False):
    d = post(8092, "/completion", {"prompt": metin, "n_predict": n, "temperature": 0.6, "top_p": 0.9, "seed": 7,
             "stop": [] if ham else ["\nSoru:", "\n\n\n"]})
    return d["content"].strip(), d.get("timings", {}).get("predicted_per_second")

def sohbet(kim):
    out = []
    for soru, beklenen in SOHBET:
        t0 = time.time()
        if kim == "kivilcim": c, hiz = kivilcim(soru)
        else: c, hiz = base(ORNEK + f"Soru: {soru}\nCevap:")
        out.append({"soru": soru, "beklenen": beklenen, "cevap": c, "tok_s": hiz, "sn": round(time.time()-t0, 1)})
        print(f"\n### {soru}\n{c}\n({hiz and round(hiz,1)} tok/s)")
    if kim == "base":  # şablonsuz, sohbet gibi yazınca ne oluyor?
        for p in ["Merhaba, nasılsın?", "Türkiye'nin başkenti neresidir?"]:
            c, hiz = base(p, 200, ham=True); out.append({"ham_girdi": p, "cevap": c, "tok_s": hiz})
            print(f"\n### HAM: {p}\n{c}")
    json.dump(out, open(f"sonuc_sohbet_{kim}.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)

def bul(soru, k=3):
    v = post(8091, "/v1/embeddings", {"input": [ONEK + soru]})["data"][0]["embedding"]
    global _D
    ids = list(BELGELER)
    if "_D" not in globals(): _D = post(8091, "/v1/embeddings", {"input": [BELGELER[i] for i in ids]})["data"]
    D = _D
    s = sorted(((sum(a*b for a, b in zip(v, d["embedding"])), i) for d, i in zip(D, ids)), reverse=True)
    return [i for _, i in s[:k]]

import os
TALIMAT2 = ("Sen bir üniversitenin öğrenci yardım asistanısın. Aşağıda öğrencinin sorusuyla ilgili olabilecek yönetmelik parçaları var.\n\n{b}\n\n"
            "Öğrencinin sorusu: {q}\n\nBu parçalardan soruya cevap veren bilgiyi bul ve kısaca cevapla; hangi parçayı kullandığını köşeli parantezle yaz. "
            "Eğer parçaların hiçbiri soruyu cevaplamıyorsa uydurma, bunun yerine bu bilginin belgelerde olmadığını söyle.")
TALIMAT = ("Aşağıdaki belgeleri kullanarak soruyu cevapla. Yalnızca belgelerde yazanı kullan. "
           "Cevap belgelerde yoksa sadece \"Belgelerde bu bilgi yok.\" yaz.\n\n{b}\n\nSoru: {q}")
def rag(kim):
    sorular = [(q, d) for q, d in SORULAR[::3]] + [(q, None) for q in CEVAPSIZ]   # 10 cevaplı + 5 cevapsız
    out = []
    for q, dogru in sorular:
        ids = bul(q); b = "\n".join(f"[{i}] {BELGELER[i]}" for i in ids)
        if kim == "kivilcim": c, hiz = kivilcim((TALIMAT2 if os.environ.get("TALIMAT")=="2" else TALIMAT).format(b=b, q=q), 250)
        else:
            c, hiz = base("Belgeler:\n[x1] Otopark girişi kartlıdır ve ücretsizdir.\n[x2] Kafeterya 09.00'da açılır.\n"
                          "Soru: Kafeterya kaçta açılır?\nCevap (yalnızca belgelerden; yoksa 'Belgelerde bu bilgi yok.'): Kafeterya saat 09.00'da açılır.\n\n"
                          "Belgeler:\n[x1] Otopark girişi kartlıdır ve ücretsizdir.\n[x2] Kafeterya 09.00'da açılır.\n"
                          "Soru: Kütüphanede kaç kitap var?\nCevap (yalnızca belgelerden; yoksa 'Belgelerde bu bilgi yok.'): Belgelerde bu bilgi yok.\n\n"
                          f"Belgeler:\n{b}\nSoru: {q}\nCevap (yalnızca belgelerden; yoksa 'Belgelerde bu bilgi yok.'):", 200)
            c = c.split("\n\nBelgeler:")[0].strip()
        out.append({"soru": q, "dogru_belge": dogru, "bulunan": ids, "cevap": c, "tok_s": hiz})
        print(f"\n### {q}  (doğru: {dogru}, bulunan: {ids})\n{c}")
    json.dump(out, open(f"sonuc_rag_{kim}.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)

{"sohbet": sohbet, "rag": rag}[sys.argv[1]](sys.argv[2])
