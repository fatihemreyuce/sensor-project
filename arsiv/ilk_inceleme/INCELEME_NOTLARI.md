# Sensör arşivi inceleme notları

İnceleme tarihi: 10 Kasım 2026. Kaynak: F:\sensor_dosyalari.zip.
Arşiv, arsiv_inceleme/sensor_agi dizinine açıldı; paket dosyaları değiştirilmedi.

## Amaç ve mevcut durum

Sabit sensör bütçesinde yerleşimin geometrik kapsama, sink erişimi ve etkin kapsamaya etkisi araştırılıyor. Etkin kapsama yalnız sink'e bir iletişim yolu bulunan sensörlerin disk birleşimidir. Sink iletişim grafına dahildir ama algılama yapmaz.

Çalışan bölüm: rastgele yerleşim, disk iletişim grafı, BFS, bağlı bileşenler, raster kapsama, bağımsız sayısal alan integrali, iki örnek görseli ve CSV/JSON çıktıları.

Planlanan bölüm: yaklaşık kare ızgara, üçgen kafes ve Vogel üreticileri; dört yöntem karşılaştırması; arıza ve menzil deneyleri; API, simülatör ve arayüz. Mimari belgesindeki veri tipleri, servisler ve modüler dosya ağacı mevcut uygulama değildir.

## Sabit deney

- Alan: 100 × 100 m; 50 sensör; sink (50,50), dış kimlik 51.
- Algılama yarıçapı 12 m, iletişim yarıçapı 28 m; mesafe eşiğinde eşitlik dahil.
- NumPy default_rng/PCG64, tek (50,2) uniform çağrısı.
- Ana kapsama: 1 m hücre merkezleri; ince kontrol 0,1 m; görseller 0,2 m.
- Seed 42: 250 kenar, 50 erişen sensör, tek 51 düğümlü bileşen, maksimum 4 atlama; geometrik/etkin %87,55.
- Seed 14: 234 kenar, 42 erişen sensör, 43 ve 8 düğümlü bileşenler, maksimum 3 atlama; geometrik %81,35, etkin %68,54.
- Seed 14 erişemeyen kimlikler: 15,21,27,37,41,46,48,50.
- Sürekli alan sayısal integrali: seed 42 %87,496829; seed 14 geometrik %81,405776, etkin %68,583280.

## Yapılan doğrulama

- Manifestteki 25 dosyanın SHA-256 değerleri eşleşti. Manifest kendi kendisini kapsamaz.
- Paket sürümleriyle ayrı Python ortamında 12 unittest geçti (yerel Python 3.12.10).
- İki örneğin sonuç alanları, CSV koordinatları, kenar kümeleri, BFS ebeveynleri ve atlama sayıları yeniden hesaplanan değerlerle eşleşti.
- 0,1 m kapsama ve düşey kesit integralleri yeniden hesaplandı ve kayıtlarla eşleşti.
- 0–999 seed taraması yeniden hesaplandı: 939 tam erişilebilir, 61 kopuk; ilk kopuk seed 14; ortalama erişen 49,895; ortalama kenar 245,345; geometrik %86,44562, etkin %86,23137; ortalama fark 0,21425 puan, maksimum 14,62 puan.
- 7, 5 ve 8 sayfalık üç PDF'nin metni çıkarıldı, sayfa önizlemeleri ve iki PNG incelendi.
- Yeniden doğrulama betiği: inceleme_dogrulama.py. PDF metinleri ve önizlemeler: inceleme_ciktilari/.

## Yorum ve sınırlar

Temel iki örnek ve 1000-seed özeti yeniden üretilebilir. Bağlılık fiziksel veri teslim garantisi değildir: modelde parazit, paket kaybı, enerji, trafik ve gerçek gecikme bulunmaz. Raster yüzdeleri sürekli alanın kesin değerleri değildir.

Literatür belgesi 10 WSN ve bir optik çalışmayı değerlendiriyor. Asıl makaleler arşivde yok; bu incelemede makalelerin iddiaları asıl kaynaklardan ayrıca doğrulanmadı. Eski HTML kontrol kaydının kaynak dosyaları da arşivde yok. Envanterde anılan Caldin metni eksik. Optik Fermat/Vogel başarısı WSN üstünlüğü kanıtı sayılmıyor.

Sonraki geliştirmede giriş doğrulaması genişletilmeli: coverage_mask ve union_area negatif yarıçapı reddetmiyor; coverage_mask sıfır adımda kontrollü ValueError yerine bölme hatası verebilir. Sabit geçerli parametrelerde doğrulanan sonuçları etkilemiyor. Mevcut analyze sabit parametreli; mimarideki genel senaryo motoru henüz uygulanmamış. README ortam komutları Unix biçiminde, Windows için uyarlanmalı.

Önerilen sonraki teslim A1: dört yöntemin sabit ve sürümlü formülleri, her biri tam 50 koordinat, kimlikli görseller ve sınır/komşuluk özetleri. Kare düzen 7-7-7-8-7-7-7; üçgen düzen şaşırtmalı satırlar; Vogel yarım indeksli doğal disk varyantı. Bunlar danışman tarafından kesinleştirilmiş tüm ayrıntılar olarak değil, önerilen v1 sözleşmeleri olarak belgelenmiş.
