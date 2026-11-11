# Sensör Atlası — İstatistiksel çalışma v2.1

Danışman geri bildirimi ve kullanıcının bütün yöntemlerde seed örneği isteği doğrultusunda hazırlanmıştır. Bu klasör güncel çalışma kaynağıdır. Önceki teslim `../arsiv/v1_dort_yerlesim/` altında korunur; paylaşılacak güncel PDF ve ZIP `../teslim/` altında bulunur.

## Açılacak dosyalar

- **Rapor:** `rapor/istatistiksel_rapor.pdf`.
- **Simülasyon:** `simulasyon.html` dosyasına çift tıklayın. Python, internet veya sunucu gerekmez. ZIP'i önce tamamen çıkarın; PDF bağlantısı için klasör yapısını koruyun.
- **Örnekler:** `veri/seed_ornekleri/` altında dört yöntemin her birinde seed 0,14,42,99 için ayrı koordinat CSV'leri.

## Seed bütün yöntemlerde var

Birincil karşılaştırmada **her yöntem için seed 0–99, yani 100 örnek** kullanılır:

- Rastgele: seed doğrudan 50 sensörün koordinatlarını üretir.
- Kare, üçgen ve Vogel: seed temel düzenin yönelimini ve alan içi öteleme fazını seçer. Sensörler arasındaki uzaklıklar korunur; geometrinin kendisi rastgele nokta bulutuna dönüştürülmez.
- Aynı seed numarası aynı koordinatlar demek değildir. Düzenli yöntemlerde aynı aday açı dizisi ve faz kesirleri kullanılır; alan sınırı nedeniyle seçilen açı ve metre ötelemesi farklılaşabilir.
- Seed 42 eski **rastgele** örneği korur. Düzenli yöntemlerin seed 42 örnekleri eski v1 referanslarının aynısı değildir. Eski koordinatları görmek için deney ailesinden **Önceki v1 referansı** seçin.

## Simülasyonu kullanma

1. Üstteki özet tablo 100 seedin ortalama, standart sapma ve min–maks. değerlerini gösterir.
2. Yöntem sekmesine tıklayın; aynı seed numarası o yöntemde de seçili kalır. Seed 0–99 arasında değiştirilebilir.
3. Düzenli yöntemlerde deney ailesinden eski referansı, sabit yönelim taramasını veya faz/yönelim taramasını da açabilirsiniz.
4. İletişim yarıçapını dokuz protokol değeri arasında değiştirin. Seçili tek deney ve toplu istatistikler birlikte güncellenir.
5. Bir sensör seçin. Vurgulanan yol **minimum atlamalı yollardan biridir**, bütün yollar değildir. Minimum uzunluktaki alternatiflerin sayısı ayrıca gösterilir.
6. CSV, JSON ve PNG indirmelerini kullanın. Kaydedilen CSV seçili tek deneyin koordinatlarıdır; JSON hem seçimi hem seçili istatistik kümesini içerir.

## Deney aileleri

Ana karşılaştırma: 4 × 100 seed. Ek deterministik tarama: 0–85°, 5° adım; uygun açılarda 5×5 öteleme fazı. Alan dışına taşan durumlar kaydedilip reddedilir. Sensör silme, kırpma, sarma veya ölçekleme yapılmaz. Özetlerde aynı koordinat kümesi bir kez sayılır; ham kayıtlar korunur. Deterministik durumlar bağımsız rastgele tekrarlar gibi yorumlanmaz.

Her koordinat kaydı rc={8,12,16,20,24,28,32,35,40} m için değerlendirilir. Alan 100 × 100 m, sensör sayısı 50, algılama yarıçapı 12 m, sink (50,50) olarak sabittir. Toplam 1.610 kabul edilen kayıt ve 14.490 graf durumu vardır; özetlerde tekrarlı koordinatlar ayıklanır.

Ana kapsama hesabı bütün yöntemlerde 0,5 m grid kullanır. Harita 1 m hücrelerle çizilir; eski 1 m rapor değerleri yeni 0,5 m ortalamalarıyla karıştırılmamalıdır. Çözünürlük kontrolü raporda ve CSV'dedir.

## Veri ve kod

- `protokol.json`: yürürlükteki v2.1 planı ve seed üretim sözleşmesi.
- `protokol_v2_ilk.json`: bütün yöntemlerde seed talebinden önceki sabit tarama planı.
- `veri/deneyler.json`: her kaydın koordinatları, parametreleri, BFS sonuçları ve istatistikler.
- `veri/ham_sonuclar.csv`: bütün kayıt × menzil sonuçları.
- `veri/tum_koordinatlar.csv`: bütün sensör koordinatları, seed ve yöntem kimlikleri.
- `veri/istatistik_ozeti.csv`: seedli birincil örneklem ve sabit tarama özetleri ayrı `ensemble` sütunuyla.
- `veri/gecerlilik.csv`: sabit taramadaki kabul/ret kayıtları.
- Seedli düzenli dönüşümlerin reddedilen açı adayları JSON'da `orientation_proposals_deg` alanındadır.
- `gorseller/`: dağılımlar, yönelim/faz haritaları, menzil eğrileri ve aynı seedin dört yerleşimi.
- `dogrulama/`: Python test kaydı, tarayıcı ve PDF kontrolleri.
- `arayuz/`: HTML şablonu, JavaScript ve CSS kaynakları. Üretilen ve açılacak dosya, bu klasörün kökündeki `simulasyon.html` dosyasıdır.
- `kod/`: deney, rapor, simülasyon ve teslim üreticileri ile bilimsel testler.

## Windows'ta yeniden üretim

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe kod\deney.py
.\.venv\Scripts\python.exe kod\gorseller.py
.\.venv\Scripts\python.exe -m unittest discover -s kod -v
.\.venv\Scripts\python.exe kod\rapor.py
.\.venv\Scripts\python.exe kod\simulasyon_paketle.py
.\.venv\Scripts\python.exe kod\teslim_kontrol.py
.\.venv\Scripts\python.exe kod\teslim_paketle.py
```

PDF üretimi Windows Arial fontlarını kullanır. Eski graf/BFS/kapsama işlevleri `kod/onceki_analiz.py` içinde korunmuştur. Yeni deney çekirdeği aynı BFS ve alan modelini kullanır. Simülasyonda BFS ve ana ölçütler tekrar hesaplanmaz; Python çıktısı okunur. Harita kenarları ve 1 m görsel maske koordinatlardan çizilir ve ayrıca doğrulanır.

`teslim_paketle.py`, güncel PDF'yi çalışma alanının `teslim/` klasörüne kopyalar ve aynı yere ZIP üretir. ZIP yalnız bu güncel `proje/` klasörünü içerir; sanal ortam, makaleler ve eski sürümler dahil edilmez. Üreticiler çalışma dizininden bağımsız olarak kendi dosyalarının konumunu esas alır.

Paket kaybı, sinyal zayıflaması, enerji tüketimi ve gerçek gecikme bu aşamanın dışındadır. Tam erişim ve hop sayısı fiziksel paket teslimi garantisi değildir.
