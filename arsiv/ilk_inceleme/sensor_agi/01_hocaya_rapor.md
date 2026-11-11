# Kablosuz Sensör Ağında İletişim Grafı, Sink Erişimi ve Etkin Kapsama

Hazırlayan: Fatih Emre Yüce • 10 Kasım 2026

## Özet

100 × 100 m kare alandaki mevcut 50 sensörlü rastgele yerleşim, sensörler ve sink'ten oluşan 51 düğümlü yönsüz grafla modellenmiştir. Aralarındaki uzaklık 28 m veya daha az olan düğümler birbirine bağlanmıştır. Sink'ten başlatılan genişlik öncelikli arama (BFS) ile erişilebilir sensörler bulunmuş, yalnız bu sensörlerin algılama diskleri kullanılarak etkin kapsama yeniden hesaplanmıştır.

Mevcut seed 42 yerleşiminde 250 kenar ve tek bağlı bileşen vardır; 50 sensörün tamamı sink'e erişmektedir. Bu nedenle 1 m örnekleme çözünürlüğünde geometrik ve etkin kapsama %87,55 olarak eşittir. Ayrı bir kopuk ağ örneği olan seed 14'te 42 sensör erişebilir; geometrik kapsama %81,35 iken etkin kapsama %68,54'tür. Bu sonuçlar yüklenen önceki raporla aynı parametre ve rastgele üreteç kullanılarak bağımsız Python uygulamasıyla yeniden elde edilmiştir.

## 1. Görev ve deney parametreleri

| Parametre | Değer |
| --- | --- |
| Fiziksel bölge | 100 × 100 m kare; toplam 10.000 m² |
| Sensörler | 50 sensör, kimlik 1–50 |
| Sink | 51. düğüm; (50,50) m |
| Algılama yarıçapı | rs=12 m |
| İletişim yarıçapı | rc=28 m; eşitlik dahil |
| Rastgele üretim | NumPy default_rng / PCG64 |
| Mevcut yerleşim | Seed 42 |
| Ana kapsama hesabı | 1 m hücre merkezleri; 10.000 nokta |
| Ek kontrol | 0,1 m grid ve bağımsız alan integrali |

Sink iletişim düğümüdür, algılama yapan 51. sensör değildir. Bu yüzden kenarlara ve bağlı bileşenlere katılır; kapsama çemberi oluşturmaz ve sensör sayısının paydasına eklenmez. Algılama ve iletişim farklı yarıçaplarla modellenir.

## 2. Matematiksel model

### 2.1 Alan ve rastgele yerleşim

Ω=[0,100]×[0,100], |Ω|=10.000 m². Her sensör pi=(xi,yi) için xi ve yi bağımsız düzgün U(0,100) dağılımından üretilir. Koordinatlar tam hassasiyetle saklanmıştır. Aynı seed ancak aynı üreteç ve aynı çağrı sırası kullanıldığında aynı koordinatları üretir.

### 2.2 İletişim grafı

G=(V,E), V={p1,…,p50,s}. Farklı iki düğüm için kenar kuralı şöyledir:

(i,j) ∈ E ancak ve ancak (xi−xj)²+(yi−yj)² ≤ 28².

Graf yönsüzdür; öz kenar yoktur. Her kenar yalnız bir kez sayılır. Sensör–sensör ve sensör–sink bağlantıları aynı uzaklık kuralına tabidir. Kenarlar engelsiz, simetrik ve hatasız birim disk iletişim varsayımıyla tanımlanmıştır.

### 2.3 BFS ve sink erişimi

BFS, sink'i başlangıç düğümü yapar. Önce doğrudan komşular, sonra onların henüz ziyaret edilmemiş komşuları kuyruğa alınır. Ziyaret edilen sensörlerin kümesi R olarak tanımlanır. Bir sensörün doğrudan sink komşusu olması gerekmez; çok atlamalı yol yeterlidir. Sensörlerin kendi aralarında bağlı olması, sink'e bağlı olduklarını göstermez.

BFS, bu ağırlıksız grafta en az atlama sayısını verir. Gerçek paket gecikmesi veya teslim olasılığı hesaplamaz. Bağlı bileşenler, ziyaret edilmemiş düğümlerden arama tekrar edilerek bulunur. Yalnız sink BFS'siyle bileşen sayısı belirlenmez. BFS karmaşıklığı O(|V|+|E|)'dir.

