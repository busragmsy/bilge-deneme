# İkinci tur deneme verisi. Sonuçlar görülmeden önce yazıldı: 2026-12-15. Hepsi uydurma.

# A · Çapraz dil: İngilizce soru, Türkçe belge (veri.BELGELER)
INGILIZCE = [
 ("What GPA do I need to transfer from another university?", "d01"),
 ("How many days is the mandatory internship?", "d03"),
 ("What time does the library close on weekends?", "d05"),
 ("What happens if I return a library book late?", "d06"),
 ("How many classes can I miss before I am banned from the final exam?", "d09"),
 ("I missed an exam because I was sick. Can I take it later?", "d11"),
 ("I think my exam was graded wrong. What should I do?", "d13"),
 ("I want to study in Europe for a semester.", "d16"),
 ("Can my friend visit me in the dorm?", "d19"),
 ("I forgot my wifi password.", "d20"),
]

# B · Aynı şeyi soran iki farklı cümle: her soru kendi eşini bulmalı (20 cümle içinde)
ESLER = [
 ("Final sınavına hangi durumda giremem?", "Devamsızlık yüzünden sınava alınmamak mümkün mü?"),
 ("Kitabı geç getirirsem ceza var mı?", "Ödünç aldığım kitabın süresi geçerse ne olur?"),
 ("Bursum neden kesilir?", "Burs hangi durumda iptal edilir?"),
 ("Yemek kartıma nasıl para yüklerim?", "Yemekhane kartının bakiyesini nereden doldururum?"),
 ("Kaydımı dondurabilir miyim?", "Bir dönem okula ara vermek mümkün mü?"),
 ("Notuma itiraz etmek istiyorum.", "Sınav puanımın yeniden incelenmesini nasıl isterim?"),
 ("Servis hafta sonu çalışıyor mu?", "Cumartesi kampüse ring var mı?"),
 ("Havuz ücretli mi?", "Yüzme havuzunu kullanmak için para ödenir mi?"),
 ("Diplomam ne zaman hazır olur?", "Mezun olduktan kaç ay sonra diplomamı alırım?"),
 ("Psikoloğa nasıl randevu alırım?", "Danışmanlık merkezinden görüşme talebi nereden yapılır?"),
]

# C · Duygu: öğrenci yorumları (olumlu/olumsuz). Etiketli 4 örnek + 16 test
DUYGU_ORNEK = [("Yemekhanenin yemekleri gerçekten çok lezzetliydi, ellerine sağlık.", "olumlu"),
               ("Servis yine yarım saat gecikti, derse geç kaldım.", "olumsuz"),
               ("Kütüphane çalışanları çok yardımcı oldu, kitabı hemen buldum.", "olumlu"),
               ("Kayıt sistemi sürekli çöküyor, kimse de cevap vermiyor.", "olumsuz")]
DUYGU_TEST = [
 ("Hocamız konuyu o kadar güzel anlattı ki ilk kez anladım.", "olumlu"),
 ("Yurt odası buz gibiydi, bütün gece üşüdüm.", "olumsuz"),
 ("Kablosuz ağ bu dönem uçuyor, hiç kopmadı.", "olumlu"),
 ("Staj defterimi teslim ettim ama haftalardır ses yok.", "olumsuz"),
 ("Spor salonu yenilenmiş, aletler pırıl pırıl.", "olumlu"),
 ("Not itirazıma bir ay sonra cevap geldi, o da yanlış.", "olumsuz"),
 ("Kulüp etkinliği harikaydı, yeni arkadaşlar edindim.", "olumlu"),
 ("Danışmanıma üç kez mail attım, bir kez bile dönmedi.", "olumsuz"),
 ("Fena değil diyeceğim ama değil, berbattı.", "olumsuz"),
 ("Beklemediğim kadar iyi geçti, çok şaşırdım.", "olumlu"),
 ("Bu kadar kötü bir sınav organizasyonu görmedim.", "olumsuz"),
 ("Hiç pişman değilim bu bölümü seçtiğime.", "olumlu"),
 ("Kantin pahalı ama en azından temiz.", "olumlu"),
 ("Hoca iyi niyetli ama anlatımı karışık, hiçbir şey anlamadık.", "olumsuz"),
 ("Kampüs bahçesi baharda gerçekten görülmeye değer.", "olumlu"),
 ("Harç parası yatırdım, sistem hâlâ borçlu gösteriyor.", "olumsuz"),
]

