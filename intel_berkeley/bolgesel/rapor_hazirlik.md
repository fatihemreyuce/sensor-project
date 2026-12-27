# Bölgesel arıza çalışması — hazırlık raporu

Kapsam: iki başlangıç ağı, arıza yarıçapları, merkez ızgarası ve senaryo sayısı. Simülasyon henüz çalıştırılmadı. Üretim betiği `bolgesel_hazirlik.py`, çıktılar `bolgesel/` altında. Çıktılar iki ardışık koşuda bire bir aynı çıktı. Referans ölçütler ilk aşama sonuçlarıyla (`esik_ozeti.csv`, `disk_topoloji.csv`) satır satır eşleşti.

## 1. Başlangıç ağları (54 sensör, arıza öncesi)

**Ölçülmüş yönlü graf** (P_ij ≥ τ):

| τ | yay | zayıf bileşen | güçlü bileşen | en büyük güçlü | erişilebilir çift | ort. hop |
|---|---|---|---|---|---|---|
| 0,01 | 1973 | 2 | 2 | 53 | %96,3 | 1,29 |
| 0,05 | 1337 | 2 | 2 | 53 | %96,3 | 1,59 |
| 0,10 | 969 | 2 | 2 | 53 | %96,3 | 1,84 |
| 0,20 | 626 | 2 | 2 | 53 | %96,3 | 2,42 |
| 0,30 | 429 | 2 | 2 | 53 | %96,3 | 3,11 |
| 0,50 | 187 | 2 | 8 | 34 | %69,1 | 5,80 |
| 0,70 | 47 | 24 | 43 | 4 | %3,1 | 1,75 |
| 0,90 | 0 | 54 | 54 | 1 | %0 | — |
| 1,00 | 0 | 54 | 54 | 1 | %0 | — |

**Birim disk grafı** (d ≤ r_c, simetrik; yay sayısı iki yönü sayar):

| r_c (m) | yay | bileşen | en büyük | erişilebilir çift | ort. hop |
|---|---|---|---|---|---|
| 2 | 0 | 54 | 1 | %0 | — |
| 4 | 52 | 29 | 10 | %6,4 | 2,91 |
| 6 | 182 | 1 | 54 | %100 | 6,14 |
| 8 | 306 | 1 | 54 | %100 | 4,12 |
| 10 | 442 | 1 | 54 | %100 | 3,08 |
| 12 | 570 | 1 | 54 | %100 | 2,58 |
| 15 | 830 | 1 | 54 | %100 | 2,05 |
| 20 | 1316 | 1 | 54 | %100 | 1,59 |
| 25 | 1830 | 1 | 54 | %100 | 1,36 |
| 28 | 2144 | 1 | 54 | %100 | 1,25 |
| 35 | 2644 | 1 | 54 | %100 | 1,08 |
| 50 | 2862 | 1 | 54 | %100 | 1,00 |

Tam tablolar (izole sensörler, yoğunluk, kesme noktaları dahil): `referans_olculmus_graf.csv`, `referans_disk_graf.csv`.

Dikkat çeken noktalar:
- τ = 0,90 ve 1,00 grafında hiç kenar yok. Arıza öncesinde zaten tamamen dağınık olduğu için bu iki eşikte arıza karşılaştırması bilgi taşımaz.
- τ = 0,70 grafı arıza öncesinde de çok parçalı (24 zayıf bileşen). Disk tarafında r_c = 2 m (kenarsız) ve r_c = 4 m (29 bileşen) için de aynısı geçerli.
- Düşük eşiklerde sensör 5 hiçbir sensöre bağlı değil (1 izole sensör). Bu yüzden zayıf bileşen sayısı 2'dir.
- Disk grafı r_c ≥ 6 m'de bağlantılıdır. Ölçülmüş graf ise τ ≤ 0,30'a kadar bağlantılıdır (sensör 5 hariç).

## 2. Arıza yarıçapları

Model: F(x_f, y_f, R_f) = { i : √((x_i−x_f)² + (y_i−y_f)²) ≤ R_f }. Karşılaştırmalar tam aritmetikle yapıldı, sınırda kalan sensörler kesin sonuçlanıyor.

