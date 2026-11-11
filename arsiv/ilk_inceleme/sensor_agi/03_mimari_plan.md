# Ayrıntılı Mimari ve Araştırma Planı

10 Kasım 2026 • Fatih Emre Yüce'nin proje metni ve danışman yazışmaları esas alınarak hazırlanmıştır.

## 1. Amaç ve kapsam sırası

**Araştırma başlığı:** Kablosuz Sensör Ağlarında Yerleşim Stratejileri, Ağ Bağlantısallığı ve Etkin Kapsama Analizi.

Amaç, sabit sensör bütçesi altında yerleşimin algılanan alanı, merkeze erişimi ve erişilebilir kapsama alanını nasıl değiştirdiğini ölçmektir. Graf teorisi araçtır; çalışma kablosuz ağlar bağlamında yorumlanacaktır. Başarı ölçütü Vogel'in kazanması değildir. Avantajın hangi koşulda ortaya çıktığı veya kaybolduğu açıklanmalıdır.

Danışmanın yazışmalarındaki ilerleme sırası korunur:

1. Rastgele 50 sensör, geometrik kapsama.
2. Aynı rastgele yerleşim, 51 düğümlü iletişim grafı, BFS, sink erişimi, etkin kapsama.
3. Dört yerleşimin koordinat üretim kuralları ve görselleri.
4. Dört yöntemin aynı ölçütlerle karşılaştırılması.
5. Onaylanan araştırma kapsamına göre çoklu deney, arızalar, engeller ve radyo duyarlılığı.
6. Analiz çekirdeğini kullanan Tasarım Stüdyosu ve Operasyon Paneli.

**Bu teslimde uygulanan:** 1–2'nin bağımsız Python doğrulaması, rapor, ham koordinatlar, kenarlar, görseller ve testler. **Bu belgede tasarlanan:** 3–6. Tasarlanan servisler çalışır ürün gibi sunulmaz. Önceki depoda kaynak kod bulunmadığından yüklenen PDF'lerin bahsettiği eski test takımları çalıştırılmış sayılmamıştır.

## 2. Kesin başlangıç sözleşmesi

| Parametre | Değer / kural |
| --- | --- |
| Bölge | Ω=[0,100]×[0,100] m; 10.000 m²; engelsiz |
| Sensör sayısı | Tam 50; kimlikler 1–50 |
| Sink | Kimlik 51; konum (50,50) m; başlangıçta arızalanmaz |
| Algılama | Homojen ikili disk; rs=12 m; sink algılamaz |
| İletişim | Simetrik, yönsüz; i≠j ve Öklid uzaklığı ≤28 m |
| Alan hesabı | Kare içine kırpılmış disk birleşimi; örtüşmeler bir kez |
| Ana sayısal hesap | 1 m hücre merkezleri, 10.000 nokta |
| Doğrulama | 0,1 m ızgara ve bağımsız düşey kesit integrali |
| Rastgelelik | NumPy default_rng, PCG64; koordinatlar tam hassasiyetle kaydedilir |
| Ana örnek | Seed 42; eski raporla aynı üreteç ve üretim sırası |
| Kopuk örnek | Seed 14; öğretici seçim, tipik örnek iddiası yok |

28 m eşitliği dahil edilir. Ana hesapta epsilon eklenerek menzil büyütülmez. Hareket, gölgelenme, yönlü bağlantı, enerji tükenmesi ve paket kaybı başlangıç modelinde yoktur.

## 3. Matematiksel çekirdek ve ölçüt sözleşmesi

Sensörler P={p1,…,p50}; sink s=(50,50). G=(V,E), V=P∪{s}. E={(u,v):u≠v, ||u−v||₂≤rc}. Her yönsüz kenar bir kez sayılır. Sink kenarları E'ye dahildir; ayrıca sensor_edges ve sink_edges alt sayıları tutulur.