### 2.4 Geometrik ve etkin kapsama

D(pi,12), i sensörünün algılama diskidir.

C_geo = |Ω ∩ (D(p1,12) ∪ … ∪ D(p50,12))| / |Ω|.

C_eff = |Ω ∩ (erişilebilir sensörlerin disklerinin birleşimi)| / |Ω|.

Disklerin kare dışındaki parçaları sayılmaz; örtüşmeler bir kez sayılır. Her zaman 0 ≤ C_eff ≤ C_geo ≤ 1. Bütün sensörler sink'e erişiyorsa iki oran eşittir. Erişilemeyen sensör varken de onun kapsadığı alan erişen sensörlerce tamamen örtülmüşse eşitlik mümkün olabilir; oranların eşitliği tek başına bütün sensörlerin eriştiğini kanıtlamaz.

Alan kare içindeki 1 m × 1 m hücrelere bölünür. Hücre merkezleri (a+0,5;b+0,5), a,b=0,…,99'dur. Her merkez en az bir ilgili disk içinde ise kapsanmış sayılır. Kapsama oranı kapsanan merkez sayısının 10.000'e bölümüdür. Bu, sürekli alanın sayısal yaklaşımıdır.

## 3. Python uygulaması ve yeniden üretim

Kodda sensör indeksleri 0–49, sink indeksi 50'dir. CSV ve raporda kullanıcı kimlikleri 1–51 olarak gösterilir.

```python
rng = np.random.default_rng(42)
sensors = rng.uniform((0., 0.), (100., 100.), (50, 2))
nodes = np.vstack([sensors, [50., 50.]])
adjacency = graph(nodes, radius=28.)
hops, parents, order = bfs(adjacency, source=50)
reachable = hops[:50] >= 0
geometric = coverage_mask(sensors, step=1., radius=12.)
effective = coverage_mask(sensors[reachable], step=1., radius=12.)
```

```python
from collections import deque

def bfs(adjacency, source):
    hops = [-1] * len(adjacency)
    parent = [-1] * len(adjacency)
    hops[source] = 0
    queue = deque([source])
    order = []
    while queue:
        u = queue.popleft()
        order.append(u)
        for v in adjacency[u]:
            if hops[v] == -1:
                hops[v] = hops[u] + 1
                parent[v] = u
                queue.append(v)
    return np.array(hops), parent, order
```

Paketin ana dizininden çalıştırma:

```text
python kod/analiz.py
python -m unittest discover -s kod -v
python kod/ek_dogrulama.py
```

İlk komut iki örneğin sonuç JSON'unu, tam koordinatları, BFS atlamalarını/ebeveynlerini, kenar listelerini ve görsellerini oluşturur. Son komut yalnız ek 1000 yerleşim deneyidir. Mevcut bulut ortamında Python 3.12.14, NumPy 2.3.5, SciPy 1.17.0 ve Matplotlib 3.10.8 kullanılmıştır.

## 4. Mevcut rastgele yerleşim: seed 42

![Şekil 1. Mevcut yerleşim: solda iletişim grafı ve sensör kimlikleri, sağda etkin kapsama.](gorseller/seed_42.png)

| Ölçüt | Sonuç |
| --- | --- |
| Düğüm sayısı | 51 |
| Toplam kenar sayısı | 250 |
| Sensör–sensör kenarı | 236 |
| Sensör–sink kenarı | 14 |
| Sink'e erişen sensör | 50 / 50 |
| Sink'e erişemeyen sensör | 0 |
| Bağlı bileşen sayısı | 1 |
| Bileşen büyüklüğü | 51 düğüm |
| Sink'e en uzun en kısa yol | 4 atlama |
| Geometrik kapsama, 1 m grid | %87,55 ≈ 8755 m² |
| Etkin kapsama, 1 m grid | %87,55 ≈ 8755 m² |
| Fark | 0,00 yüzde puan |

Şekilde erişilebilir sensörler mavi-yeşil, erişilemeyenler turuncu olarak tanımlanmıştır. Bu örnekte erişilemeyen sensör bulunmadığından turuncu düğüm görünmez. Sink yıldızla gösterilmiştir. Sink'e doğrudan komşu yalnız 14 sensör bulunmasına karşın röle yolları sayesinde 50 sensörün tamamı erişmektedir.

