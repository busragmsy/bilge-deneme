# TÜBİTAK Bilge'yi 8 GB'lık laptopta denemek — kodlar ve sorular

"Bilge'yi denedim" videosunun deney dosyaları. **116 soruluk küçük bir deneme, ölçüm değil.** Belgeler ve sorular uydurma bir üniversitenin yönetmeliği; sorular sonuçlar görülmeden önce yazıldı (`veri.py`, SHA-256: `veri.sha256`).

Built with Bilge — https://bilge.gov.tr/license

## Modeller (topluluk dönüştürmeleri, TÜBİTAK'ın resmî dosyaları değil, TÜBİTAK onaylamadı)
| Ne | Hugging Face | Dosya |
|---|---|---|
| Bilge 9B base (4 bit) | `risorc/risorc-Bilge-9B-GGUF-stock` | `risorc-Bilge-9B-Q4_K_M.gguf` |
| Kıvılcım (topluluğun sohbet sürümü) | `merterbak/Kivilcim-Bilge-9B-Instruct-TR-GGUF` | `Kivilcim-Bilge-9B-Instruct-TR-Q4_K_M.gguf` |
| Bilge arama (embedding) 1B | `risorc/risorc-Bilge-embedding-1B-GGUF-stock` | `risorc-Bilge-embedding-1B-Q8_0.gguf` |
| Karşılaştırma: BGE-M3 | `gpustack/bge-m3-GGUF` | `bge-m3-Q8_0.gguf` |

## Çalıştırma (Windows, llama.cpp — https://github.com/ggml-org/llama.cpp/releases)
```powershell
# arama modeli (port 8091)
llama-server.exe -m risorc-Bilge-embedding-1B-Q8_0.gguf --embedding --pooling mean -ngl 99 -c 8192 --host 127.0.0.1 --port 8091
# yazı modeli (port 8092); Kıvılcım için --jinja ekle
llama-server.exe -m risorc-Bilge-9B-Q4_K_M.gguf -ngl 99 -c 8192 --host 127.0.0.1 --port 8092
```
Ekran kartın yoksa `-ngl 99`'u kaldır (yalnız işlemci, daha yavaş).

## Dosyalar
- `veri.py`, `veri2.py`: 30 belge, sorular, beklenen cevaplar
- `arama.py`, `ara.py`: arama testi (Bilge / BGE-M3 / kelime araması)
- `uret.py`, `tur2.py`: sohbet, Türkçe yazım, duygu, dekont ve "belgeden cevap" testleri
- `sonuc_*.json`: ham çıktılar

```powershell
python arama.py
python uret.py      # ayrıntı dosyanın başında
python tur2.py emb  # emb | uret base|kivilcim | token | baglam kivilcim
```
Python 3.10+; ek paket gerekmez (yalnız standart kütüphane).