R={i: G'de s'den pi'ye yol var}. BFS bu kümeyi, atlama sayılarını ve bir arama ağacını üretir. BFS komşu dolaşım sırası değişirse parent ve ziyaret sırası değişebilir; erişilebilir küme ve en kısa atlama sayısı değişmez. Yeniden üretilebilir arama ağacı için komşular kimliğe göre sıralanır.

C_geo=|Ω∩(∪i D(pi,rs))|/|Ω|.

C_eff=|Ω∩(∪i∈R D(pi,rs))|/|Ω|.

Kayıp alan=|Ω∩(∪i D(pi,rs)) \ (∪i∈R D(pi,rs))|. Kayıp, erişilemeyen sensörlerin disk alanlarının basit toplamı değildir: erişen sensörlerle ortak alan çıkarılmalıdır.

Temel sonuçlar: kenar sayısı, bileşen sayısı ve büyüklükleri, erişen/erişemeyen sensörler, erişim oranı |R|/50, C_geo, C_eff, aradaki yüzde puan farkı, maksimum ve ortalama erişilebilir atlama sayısı. Ulaşılamayan düğümlerin hop değeri -1 veya null'dır; ortalamaya sıfır gibi eklenmez.

Sonraki ölçütler: 2-kapsama, alan başına kapsama çokluğu, en büyük bileşen, articulation point, bridge, sink'e özgü kritik düğüm etkisi, arıza sonrası kapsama korunum oranı. Genel articulation point sayısı, sink'ten kopan sensör sayısına eşit değildir; her silmenin sink bileşeni ayrıca ölçülür. Sink kritik düğüm listesine karıştırılmaz.

## 4. Dört yerleşimin üretim sözleşmesi

Danışman alan, N, rs, rc ve sink'i sabitlemiştir. Ancak sınır payı, ızgara aralığı, faz ve Vogel ölçeği bütün ayrıntılarıyla belirtilmemiştir. Aşağıdaki tercihler ilk koordinat teslimi için **önerilen sürüm 1** tanımıdır; hocanın verdiği zorunlu parametreler gibi sunulmaz. Sonuçlara bakıp sessizce değiştirilmeyecektir.

### 4.1 Rastgele

xi,yi bağımsız U(0,100); i=1…50. Ana örnek seed 42. Anahtar ayrıntı, NumPy'nin (50,2) boyutlu tek üretim çağrısıdır: x dizisini ve y dizisini ayrı çağrılarda üretmek aynı seed ile farklı koordinatlar verir. Koordinatlar CSV'nin gerçek deney girdisidir. JavaScript'te aynı tamsayı seed kullanmak aynı yerleşimi garanti etmez; arayüz CSV/JSON koordinatlarını okur.

### 4.2 Yaklaşık kare ızgara: 7-7-7-8-7-7-7

Satır sayıları n=(7,7,7,8,7,7,7), j=0…6. Önerilen eşit aralık d=12,5 m. yj=12,5+j·12,5. Satır içi xij=(100−(nj−1)d)/2+i·d; i=0…nj−1. Yedi sensörlü satırlar x=12,5…87,5; sekiz sensörlü orta satır x=6,25…93,75'tir. Toplam 50 noktadır. Ek sensör nedeniyle tüm komşulukları tek ideal kare kafese ait kusursuz bir yapı değildir; adı bu nedenle yaklaşık kare ızgaradır.

Bu ilk sürüm aralığı kapsama sonucu optimize edilerek seçilmemiştir. Danışman farklı sınır payı isterse yeni layout_version açılır; eski koordinatlar korunur.

### 4.3 Şaşırtmalı satırlar: sonlu üçgen kafes

Bal peteği köşelerine sensör yerleştirilmez. Temel kafes vektörleri a1=(d,0), a2=(d/2,√3·d/2). Önceki satır sayısı vektörünü yalnızca N=50'yi açık biçimde sağlamak için kullanmak mümkündür; bu üçgen yöntem için danışmandan gelen bir zorunluluk değildir.

Önerilen patch: j=0…6, i=0…nj−1, d=12,5 m; ham xij=d·(i+(j mod 2)/2), ham yij=j·√3·d/2. Bütün nokta kümesinin sınırlayıcı kutusu, tek bir öteleme ile (50,50)'ye merkezlenir. x ve y ayrı ölçeklenmez; aksi halde eşkenar komşuluk geometrisi bozulur. Ham yatay açıklık 93,75 m, düşey açıklık yaklaşık 64,952 m'dir; kare sınırlarında eşit boşluk oluşmaz. Bu özellik sonuçla birlikte açıkça gösterilir.

Alternatif büyük kafesi kırparak 50'ye indirmekse, seçme sırası ve eşitlik bozma kuralı gerekir; “rastgele birkaç noktayı at” kabul edilmez. İlk patch ile bu alternatif karşılaştırılacaksa ayrı yöntem sürümleri olarak raporlanır. Kenar noktalarının seçimi başarıyı belirleyebilir.

### 4.4 Vogel ayçiçeği spirali

Altın açı α=π(3−√5)≈137,507764°. Önerilen doğal disk sürümü: i=0…49, ri=R·√((i+1/2)/50), θi=iα+θ0, pi=(50+ri cosθi,50+ri sinθi); R=50 m ve θ0=0. Bu, hücre merkezine benzer yarım indeksli Vogel varyantıdır; r=c√i indekslemesiyle aynı koordinatlar değildir. Varyant adı ve formül kaydedilir.

Bütün sensörler aynı kare alan içinde kalır ancak merkezleri doğal olarak içteki diskte bulunur. Köşe erişimi bir sınırlılık olabilir. Bu sonuç, karedeki Vogel performansının parçasıdır; sensörleri keyfî ekleyerek veya sonuçtan sonra dışarı taşıyarak düzeltilmez. Aynı fiziksel alanı kullanmak, tüm yöntemlerin aynı merkez dağılımını kullanması demek değildir.

İkincil duyarlılık deneyi: klasik r=c√i sürümü, faz dönüşleri ve önceden belirlenmiş kare uyarlaması. Kare uyarlaması uygulanırsa artık saf Vogel olmadığı açıkça adlandırılır. Ana tabloda en iyi fazı seçip rastgele yöntemle kıyaslamak seçim yanlılığı yaratır; bütün yöntemlere eşit ayar bütçesi gerekir.

Artımlı büyüme deneyi ayrı sözleşmedir: c sabit kalmalı; N arttıkça eski pi değişmemeli. Sabit kareyi her N'de yeniden dolduran normalizasyon bu özelliği sağlamaz. Bu iki soruya tek deneyle cevap verilmez.

**Bir sonraki somut teslim:** Her yöntem için algoritma açıklaması, 50 satırlık koordinat CSV'si, sensör kimlikli yerleşim görseli, sınır kutusu ve en yakın komşu uzaklık özeti. Bunlar sabitlendikten sonra karşılaştırma tablosu üretilecek.

## 5. Yazılım mimarisi: önce modüler analiz çekirdeği

Başlangıçta tek Python paketi ve komut satırı yeterlidir. Mikroservis, MQTT, veritabanı ve React bilimsel sonucun ön koşulu değildir. Analiz çekirdeği sunucu, veritabanı veya arayüz import etmez.

```text
Senaryo + koordinatlar
        ↓
Yerleşim üreticisi → alan/koordinat doğrulama
        ↓
Algılama modeli       İletişim modeli
        ↓                    ↓
Kapsama maskesi         Kenarlar → BFS / bileşenler
        └──────────┬───────────┘
                   ↓
         Geometrik / etkin ölçütler
                   ↓
      Ham veri + grafik + rapor + manifest
```

Önerilen sonraki depo yapısı:

```text
src/wsn/domain.py            senaryo ve sonuç veri tipleri
src/wsn/layouts/             random, square50, triangular50, vogel
src/wsn/sensing.py           disk maskesi; daha sonra olasılıksal model
src/wsn/communication.py     disk grafı; daha sonra LOS/PRR
src/wsn/graph_analysis.py    BFS, bileşenler, kritik düğümler
src/wsn/coverage.py          ortak grid, alan kırpma, çoklu kapsama
src/wsn/failures.py          rastgele, bölgesel, hedefli arızalar
src/wsn/metrics.py           oranlar, farklar, dayanıklılık
src/wsn/experiments.py       tekrarlar, çıktı manifesti, özetler
src/wsn/reporting.py         CSV/JSON, bilimsel grafikler, PDF
configs/                    sürümlü senaryo dosyaları
experiments/                tek koşu ve toplu koşu CLI
services/api/               sonraki FastAPI uygulaması
services/simulator/         sonraki telemetri simülatörü
frontend/                   sonraki studio ve panel
migrations/                 sonraki veritabanı şeması
results/<run_id>/           değiştirilmeyen deney çıktıları
tests/                      çekirdek, entegrasyon ve gerekli uçtan uca kontroller
```

Temel işlevler: generate_layout(config)->Layout; build_graph(layout,radio,alive)->Graph; bfs(graph,sink_id)->Reachability; coverage(layout,sensing,grid,alive,reachable)->CoverageResult; evaluate(...)->Metrics. Maske hesapları aynı örnekleme noktalarını kullanır. Erişilebilir sensör seçimi mesafe kuralına tekrar yazılmaz; BFS'nin çıktısı kullanılır.

## 6. Veri sözleşmeleri ve yeniden üretilebilirlik

Scenario: schema_version, layout_version, area_polygon, unit='m', sensor_count, sensing_model, radio_model, radii, sink, layout_seed, failure_seed, replicate_id, grid_step, obstacle_policy.

Layout: id, scenario_hash, algorithm, algorithm_version, parameters, sensors[{id,x_m,y_m}], sink{id,x_m,y_m}. Koordinatlar sayı olarak tam hassasiyetle saklanır; yalnızca ekranda yuvarlanır.

GraphResult: nodes, undirected_edges, sink_edges, component_members, reachable_ids, unreachable_ids, hops, parents, bfs_order, active_sensor_ids.

CoverageResult: method, step_m, sample_count, geometric_fraction, effective_fraction, k_coverage, lost_fraction, geometric_area_m2, effective_area_m2. Fraction iç veri tipinde 0–1; yüzdelik dönüşüm yalnızca raporlama katmanındadır.

RunManifest: UTC zamanı ve gösterim saat dilimi, kaynak kod commit'i veya kod SHA-256, Python ve bağımlılık sürümleri, senaryo ve koordinat dosyası özetleri, kullanılan seed'ler, komut, sonuç dosyaları, test durumu. Aynı seed farklı RNG ailesinde aynı sonucu garanti etmez. Yalnız seed saklamak yeterli değildir.

Arıza sonrası erişim için iki payda birlikte tutulur: |R_alive|/50 ve |R_alive|/N_alive. N_alive=0 ise ikinci oran tanımsız/null'dır. Böylece bütün ağ arızalıyken yanlışlıkla %100 erişim gösterilmez. Sink algılama paydasına eklenmez.

## 7. Deney protokolü

### Başlangıç ve dört yöntem

Ana örnek mevcut seed 42 olarak korunur. Dört yöntemin aynı fiziksel ayarları ve aynı kapsam grid'i kullanılır. Rastgele yöntem için önceden sabitlenen en az 30, tercihen 100–1000 seed değerlendirilir. Düzenli bir yöntemi aynı koordinatlarla 100 kez çalıştırmak 100 bağımsız yerleşim örneği üretmez; tek geometrik sonuç olarak raporlanır. Faz/öteleme duyarlılığı yapılacaksa baştan tanımlanan ayrı bir deney ailesidir.

Tekil tabloyla dağılım tablosu ayrılır: seed 42'nin sonucu, rastgele ortalamasıymış gibi sunulmaz. Ortalama, medyan, standart sapma, aralık ve tekrar sayısı birlikte verilir. Ortalama güven aralığı konumsal grid hatasını veya gerçek radyo belirsizliğini kapsamaz.

### Duyarlılık

Önce N=50, rs=12, merkez sink sabittir. İletişim yarıçapı için önceden sabitlenen rc={16,20,24,28,35} m taranabilir; eski HTML de bu değerleri içerir. Daha sonra sink'in kenarda olması, farklı N ve rs/rc oranları ayrı deney ailesidir. Her değişkenin etkisi izole edilir. Başarılı koşullar seçilerek diğerleri saklanmaz.

### Arıza deneyleri

- Rastgele bağımsız arıza: her sensör p olasılıkla düşer; gerçek düşen sayısı değişir.
- Sabit sayıda arıza: tam k sensör uniform seçilir. Bu model öncekiyle aynı değildir.
- Bölgesel arıza: aynı fiziksel daire merkezi ve yarıçapı dört stratejiye uygulanır. Farklı sayıda sensör etkilenebilir; bu da kaydedilir.
- Hedefli arıza: derece, betweenness veya ölçülen sink etkisi sırası; sabit/adaptif sürüm ve eşitlik bozma kimliği kaydedilir.

Her arızada düğüm ve kenarlar kaldırılır, BFS yeniden çalışır, sağlam sensörlerin geometrik kapsaması ile onların erişilebilir altkümesinin etkin kapsaması ayrı bulunur. Sink arızası ayrı senaryodur.

Dayanıklılık eğrisi x ekseninde arıza oranı, y ekseninde C_eff veya C_eff(p)/C_eff(0) taşır. Başlangıç değeri sıfırsa normalize oran null'dır. Önceden seçilen aynı p aralığında trapez integral AUC hesaplanır. Mutlak C_eff ve normalize eğri birlikte raporlanır; düşük başlangıç kapsaması yüksek korunum oranıyla gizlenmez.

Rastgele senaryo tohumları yerleşim ve arıza için ayrılır. Dört strateji aynı tekrar kimliğiyle eşlenir. Güven aralıkları gerekiyorsa aynı yerleşimin içindeki arızalar bağımsız yerleşim sayılmadan, yerleşim düzeyinde veya hiyerarşik bootstrap ile hesaplanır. Bölgesel arızalarda aynı mekânsal olaylar kullanılır. Rastgele düğüm arızalarında ortak uniform sayılar ancak kimlik eşlemesi açık olduğunda kullanılmalıdır.

## 8. Doğrulama ve performans

Zorunlu kontroller: 50 koordinat, alan içi noktalar, sabit kimlik, sink ayrı, ≤28 sınırı, öz kenar yok, kenarlar simetrik, elle doğrulanabilen BFS zinciri ve kopuk grup, boş kapsama, örtüşmenin iki kez sayılmaması, köşe disk kırpması, C_eff≤C_geo. Ulaşılamayan sensörlerin kendi aralarında bağlı olması sink erişimi sağlamaz.

Graf sonuçları bağımsız NetworkX veya union-find referansıyla; alan sonuçları ince grid ve disk birleşimi/integral yöntemiyle kontrol edilir. Mevcut teslimde union-find ve düşey kesit integrali kullanıldı. Shapely kullanılmadığı halde Shapely doğrulaması yapıldı denmez.

1 m grid yaklaşık sonuçtur. İnce grid farkı ölçülür; yakın yöntemler arasında fark bu sayısal belirsizlik düzeyindeyse güçlü sıralama iddiası kurulmaz. Rasterda %100, sürekli alanda tam kapsamanın matematiksel kanıtı değildir.

N=50 için tüm çiftler 1275 olası kenardır; O(N²) yeterlidir. BFS O(V+E). Büyük N'de mekânsal indeks düşünülebilir. P örnekleme noktasında temel kapsama O(NP)'dir. Sabit yerleşimde sensör başına maskeler önceden hesaplanabilir; arıza durumlarında erişen sensörlerin maskeleri birleştirilir. Bellek maliyeti N×P bit/byte tercihine göre ölçülmelidir. Çoklu deneyler sınırlı işçi sayısıyla çalışır; çekirdek sayısı ve bellek ölçülmeden bütün makineye paralellik açılmaz.

## 9. Platformun sonraki mimarisi

### Modül A: Tasarım Stüdyosu

Senaryo tanımlama → koordinat üretme → analiz → sürümlü karşılaştırma → seçili yerleşimi deployment snapshot olarak dondurma. Aynı çekirdek CLI ve API tarafından çağrılır. Uzun deney HTTP isteği içinde bekletilmez; iş kimliği, ilerleme ve çıktı manifesti olur. İlk uygulamada tek arka plan işçisi ve SQLite iş kaydı yeterli olabilir; ihtiyaç olursa kuyruk eklenir.

### Modül B: Operasyon Paneli

Başlangıçta donanım yerine simülatör. Simülatör telemetri üretir; uygulama ölçüm durumunu ve haberleşme durumunu ayrı saklar. Bir sensör aktif ama sink'e erişemiyorsa arızalı diye etiketlenmez. Gecikmiş telemetri tek başına fiziksel arıza kanıtı değildir; timeout durumunun güveni ve son iletişim zamanı gösterilir.

**Önemli model sınırı:** Sensör simülatörlerinin hepsi merkezi MQTT broker'a doğrudan yayın yaparsa gerçek çok atlamalı WSN oluşmaz. Simülasyon modunda uygulama, hesaplanan graf ve erişim durumuna göre sink'e teslimi modellemeli; kopuk sensör ölçümleri varsa ayrı tanılama kanalında tutulmalıdır. Böylece panelde “sink'e ulaştı” ile simülatörün ürettiği veri karışmaz. MQTT taşıması, araştırılan radyo ağı değildir.

### Bileşen seçimi

- Analiz: Python, NumPy; NetworkX referans/ileri graf analizleri, Shapely gerektiğinde geometrik işlemler.
- Deney: Python CLI, sürümlü JSON/YAML, CSV/JSON; çok büyük veri yoksa Parquet şart değil.
- API: FastAPI, Pydantic; canlı durum için WebSocket.
- Mesajlaşma: Mosquitto MQTT; yalnız canlı telemetri aşamasında.
- Kalıcılık: önce dosyalar; platform aşamasında PostgreSQL. TimescaleDB, veri hacmi gerekçelendirirse.
- Arayüz: React ve TypeScript; 50 nokta için SVG yeterli, büyük örneklerde Canvas. Bilimsel hesaplar tarayıcıda ikinci bir bağımsız implementasyona dönüşmez.
- Çalıştırma: analiz için Python ortamı; platform servisleri için Compose. Bu tasarım, Compose'un bugün mevcut olduğu anlamına gelmez.

### Önerilen API sözleşmeleri

POST /scenarios; POST /layouts; POST /runs; GET /runs/{id}; GET /runs/{id}/artifacts; POST /deployments; GET /deployments/{id}/state; WS /deployments/{id}/events. İstek/yanıtlar schema_version taşır. Çalışan deneyler başlangıç konfigürasyonunu değiştiremez. Yeniden çalıştırma yeni run_id üretir.

### MQTT olayları

Konu örneği: sites/{site_id}/deployments/{deployment_id}/sensors/{sensor_id}/telemetry. Payload: schema_version, event_id, sensor_id, observed_at, seq, measurement_type, value, unit, quality. Durum olayı ayrıca event_type ve reason taşır. QoS1 yinelenen teslim üretebilir; event_id ile idempotency sağlanır. Ağ teslim modeli ve normalizasyon verisi olayla ilişkilendirilir.

### Kalıcı kayıtlar

sites, scenarios, layouts, sensors, deployments, experiment_runs, artifacts, measurements, state_events, alerts, alert_acknowledgements, audit_log. Deployment immutable layout sürümüne bağlıdır. Sensör kimliği deployment kapsamında benzersizdir. Zaman serisi ölçümüyle yeniden hesaplanan graf sonucu ayrı tablolardadır. Silinen/güncellenen eski yerleşim geçmiş ölçümleri bozmaz.

### Tutarlılık ve geri besleme

Bir arıza olayı → yeni monoton state_version → alive kümesi → BFS ve kapsama → sonuç snapshot → veri tabanına kayıt → aynı sürümle WebSocket yayını. Daha eski hesap sonucu daha yeni durumu ezemez. Tekrar teslim edilen olay ikinci kez arıza oluşturmaz. Kullanıcı paneli state_version ile tutarlı tek snapshot gösterir.

Operasyon verisi ancak veri kalitesi kontrolünden sonra yeni arıza senaryosunun dağılımına girdi olur. Geçmişe uydurulmuş model aynı veride başarı iddiası üretmez; zaman içinde eğitim/doğrulama ayrımı yapılır. Birkaç arıza kaydı üretim tesisi için güvenilir olasılık modeli sağlamaz.

### Yetki ve işletim

Operatör izler ve alarm onaylar; mühendis senaryo ve yerleşim yönetir; yönetici kullanıcı yönetir. Rol kontrolü sunucuda yapılır. MQTT konuları site/deployment ile sınırlandırılır; parolalar depo veya rapora yazılmaz. UTC kayıt, Europe/Istanbul kullanıcı gösterimi kullanılır. Panelin bu araştırma sürümü sertifikalı tesis güvenlik sistemi olarak tanıtılmaz.

## 10. Aşama kapıları ve somut teslimler

| Aşama | Teslim | Tamamlanma koşulu |
| --- | --- | --- |
| A0 | Mevcut rastgele deneyin raporu | Seed 42 ve 14 yeniden üretilir; model ve test kanıtı bulunur |
| A1 | Dört algoritma, koordinatlar ve görseller | Her biri tam 50; formül, sınır ve faz açık; ortak fiziksel koşullar |
| A2 | Karşılaştırma tablosu ve rapor | Aynı grid/graf tanımı; tekil ve çoklu seed sonuçları ayrı |
| A3 | Arıza ve menzil duyarlılığı | Önceden sabit protokol; ham tekrarlar; belirsizlik ve AUC tanımı |
| A4 | API ve simülatör | API sonucu CLI ile aynı; kopuk sensör sink'e teslim edilmiş görünmez |
| A5 | Tasarım ve operasyon arayüzleri | Sürümlü yerleşim kurulumu ve tutarlı arıza etkisi gösterilir |
| A6 | Geri besleme ve sunum | Tek komutla deney; veri-kod sürümü; iddialar bulguyla sınırlı |

Takvim ders yoğunluğu ve danışman geri bildirimiyle belirlenecek. A0 tamamlanmadan ürün arayüzüne, A1 sabitlenmeden yöntemlerin üstünlük iddiasına geçilmez. Bu teslim A0'ı kanıtlar; A1–A6 için uygulanabilir tasarımdır.

## 11. Bilinen riskler ve karar kaydı

- **Sınır yanlılığı:** N=50'de çevre yerleşimi büyük etki yaratır. Her algoritmanın fazı, aralığı ve seçme kuralı sürümlenir.
- **Başlangıçta tüm yöntemler bağlı çıkabilir:** Bu sonuç geçerlidir. Etkin kapsama eşitliğini görünmez kılmak için menzil sonradan değiştirilmez; önceden belirlenen duyarlılık deneyi ayrı verilir.
- **Aşırı kapsam:** Canlı panel bilimsel çekirdeği geciktirmemeli. Öncelik A0–A3.
- **Gerçek iletişim iddiası:** BFS'nin gösterdiği topolojik olanak ile gecikme, PDR ve enerji ayrı ölçümlerdir. İletişim performansı daha geniş ele alınacaksa sonraki modelde paket üretim hızı, yönlendirme, MAC/kuyruk, PRR ve zaman modeli gerekir.
- **Eksik kaynak:** Caldin 2026 eki temin edilmeden kaynakça veya ana hipotezin kanıtı yapılmaz. Bu eksiklik A0–A3'ü durdurmaz.
- **Bilimsel özgünlük:** Şu aşamada savunulabilir vaat, eş koşullu karşılaştırma ve ortak çekirdekle arıza etki gösterimidir. “İlk kez” ve “optimal” ifadeleri kullanılmaz.