## 5. Kopuk ağda davranış: seed 14

İki kapsama kavramının farkını göstermek için fiziksel parametreler değiştirilmeden ayrı bir yerleşim ele alınmıştır. Seed 0–999 taramasında ilk kopuk yerleşim seed 14'tür. Bu seçim öğretici bir örnektir; rastgele ağların tipik davranışı diye yorumlanmamalıdır.

![Şekil 2. Seed 14: turuncu düğümler sink'e erişemiyor; mor alan algılanıyor ancak sink'e bağlı sensörlerle kapsanmıyor.](gorseller/seed_14.png)

| Ölçüt | Seed 42 | Seed 14 |
| --- | --- | --- |
| Kenar sayısı | 250 | 234 |
| Erişen sensör | 50 / 50 | 42 / 50 |
| Erişemeyen sensör | 0 | 8 |
| Bileşen sayısı | 1 | 2 |
| Bileşen büyüklükleri | 51 | 43 ve 8 |
| En fazla atlama | 4 | 3 |
| Geometrik kapsama | %87,55 | %81,35 |
| Etkin kapsama | %87,55 | %68,54 |
| Fark | 0,00 puan | 12,81 puan |

Seed 14'te erişilemeyen sensör kimlikleri 15, 21, 27, 37, 41, 46, 48 ve 50'dir. Sink'in bulunduğu bileşen 42 sensör ve sink ile 43 düğümden oluşur. Diğer sekiz sensör kendi içinde bağlıdır ama merkezle yolu yoktur. Geometrik olarak algılanan yaklaşık 1281 m² alan, bu model altında sink'e erişilebilir kapsama sağlamamaktadır.

Farkın birimi yüzde puandır: 81,35−68,54=12,81. Bu, “alanın %12,81'i” biçiminde toplam alan üzerinden ifade edilebilir; “geometrik kapsamanın %12,81'i kayboldu” anlamına gelmez. İkinci oranın paydası farklıdır.

## 6. Sayısal alan hesabının kontrolü

| Yerleşim / ölçüt | 1 m grid | 0,1 m grid | Bağımsız integral |
| --- | --- | --- | --- |
| Seed 42 geometrik | %87,5500 | %87,4957 | %87,496829 |
| Seed 42 etkin | %87,5500 | %87,4957 | %87,496829 |
| Seed 14 geometrik | %81,3500 | %81,4071 | %81,405776 |
| Seed 14 etkin | %68,5400 | %68,5841 | %68,583280 |

Bağımsız integral, her x konumunda disklerin oluşturduğu düşey y aralıklarının birleşim uzunluğunu kare sınırlarında kırpar ve bu uzunluğu x boyunca sayısal olarak integre eder. Böylece grid nokta sayımından farklı bir yöntemle alan kontrol edilir. Bu da sayısal bir yaklaşımdır; analitik kesin alan diye sunulmamıştır. SciPy'nin döndürdüğü integral hata kestirimi geometrik/etkin toplamları için 0,001 m²'nin altındadır; bu değer tüm olası nümerik hataları kapsayan formal bir üst sınır değildir.

1 m yaklaşımı ile integral arasındaki fark ana örnekte yaklaşık 0,0532 yüzde puandır. Önceki raporla karşılaştırılabilirlik için ana sonuç %87,55 olarak korunmuştur; sürekli alan için daha hassas yaklaşık değer %87,50'dir. Kapsama haritaları okunaklılık için 0,2 m grid ile çizilmiş, ana tablo 1 m grid ile hesaplanmıştır.

## 7. Kod doğrulaması

Bu teslimde hazırlanan 12 testin tamamı geçti. Testler iletişim eşiğini, çok atlamalı BFS'yi, erişilemeyen düğümleri, izole bileşenleri, boş kapsama alanını, çakışan diskleri, kareye kırpılmış tek disk alanını, iki ana örneğin sonuçlarını, menzil artışında erişim/kapsama monotonluğunu, etkin kapsamanın geometrik kapsamanın altkümesi olmasını ve sink'in algılamaya eklenmemesini kapsar.