# D · Türkçe yazım düzeltme (ayrı/bitişik de-da, ki, mi; hatasız cümle de var)
YAZIM = [
 ("Bende seninle gelmek istiyorum.", "Ben de seninle gelmek istiyorum."),
 ("Kitabı masanın üstünde unutmuşum.", "Kitabı masanın üstünde unutmuşum."),
 ("Okulda çok eğlendik, sende gelseydin.", "Okulda çok eğlendik, sen de gelseydin."),
 ("Biliyorumki yarın sınav var.", "Biliyorum ki yarın sınav var."),
 ("Yarın gelecekmisin?", "Yarın gelecek misin?"),
 ("Evdeki hesap çarşıya uymaz.", "Evdeki hesap çarşıya uymaz."),
 ("Öğretmende bu konuyu bilmiyordu.", "Öğretmen de bu konuyu bilmiyordu."),
 ("Sınavı geçtim mi bilmiyorum.", "Sınavı geçtim mi bilmiyorum."),
 ("Herşey yolunda gibi görünüyor.", "Her şey yolunda gibi görünüyor."),
 ("Toplantı yarın saat üçde başlayacak.", "Toplantı yarın saat üçte başlayacak."),
]

# E · Bilgi çıkarma: dekont metninden alanlar
DEKONT = [
 ("ÖRNEK BANKASI · EFT DEKONTU · İşlem tarihi: 03.12.2026 · Gönderen: Ayşe Demir · Alıcı: Kuzey Kırtasiye Ltd. Şti. · Tutar: 1.250,00 TL · Açıklama: Fatura no A-2291 ödemesi",
  {"tarih": "03.12.2026", "gonderen": "Ayşe Demir", "alici": "Kuzey Kırtasiye Ltd. Şti.", "tutar": "1.250,00 TL"}),
 ("Havale bilgisi — 28 Kasım 2026. Mehmet Yılmaz hesabından Deniz Apartmanı Yönetimi hesabına 850 TL aidat gönderildi.",
  {"tarih": "28 Kasım 2026", "gonderen": "Mehmet Yılmaz", "alici": "Deniz Apartmanı Yönetimi", "tutar": "850 TL"}),
 ("Alıcı: Elif Kaya | Gönderen: Örnek Üniversitesi Burs Ofisi | 2.000,00 TL | 15/10/2026 | Ekim bursu",
  {"tarih": "15/10/2026", "gonderen": "Örnek Üniversitesi Burs Ofisi", "alici": "Elif Kaya", "tutar": "2.000,00 TL"}),
 ("Sayın Can Öztürk, 09.12.2026 tarihinde Mavi Kafe'ye kartınızla 187,50 TL harcama yapılmıştır.",
  {"tarih": "09.12.2026", "gonderen": "Can Öztürk", "alici": "Mavi Kafe", "tutar": "187,50 TL"}),
 ("Bu bir dekont değildir. Kampanya: yeni kart başvurularında ilk yıl aidatsız!",
  {"tarih": None, "gonderen": None, "alici": None, "tutar": None}),
]

# F · Token verimi: Türkçe paragraf (kelime başına kaç parça?)
PARAGRAF = ("Üniversitelerimizdeki öğrencilerin çoğu, derslerinin yanında yarı zamanlı çalışmak zorunda kaldıklarını söylüyor. "
            "Araştırmaya katılanların yarısından fazlası, çalıştıkları için derslere yeterince hazırlanamadıklarını belirtti. "
            "Türkiye'de öğrenci yurtlarındaki yer sıkıntısı da bu tabloyu ağırlaştırıyor.")