Aşağıdaki sayılar 588 merkez üzerinden alınmıştır:

| R_f (m) | min | ortanca | ortalama | maks | 0 sensör etkilenen senaryo | etkilenen oran (ort.) |
|---|---|---|---|---|---|---|
| 3 | 0 | 1 | 1,03 | 3 | 138 (%23,5) | %1,9 |
| 6 | 0 | 4 | 3,72 | 7 | 13 (%2,2) | %6,9 |
| 9 | 3 | 7 | 7,54 | 12 | 0 | %14,0 |
| 12 | 5 | 12 | 12,25 | 19 | 0 | %22,7 |
| 15 | 8 | 18 | 17,64 | 27 | 0 | %32,7 |

Gerekçe:
- **R_f = 3 m** çok hafif. Merkezlerin %23,5'inde hiçbir sensör etkilenmiyor ve en kötü durumda bile yalnızca 3 sensör düşüyor. Tek tek sensör arızasına yakın bir alt sınır olarak tutulması makul.
- **R_f = 15 m** ağın en fazla yarısını (27 sensör, 3 senaryo) etkiliyor. Hiçbir değer neredeyse tüm sensörleri etkilemiyor, yani aralık dışına taşan bir yarıçap yok. Laboratuvar yaklaşık 40 × 30 m olduğu için 15 m yarıçap (30 m çap) alanın büyük bir bölümünü kapsayabilecek en büyük değer.
- R_f = 6, 9 ve 12 m ara düzeyleri düzgün bir artış sağlıyor.

![Arıza bölgesinde kalan sensör sayısının yarıçapa göre dağılımı](sekil_etki.svg)

Ayrıntı: `yaricap_etki_ozeti.csv`, `sensor_maruziyet.csv` (hangi sensör kaç merkezde düşüyor).

## 3. Merkez ızgarası ve senaryolar

- Sensör koordinatlarının kapsadığı dikdörtgen: x ∈ [0,5; 40,5] m, y ∈ [1; 31] m.
- Izgara aralığı üst sınırı = 3/2 = **1,5 m**. Kenarlar dahil olacak şekilde x ekseninde 27 aralık (≈1,4815 m, 28 nokta), y ekseninde 20 aralık (1,5 m, 21 nokta) kullanıldı.
- **588 merkez** (28 × 21), dikdörtgenin dört kenarı ve köşeleri dahil.
- **5 yarıçap × 588 merkez = 2940 senaryo.**
![Sensör yerleşimi, 588 merkez ve bir örnek merkez çevresinde beş arıza yarıçapı](sekil_yerlesim.svg)

- Her senaryo için merkez, yarıçap, etkilenen sensör listesi, etkilenen sayısı ve çalışan sayısı (54 − etkilenen) `senaryolar.csv` içinde ayrı satırda kayıtlı.

Hesaplama verimliliği: 2940 senaryo yalnızca **1375 farklı arızalı sensör kümesi** üretiyor (%46,8). Yarıçap bazında farklı küme sayıları: R_f = 3 için 123, 6 için 255, 9 için 326, 12 için 390, 15 için 404. Yani simülasyonda her kümeyi bir kez hesaplayıp sonucu aynı kümeye sahip tüm senaryolara dağıtabiliriz. Senaryo ve merkez bilgisi korunuyor: `senaryolar.csv` içindeki `set_id`, `benzersiz_kumeler.csv` ile eşleşir. Boş küme de bir küme sayılıyor ve R_f = 3 ile 6 için ortaktır.

## Onayınıza sunulan noktalar

1. **τ = 0,90 ve 1,00** ile **r_c = 2 m** ağları arıza öncesinde kenarsız. Simülasyonda dışarıda mı bırakılsın, yoksa referans olarak tutulup yalnızca raporlansın mı?
2. Merkezler yalnızca sensör dikdörtgeninin **içinde** seçildi. Dikdörtgenin dışında kalan, yarıçapı kısmen içeri giren merkezler (ör. köşeleri R_f kadar genişleten ızgara) istenirse eklenebilir.
3. Bu aşamada sink dahil edilmedi, yalnızca 54 sensör var. Sink'in ayrıca arıza modeline girip girmeyeceği simülasyon aşamasında netleştirilmeli.