Ek bağımsız graf kontrolünde 20 seed × 4 menzil için kenarlar Öklid uzaklık matrisiyle, bileşenler union-find ile hesaplandı; BFS erişimi ve bileşen sayıları aynı çıktı. Önceki PDF'nin belirttiği 72 testin kaynak kodu yüklenmediğinden bu eski testlerin çalıştırıldığı iddia edilmemektedir. Çalıştırma kaydı veri/test_sonucu.txt içindedir.

## 8. Ek deney: 1000 rastgele yerleşim

Ana görevin yanında eski rapordaki özet, seed 0–999 için aynı 1 m grid ve fiziksel ayarlarla yeniden üretildi. Bunlar model içi simülasyon sonuçlarıdır; gerçek radyo saha ölçümü değildir.

| Ölçüt | Yeniden hesaplanan değer |
| --- | --- |
| Bütün sensörleri erişen yerleşim | 939 / 1000 |
| En az bir sensörü kopuk yerleşim | 61 / 1000 |
| İlk kopuk seed | 14 |
| Ortalama erişen sensör | 49,895 |
| Ortalama kenar sayısı | 245,345 |
| Ortalama geometrik kapsama | %86,44562 |
| Ortalama etkin kapsama | %86,23137 |
| Ortalama fark | 0,21425 yüzde puan |
| En büyük fark | 14,62 yüzde puan |

Bu parametrelerde bağlılığın çoğu yerleşimde sağlandığı görülür. Bununla birlikte geometrik kapsamanın yüksekliği, her örnekte sink'e erişimi garanti etmez. Seed 14 örneği bu farkın görünür olmasını sağlar.

## 9. Yorum, sınırlılıklar ve sonraki adım

Mevcut rastgele yerleşimde görevde istenen graf, BFS, bileşen ve etkin kapsama hesapları birbiriyle tutarlıdır. Tüm sensörlerin sink'e erişmesi nedeniyle geometrik ve etkin kapsamanın eşit çıkması beklenen bir sonuçtur. Ayrı kopuk örnekte ise algılamanın tek başına verinin merkeze taşınmasını garanti etmediği açıkça görülmektedir.

Bu hesaplar engelsiz, homojen, yönsüz ve hatasız disk modeline aittir. BFS yol varlığını gösterir; trafik, parazit, paket kaybı, kuyruk, enerji ve gerçek uçtan uca gecikme değerlendirilmemiştir. rc/rs≈2,33 olması tek başına mevcut kısmi kapsamada bağlılık garantisi değildir. Sürekli alan tam kapsama teoremleriyle ayrık hedef kapsama koşulları birbirinden ayrılmalıdır.

Sonraki adım, danışmanın belirttiği dört stratejinin koordinat üretim kurallarını ve görsellerini sabitlemektir: rastgele, 7-7-7-8-7-7-7 yaklaşık kare ızgara, şaşırtmalı satırlı üçgen kafes ve Vogel spirali. Daha sonra aynı alan, sensör sayısı, yarıçaplar, sink ve ölçütlerle karşılaştırma yapılacaktır. Bu rapor dört yerleşimin karşılaştırma sonucu veya Vogel üstünlüğü iddiası içermez.

## Kaynaklar ve ekler

1. Kullanıcının yüklediği kapsama_raporu.pdf, 5 Kasım 2026; graf_raporu.pdf, 6 Kasım 2026; simulasyon.html ve graf_simulasyonu.html. Bunlar önceki çalışma kayıtlarıdır; sayısal sonuçlar bu teslimde ayrıca doğrulandı.
2. Elloumi ve diğerleri. Optimization of wireless sensor networks deployment with coverage and connectivity constraints. DOI: 10.1007/s10479-018-2943-7. Özellikle algılama/iletişim graf ayrımı ve bağlı kapsama modeli.
3. Alablani ve Alenazi (2019). Performance Evaluation of Sensor Deployment Strategies in WSNs Towards IoT. Yerleşim, kapsama, gecikme ve dayanıklılık ayrımı.
4. Farsi ve diğerleri (2019). Deployment Techniques in Wireless Sensor Networks, Coverage and Connectivity: A Survey. DOI: 10.1109/ACCESS.2019.2902072.

Paket ekleri: Python uygulaması ve testleri; iki yerleşimin tam koordinat, kenar ve BFS kayıtları; sonuç JSON dosyaları; iki yüksek çözünürlüklü görsel. Ayrı kaynak incelemesi ve mimari plan, ana raporu destekleyen çalışma belgeleridir.
