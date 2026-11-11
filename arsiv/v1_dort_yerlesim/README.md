# Dört yerleşim: rapor ve etkileşimli simülasyon

Fatih Emre Yüce · 10 Kasım 2026

## Önce rapor

`rapor/dort_yerlesim_raporu.pdf` dosyasını açın. Algoritmalar, açık koordinat kuralları, karşılaştırma tabloları, yerleşim/etkin kapsama görselleri, makale değerlendirmesi ve dört yöntemin 50'şer koordinatı bulunur. Düzenlenebilir metin aynı klasörde Markdown biçimindedir.

## Sonra simülasyon

`simulasyon.html` dosyasını çift tıklayın veya `SIMULASYONU_AC.cmd` dosyasını çalıştırın. İnternet, Python ve kurulum gerekmez. Rapor bağlantısının çalışması için klasör yapısını koruyun; ZIP kullanıyorsanız önce arşivin tamamını çıkarın.

1. Üstten dört yöntem arasında geçin.
2. Yerleşim, iletişim ve kapsama görünümlerini inceleyin.
3. BFS'yi oynatın veya tek adım ilerletin. Her adım bir atlama katmanıdır; gerçek zamanlı paket akışı değildir.
4. Bir sensöre tıklayın veya kimlik seçin; sink'e en kısa atlama yolu vurgulanır.
5. Seed 14 örneğinde geometrik ve etkin kapsama farkını görün.
6. İletişim menzilini değiştirerek ek duyarlılık deneyini inceleyin. Ana karşılaştırmaya dön düğmesi rc=28 m, seed 42 koşulunu getirir.
7. Koordinat CSV'si, karşılaştırma JSON'u ve harita PNG'sini indirin.

Algılama yarıçapı 12 m, alan 100 × 100 m, sink (50,50), sensör sayısı 50 olarak sabittir. İletişim yarıçapı 0–50 m arasında tam sayı olarak seçilir. Bütün sonuçlar Python'da önceden hesaplanmıştır; tarayıcı aynı koordinat ve sonuç verilerini görselleştirir. Animasyon sırasında ölçütler ve kapsama alanı tamamlanmış analize aittir.

## Ana sonuçlar

| Yerleşim | Kenar | Sink erişimi | Geometrik/etkin kapsama |
|---|---:|---:|---:|
| Rastgele, seed 42 | 250 | 50/50 | %87,55 |
| Yaklaşık kare | 352 | 50/50 | %95,12 |
| Üçgen kafes | 340 | 50/50 | %82,56 |
| Vogel | 304 | 50/50 | %88,98 |

Bu tablo seçilen v1 koordinatlarına aittir. Rastgele satır tek örnektir. Üçgen yamanın sınırlı düşey yayılımı ve Vogel'in doğal disk alanı sonuçları etkiler; evrensel yöntem üstünlüğü iddiası değildir.

## Dosyalar

- `rapor/`: PDF ve düzenlenebilir Markdown.
- `gorseller/`: dört yöntemin ortak görselleri, tekil görseller ve karşılaştırma grafiği.
- `veri/`: tam hassasiyetli koordinatlar, kenarlar, sonuçlar ve simülasyonun bütün durumları.
- `kod/`: önceki doğrulanmış analiz, yeni yerleşim üreticileri, rapor/simülasyon üretimi, testler ve manifest üretimi.
- `kaynaklar/`: Caldin'in yakın başlıklı Zenodo kaydının metadata ve kısa ek metni; kaynak izleme notu. Gönderilen telifli optik PDF pakete tekrar eklenmedi.
- `dogrulama/`: otomatik test kaydı ve tarayıcı kontrol özeti.

## Windows'ta yeniden üretim

Bu klasörde PowerShell açın:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe kod\uret.py
.\.venv\Scripts\python.exe -m unittest discover -s kod -v
.\.venv\Scripts\python.exe kod\rapor_uret.py
.\.venv\Scripts\python.exe kod\simulasyon_paketle.py
.\.venv\Scripts\python.exe kod\manifest_uret.py
```

PDF üreticisi Windows'un Arial TTF dosyalarını kullanır. Diğer işletim sistemlerinde font yollarını uyarlayın. Simülasyonun hazır sürümünü açmak için bu adımlar gerekmez.

## Kaynak sınırı

F: sürücüsündeki Huang ve diğerleri 2014 makalesi incelendi. İlgili DOI: https://doi.org/10.1364/OE.22.012634.

Danışmanın yazdığı Caldin başlığının birebir metni doğrulanamadı. Aynı yazarın yakın başlıklı kaydı doğrudan Zenodo API'sinden alındı: https://zenodo.org/records/21617533. Bu kısa ön baskı WSN bağlılık veya üstünlük kanıtı olarak kullanılmadı; ayrıntı raporda.
