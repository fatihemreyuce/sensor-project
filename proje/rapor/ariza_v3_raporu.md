Yerleşim Stratejilerinin
İstatistiksel Karşılaştırması
ve Sensör Arızaları

Korunan 400 temel yerleşim • 32.000 yeni arıza deneyi

Fatih Emre Yüce • 11 Kasım 2026 • Danışman geri bildirimi sonrası sürüm v3

Bu rapor mevcut dört yerleşim yöntemini ve her yöntemin 100 seedli konfigürasyonunu korur. Temel karşılaştırma rc=28 m’de tamamlanmış; yöntem farkları test, etki büyüklüğü ve güven aralıklarıyla değerlendirilmiştir. Ardından bağımsız sensör arızaları ve dairesel bölgesel arızalar eklenmiştir. Sink bütün deneylerde çalışır kalmıştır.

| Korunan koşul | Değer |

| --- | --- |

| Alan / sensör / sink | 100 × 100 m / 50 sensör / (50,50) m |

| Algılama / temel iletişim | rs=12 m / rc=28 m |

| Rastgele arıza | p={0,05;0,10;0,20}; 100 seed × 10 tekrar / yöntem / p |

| Bölgesel arıza | Rf={15;25} m; 25 merkez / yarıçap / temel yerleşim |

| Belirsizlik | 100 temel yerleşim kümesiyle 10.000 bootstrap yeniden örneği |

## Başlıca bulgular

Korunan rc=28 m sonuçlarında rastgele yerleşimlerin 93/100’ü, diğer üç yöntemin 100/100’ü tam sink erişimi göstermektedir. Altı yöntem çifti ve iki kapsama ölçütündeki 12 karşılaştırma, Holm düzeltmesinden sonra anlamlıdır. Bulgular mevcut üretim kurallarına koşulludur; yöntemlerin bütün olası koşullardaki sıralaması olarak yorumlanmaz.

| Yöntem | Referans C_eff (%) | p=0,20 C_eff (%) | Rf=25 m C_eff (%) |

| --- | --- | --- | --- |

| Rastgele | 85,86 | 78,77 | 69,54 |

| Yaklaşık kare | 88,52 | 84,03 | 74,84 |

| Üçgen kafes | 81,09 | 77,43 | 68,38 |

| Vogel | 89,36 | 84,53 | 76,27 |

Tablo 1. Arızalı değerler arıza sonrası mutlak kapsama yüzdeleridir; yüzde kayıp değildir. Bölgesel değerler verilen 25 hasar merkezinin ortalamasıdır.


---


# 1. Korunan referans ve deney sözleşmesi

Önceki aktif çalışma arsiv/v2_1_referans_2026-11-11/ altında dosya özetleriyle saklandı. Mevcut veri/deneyler.json dosyası yeniden üretilmedi veya değiştirilmedi. Her yöntemin seed 0–99 arasındaki 100 kaydı seçilerek veri/ariza_v3/referans.json içinde koordinatları, seedleri ve dokuz menzil sonucu ile donduruldu.

Rastgele yerleşimde seed sensör koordinatlarını belirler. Yaklaşık kare, üçgen ve Vogel’de seed, v1 temel geometrisinin yönelim ve öteleme fazını seçer. Bu ayrım önceki protokolle aynıdır. Yeni sensör konumları üretilmedi, başarısız seedler elenmedi ve sensör kimlikleri değiştirilmedi.

| Deney ailesi | Yöntem sayısı | Temel yerleşim | Koşul / tekrar | Toplam |

| --- | --- | --- | --- | --- |

| Arızasız temel | 4 | 100 / yöntem | rc=28 m | 400 |

| Rastgele arıza | 4 | 100 / yöntem | 3 p × 10 tekrar | 12.000 |

| Bölgesel arıza | 4 | 100 / yöntem | 2 Rf × 25 merkez | 20.000 |

Dokuz iletişim menzili {8,12,16,20,24,28,32,35,40} m korunmuştur; bu tarama ayrı bir duyarlılık analizidir. Arıza deneyleri yalnız önceden belirlenen rc=28 m’de yapılır. Sonuçlara bakılarak temel menzil değiştirilmemiştir.

Kapsama, kare içine kırpılmış algılama disklerinin birleşimidir. Örtüşmeler bir kez sayılır. Yeni ve referans sonuçlar ortak 0,5 m hücre merkezi ızgarasında karşılaştırılır. Harita 1 m hücrelerle çizilir; gösterim çözünürlüğü ana hesapla karıştırılmamalıdır.

## Dondurulan kaynak dosyasının SHA-256 özeti

b0f2a65a4b4500c2ae3fa84e1bae3d19
13ceb6d76563af5dff16bc2a2f653e29

Yeni protokol ayarlar/ariza_v3.json dosyasında, arıza sonuçları hesaplanmadan önce kaydedilmiştir. Kayıt yereldir; dış bir bilimsel ön kayıt platformuna başvurulduğu iddia edilmez.


---


# 2. Ölçütlerin açık tanımları

| Ölçüt | Tanım ve payda |

| --- | --- |

| C_area | Çalışan sensörlerin kare içinde kapsadığı birleşim alanı / 10.000 m². |

| R_sink | Sink’e erişen çalışan sensör sayısı / başlangıçtaki 50 sensör. |

| R_alive | Sink’e erişen çalışan sensör sayısı / çalışan sensör sayısı. Hiç çalışan sensör yoksa null. |

| C_eff | Yalnız sink’e erişen çalışan sensörlerin kare içindeki birleşim alanı / 10.000 m². |

| Kenar sayısı | Çalışan sensörler ve sink arasındaki yönsüz bağlantı sayısı; her kenar bir kez. |

| Bağlı bileşen | Yalnız çalışan düğümlerin grafındaki bileşen sayısı; izole sink bir bileşendir. Arızalı düğüm bileşen sayılmaz. |

| Articulation point (AP) | Grafından çıkarılması bileşen sayısını artıran düğüm. Genel AP sayısı sink’i de içerir; sensör-only sayı ve sink bayrağı ayrıca saklanır. |

| Sink’e kritik sensör | Sink bileşenindeki articulation sensör; çıkarılırsa en az bir başka erişen sensör sink’ten kopar. Sink bu sensör listesine katılmaz. |

| Ortalama minimum hop | Erişebilen çalışan sensörlerin BFS atlama ortalaması. Sink ve erişilemeyenler hariç; erişen sensör yoksa null. |

Alan ve erişim oranları yüzde olarak raporlanır. Farkların birimi yüzde puandır. Örnek: 40 çalışan sensörün tamamı erişirse R_sink=%80, R_alive=%100 olur. Çalışanların erişimi korunurken başlangıç sensör bütçesine göre hizmet azalabilir.

Articulation point sayısı, şu anda kopuk sensör sayısıyla aynı değildir. Sink’ten kopuk başka bir bileşendeki AP, sink erişimini etkilemeyebilir. Bu nedenle AP kimlikleri ve sink’e kritik sensör kimlikleri ayrı tutulur. Sink’in AP olarak işaretlenmesi bir topolojik sınıflamadır; bu sürümde sink arızası uygulanmaz.


---


# 3. Temel graf ölçütlerinin özeti · rc=28 m

| Yöntem | Kenar ort. ± SS | Bileşen ort. ± SS | Tam sink erişimi | Ort. minimum hop ± SS |

| --- | --- | --- | --- | --- |

| Rastgele | 245,75 ± 23,79 | 1,07 ± 0,26 | 93/100 | 2,07 ± 0,18 |

| Yaklaşık kare | 348,03 ± 1,05 | 1,00 ± 0,00 | 100/100 | 1,71 ± 0,03 |

| Üçgen kafes | 340,09 ± 0,81 | 1,00 ± 0,00 | 100/100 | 1,69 ± 0,03 |

| Vogel | 303,69 ± 0,66 | 1,00 ± 0,00 | 100/100 | 1,71 ± 0,02 |

Tablo 3. Her satır 100 temel yerleşimin özetidir. Hop değeri önce her yerleşimin erişebilen sensörleri üzerinde, sonra 100 yerleşim üzerinde ortalanır. Böylece çok sensörü erişen bir yerleşime sessizce daha fazla ağırlık verilmez. SS, yerleşimler arasındaki standart sapmadır.

| Yöntem | Kenar min–maks. | Bileşen min–maks. | Hop min–maks. | AP ort. |

| --- | --- | --- | --- | --- |

| Rastgele | 185–312 | 1–2 | 1,76–2,62 | 0,40 |

| Yaklaşık kare | 346–352 | 1–1 | 1,60–1,76 | 0,00 |

| Üçgen kafes | 338–342 | 1–1 | 1,62–1,78 | 0,00 |

| Vogel | 302–305 | 1–1 | 1,66–1,78 | 0,00 |

## Yorum sınırı

Daha fazla kenar tek başına daha yüksek kapsama veya enerji verimliliği kanıtı değildir. Bir bileşenli graf yol varlığını gösterir; tek sensör arızasına dayanıklılık anlamına gelmez. Minimum hop fiziksel gecikme değildir. Mevcut modelde parazit, kuyruk, radyo paket kaybı ve enerji hesaplanmaz.

Kenar, bileşen, tam erişim ve hop için bütün özetler veri/ariza_v3/graf_ozeti.csv içinde; bu ölçütlerin temel kayıtları tum_deneyler.json.gz dosyasının baseline bölümünde saklanır.


---


# 4. Yöntemler arası istatistiksel yaklaşım

Birincil çıkarım, rc=28 m’deki 100 seed bloğu üzerinden yapılır. Aynı seed indeksleri yöntemler arasında korunur. Düzenli yöntemlerin faz ve açı üreteçleri ortak seed akışlarını kullandığından kovaryans göz ardı edilmez. Rastgele koordinat üretiminin anlamı farklıdır; eşleşme aynı fiziksel yerleşim veya aynı hasar noktası demek değildir.

Her yöntem çifti için d_s=C_A,s−C_B,s farkları oluşturulur. İki yönlü eşlenmiş t-testi H0:E[d_s]=0 hipotezini değerlendirir [K1]. Seed bloklarının bağımsız ve sonlu varyanslı farklar üretmesi varsayılır. n=100 için ortalama üzerinde yaklaşık çıkarım yapılır; farkların tam normal dağıldığı kanıtlanmış değildir.

Altı yöntem çifti × iki sonuç ölçütü = 12 test tek aile kabul edilir. Holm step-down düzeltmesiyle aile düzeyinde α=0,05 kontrol edilir [K2]. Sonuç görüldükten sonra test ailesi veya temel rc değiştirilmez.

## Etki büyüklüğü ve fark aralıkları

Ham etki = d̄ (yüzde puan); Cohen d_z = d̄ / s_d; Hedges g_z = J(99)·d_z.

J, gamma fonksiyonlu küçük örnek düzeltmesidir. d_z/g_z, eşlenmiş farkın standart sapmasını kullanır; seed eşleşmesine bağlıdır. Ham yüzde puan farkı pratik yorumun merkezindedir. Etiket eşiklerinden otomatik “küçük/büyük etki” sonucu çıkarılmaz.

10.000 paired seed-bootstrap örneğiyle ham farkın ve standartlaştırılmış etkinin noktasal %95 percentile aralıkları elde edilir [K3]. Bütün yöntemlerde aynı seed indeksleri birlikte yeniden örneklenir. Ayrıca 12 karşılaştırma için Bonferroni t aralıkları verilir: her tekil aralığın düzeyi 1−0,05/12, aile kapsaması yaklaşık en az %95’tir. Bunlar noktasal bootstrap aralıklarıyla aynı şey değildir.

## Geometrik kapsama karşılaştırmaları

| A − B | Fark (puan) | %95 bootstrap GA | Aile-%95 t GA | Hedges g_z | g_z %95 GA | Holm p |

| --- | --- | --- | --- | --- | --- | --- |

| Rastgele − Yaklaşık kare | -2,34 | -3,19 – -1,51 | -3,63 – -1,05 | -0,53 | -0,73 – -0,34 | &lt;0,0001 |

| Rastgele − Üçgen kafes | 5,09 | 4,29 – 5,87 | 3,88 – 6,29 | 1,23 | 0,96 – 1,59 | &lt;0,0001 |

| Rastgele − Vogel | -3,18 | -3,98 – -2,40 | -4,35 – -2,01 | -0,79 | -1,02 – -0,61 | &lt;0,0001 |

| Yaklaşık kare − Üçgen kafes | 7,43 | 7,04 – 7,82 | 6,84 – 8,01 | 3,70 | 3,34 – 4,25 | &lt;0,0001 |

| Yaklaşık kare − Vogel | -0,84 | -1,34 – -0,34 | -1,60 – -0,08 | -0,32 | -0,56 – -0,12 | 0,0031 |

| Üçgen kafes − Vogel | -8,27 | -8,61 – -7,91 | -8,80 – -7,73 | -4,48 | -5,26 – -3,96 | &lt;0,0001 |

Tablo 5. Fark A−B’dir. GA=güven aralığı; “Aile-%95” sütunu eşzamanlı aile t aralığıdır. Ham p, t, df, Cohen d_z ve bütün aralıklar yontem_karsilastirmalari.csv dosyasındadır.


---


# 5. Etkin kapsama farkları ve yorum

| A − B | Fark (puan) | %95 bootstrap GA | Aile-%95 t GA | Hedges g_z | g_z %95 GA | Holm p |

| --- | --- | --- | --- | --- | --- | --- |

| Rastgele − Yaklaşık kare | -2,66 | -3,62 – -1,74 | -4,11 – -1,21 | -0,53 | -0,72 – -0,37 | &lt;0,0001 |

| Rastgele − Üçgen kafes | 4,76 | 3,85 – 5,63 | 3,39 – 6,13 | 1,01 | 0,73 – 1,41 | &lt;0,0001 |

| Rastgele − Vogel | -3,51 | -4,42 – -2,63 | -4,86 – -2,15 | -0,75 | -0,95 – -0,59 | &lt;0,0001 |

| Yaklaşık kare − Üçgen kafes | 7,43 | 7,04 – 7,82 | 6,84 – 8,01 | 3,70 | 3,34 – 4,25 | &lt;0,0001 |

| Yaklaşık kare − Vogel | -0,84 | -1,34 – -0,34 | -1,60 – -0,08 | -0,32 | -0,56 – -0,12 | 0,0031 |

| Üçgen kafes − Vogel | -8,27 | -8,61 – -7,91 | -8,80 – -7,73 | -4,48 | -5,26 – -3,96 | &lt;0,0001 |

![yontem_farklari.png](../gorseller/ariza_v3/yontem_farklari.png)

Şekil 1. Sıfır çizgisi fark yokluğu; noktalar ortalama yüzde puan farkı; çubuklar noktasal %95 paired-bootstrap GA. Grafikteki aralıklar çoklu karşılaştırmaya göre ayarlı değildir; p-değerleri Holm ile düzeltilmiştir.

Bu örnekleme modeli altında 12 karşılaştırmanın tamamı Holm düzeltmesinden sonra anlamlıdır. Ancak anlamlılık farkın büyüklüğü değildir: kare−Vogel farkı yaklaşık −0,84 yüzde puandır; üçgen−Vogel farkı yaklaşık −8,27 puandır. İki sonuç aynı p-eşiği altında olsa da pratik büyüklükleri farklıdır.

Temel sonuçlar seçilen sonlu yamalara, doğal Vogel diskine ve faz/yönelim dağılımına aittir. Bu testler bütün olası kare, üçgen veya Vogel yerleşimlerinin evrensel sıralamasını kanıtlamaz.


---


# 6. Bağımsız rastgele sensör arızası

Her sensör bağımsız Bernoulli(p) ile arızalanır; p={0,05;0,10;0,20}. Her yöntem ve p için 100 temel yerleşim × 10 bağımsız tekrar = 1000 deney vardır. Toplam 12.000 koşu yapılmıştır. Arızalı sensör sayısı sabitlenmemiştir: X~Binom(50,p).

| p | E[X] | Teorik SS(X) | Deney / yöntem |

| --- | --- | --- | --- |

| 0,05 | 2,50 | 1,54 | 1000 |

| 0,10 | 5,00 | 2,12 | 1000 |

| 0,20 | 10,00 | 2,83 | 1000 |

Her (yöntem, temel seed, tekrar) için ayrı PCG64 akışından 50 uniform değer üretilir. Aynı akış p düzeylerinde eşiklenir. Böylece her p’de doğru Bernoulli/Binom marjinali ve o p içindeki bağımsız 10 tekrar korunur; p düzeyleri kasıtlı olarak eşlenmiş ve hasar kümeleri iç içedir. Yöntemler ve tekrarlar ayrı akışlar kullanır.

Bu eşleme, p arttıkça C_area, R_sink ve C_eff’in aynı koşuda artmaması kontrolünü sağlar. R_alive bir oran olduğundan zorunlu monotonluk taşımaz; bileşen ve AP sayısı da hasarla her adımda artmak zorunda değildir.

![binom_dogrulama.png](../gorseller/ariza_v3/binom_dogrulama.png)

Şekil 2. Arızalı sensör sayılarının gözlenen dağılımları ve teorik Binom(50,p) eğrileri. Bu grafik ampirik bir uyum kontrolüdür; yalnız grafiğe bakılarak kesin dağılım ispatı yapılmaz. Üretim mekanizması bağımsız uniform eşiklemeyle tanımlıdır.


---


# 7. Rastgele arıza: kapsama ve erişim eğrileri

![rastgele_ariza_egri.png](../gorseller/ariza_v3/rastgele_ariza_egri.png)

Şekil 3. Noktalar 1000 deneyin ortalaması; bantlar 100 temel yerleşimin bütün 10 tekrarıyla birlikte yeniden örneklendiği %95 küme bootstrap GA. p=0, arızasız 100 referansın özetidir; yeni bir 1000 deneme grubu değildir.

R_sink başlangıçtaki 50 sensöre göre azalır. R_alive ise yalnız çalışanlar arasındaki yol varlığını ölçer. Düzenli yöntemlerde bu aşamada çalışan sensörler çoğunlukla sink’e bağlı kalırken, sensör kaybı nedeniyle toplam algılanan alan yine de azalır. R_alive=%100, arıza olmadığı veya alanın tam kapsandığı anlamına gelmez.

Rastgele yerleşimde arızalar kapsama disklerini azaltmanın yanında röle yollarını da kesebilir; bu nedenle C_eff, C_area’dan daha fazla kayıp gösterebilir. Bu topolojik etkinin fiziksel paket kaybıyla aynı olduğu ileri sürülmez.


---


# 7.1 Rastgele arıza: sayısal sonuçlar

| Yöntem / p | C_area ort. ± SS | C_eff ort. ± SS | C_eff min–maks. | C_eff %95 küme GA |

| --- | --- | --- | --- | --- |

| Rastgele / 0,05 | 84,79 ± 4,11 | 84,39 ± 4,77 | 64,96–93,79 | 83,51 – 85,24 |

| Rastgele / 0,10 | 83,22 ± 4,42 | 82,68 ± 5,20 | 59,70–93,76 | 81,79 – 83,54 |

| Rastgele / 0,20 | 79,74 ± 4,85 | 78,77 ± 6,14 | 46,66–92,16 | 77,88 – 79,64 |

| Yaklaşık kare / 0,05 | 87,73 ± 2,10 | 87,73 ± 2,10 | 81,66–94,84 | 87,36 – 88,12 |

| Yaklaşık kare / 0,10 | 86,71 ± 2,34 | 86,71 ± 2,34 | 78,82–94,57 | 86,35 – 87,10 |

| Yaklaşık kare / 0,20 | 84,03 ± 2,93 | 84,03 ± 2,93 | 71,88–92,59 | 83,68 – 84,39 |

| Üçgen kafes / 0,05 | 80,43 ± 1,71 | 80,43 ± 1,71 | 75,81–84,67 | 80,13 – 80,73 |

| Üçgen kafes / 0,10 | 79,57 ± 1,88 | 79,57 ± 1,88 | 73,71–84,63 | 79,28 – 79,86 |

| Üçgen kafes / 0,20 | 77,43 ± 2,42 | 77,43 ± 2,42 | 67,57–83,96 | 77,15 – 77,71 |

| Vogel / 0,05 | 88,46 ± 1,34 | 88,46 ± 1,34 | 82,90–91,12 | 88,27 – 88,64 |

| Vogel / 0,10 | 87,40 ± 1,72 | 87,40 ± 1,72 | 79,03–91,09 | 87,22 – 87,58 |

| Vogel / 0,20 | 84,53 ± 2,59 | 84,53 ± 2,59 | 70,24–90,13 | 84,34 – 84,72 |

| Yöntem | p=0,05: R_sink / R_alive | p=0,10: R_sink / R_alive | p=0,20: R_sink / R_alive |

| --- | --- | --- | --- |

| Rastgele | 94,50 / 99,50 | 89,44 / 99,33 | 79,05 / 98,77 |

| Yaklaşık kare | 94,87 / 100,00 | 89,75 / 100,00 | 79,63 / 100,00 |

| Üçgen kafes | 95,06 / 100,00 | 89,98 / 100,00 | 79,78 / 100,00 |

| Vogel | 94,86 / 100,00 | 89,94 / 100,00 | 79,74 / 100,00 |

Tablo 8. Alan ve erişim değerleri yüzdedir; SS yüzde puandır. SS, 1000 gözlemin betimsel yayılımıdır. Güven aralığı ise 100 temel yerleşimi küme olarak kullanır; SS/√1000 gibi bağımsızlık varsayan bir hesap yapılmadı. Bütün altı ana ölçütün ortalama, SS, min–maks. ve GA değerleri Ek A’da ve CSV’de verilir.


---


# 8. Bölgesel arıza modeli

Hasar bölgesi merkez z ve yarıçap Rf ile tanımlanan dairedir. Rf={15,25} m ve Z={25;37,5;50;62,5;75}² kullanılır. Bu, beş x ve beş y değerinin Kartezyen çarpımıdır: her yarıçapta 25 merkez, toplam 50 sabit senaryo.

Sensör arızası koşulu: (xᵢ−zₓ)²+(yᵢ−zᵧ)² ≤ Rf².

Daire içindeki bütün sensörler graf ve algılama hesabından çıkarılır. Daire alanın dışına taşsa bile sensör seçimi aynı geometrik kuralla yapılır. Sink hasar dairesi içinde olsa dahi çalışır kalır. Arızalanan sensörlerin kimlikleri ve sayıları her koşuda kayıtlıdır.

Her yöntemin 100 temel konfigürasyonu üzerinde 50 senaryo uygulanmıştır: 4 × 100 × 50 = 20.000 deney. Bir yarıçapın yöntem ortalaması 100 yerleşim × 25 sabit merkez = 2500 gözlem üzerinden hesaplanır.

| Yöntem / Rf | Ort. arızalı sayı | C_area ort. | R_sink ort. | R_alive ort. | C_eff ort. |

| --- | --- | --- | --- | --- | --- |

| Rastgele / 15 | 3,57 | 82,44 | 92,04 | 99,10 | 81,67 |

| Rastgele / 25 | 9,85 | 72,78 | 77,01 | 95,82 | 69,54 |

| Yaklaşık kare / 15 | 4,39 | 85,71 | 91,21 | 100,00 | 85,71 |

| Yaklaşık kare / 25 | 12,05 | 75,21 | 75,62 | 99,63 | 74,84 |

| Üçgen kafes / 15 | 4,97 | 78,28 | 90,06 | 100,00 | 78,28 |

| Üçgen kafes / 25 | 12,82 | 68,55 | 74,25 | 99,84 | 68,38 |

| Vogel / 15 | 4,51 | 86,59 | 90,98 | 100,00 | 86,59 |

| Vogel / 25 | 11,92 | 76,27 | 76,17 | 100,00 | 76,27 |

Tablo 9. Aynı daire dört yerleşimde farklı sayıda sensörü etkileyebilir. Bu fark hata değil, mekânsal yoğunluk farkının parçasıdır. “Aynı sayıda arızalı sensör” dayatılmamıştır.

Bootstrap yalnız temel seedleri yeniden örnekler; her seedin 25 merkezi birlikte tutulur. Hasar merkezleri verilmiş sabit bir taramadır; sonuçlar bu merkez kümesine koşulludur. Merkezleri rastgele seçilmiş konumlarmış gibi yeniden örnekleyerek başka bir hedef dağılım tanımlanmadı.


---


# 9. Bölgesel arıza: yarıçap etkisi

![bolgesel_ariza_egri.png](../gorseller/ariza_v3/bolgesel_ariza_egri.png)

Şekil 4. Rf=0 noktası arızasız referanstır. Rf=15 ve 25 m değerleri 25 sabit merkezin ortalamasıdır. Bantlar 100 seed bloğu üzerinden %95 bootstrap aralıklarıdır.

Yarıçap büyüdükçe aynı merkez için hasar kümesi genişler; C_area, R_sink ve C_eff artamaz. Bu özellik bütün eşlenmiş bölgesel koşul çiftlerinde denetlendi. R_alive ve articulation point sayısı için aynı monotonluk kuralı geçerli değildir.

Rf=25 m’de ortalama etkin kapsama rastgelede yaklaşık %69,54, karede %74,84, üçgende %68,38 ve Vogel’de %76,27’dir. Bunlar mevcut üretim ve hasar senaryosu dağılımının ortalamalarıdır; farklı merkez aralığı veya başka sink konumu için genellenmez.


---


# 9.1 Hasar merkezi etkisi · Rf=15 m

![bolgesel_harita_15.png](../gorseller/ariza_v3/bolgesel_harita_15.png)

Şekil. Her hücre belirtilen hasar merkezinde 100 temel seedin etkin kapsama ortalamasıdır. Renk ölçeği iki yarıçap ve dört yöntemde ortaktır. Merkezin yeri ile sensör yoğunluğu ve sink’e yakın rölelerin kaybı birlikte etkili olabilir.

| Yöntem | En düşük ort. C_eff merkezi | C_eff (%) | Merkezler arası ort. min–maks. |

| --- | --- | --- | --- |

| Rastgele | (25,0, 75,0) | 80,41 | 80,41–82,34 |

| Yaklaşık kare | (25,0, 75,0) | 84,02 | 84,02–86,57 |

| Üçgen kafes | (25,0, 25,0) | 76,90 | 76,90–79,50 |

| Vogel | (25,0, 25,0) | 84,60 | 84,60–87,38 |

Tablodaki en düşük merkez, tamamı değerlendirilen sabit taramanın sonradan yapılan betimsel özetidir; temel deney koşulu bu merkeze göre değiştirilmedi. Her merkezin güven aralığı ve diğer ölçütleri bolgesel_merkez_ozetleri.csv dosyasındadır.


---


# 9.2 Hasar merkezi etkisi · Rf=25 m

![bolgesel_harita_25.png](../gorseller/ariza_v3/bolgesel_harita_25.png)

Şekil. Her hücre belirtilen hasar merkezinde 100 temel seedin etkin kapsama ortalamasıdır. Renk ölçeği iki yarıçap ve dört yöntemde ortaktır. Merkezin yeri ile sensör yoğunluğu ve sink’e yakın rölelerin kaybı birlikte etkili olabilir.

| Yöntem | En düşük ort. C_eff merkezi | C_eff (%) | Merkezler arası ort. min–maks. |

| --- | --- | --- | --- |

| Rastgele | (50,0, 50,0) | 63,04 | 63,04–70,63 |

| Yaklaşık kare | (37,5, 75,0) | 72,84 | 72,84–77,34 |

| Üçgen kafes | (50,0, 25,0) | 66,60 | 66,60–70,93 |

| Vogel | (25,0, 37,5) | 73,94 | 73,94–79,13 |

Tablodaki en düşük merkez, tamamı değerlendirilen sabit taramanın sonradan yapılan betimsel özetidir; temel deney koşulu bu merkeze göre değiştirilmedi. Her merkezin güven aralığı ve diğer ölçütleri bolgesel_merkez_ozetleri.csv dosyasındadır.


---


# 10. Bağlı bileşenler ve kritik düğümler

| Yöntem / Rf | Bileşen ort. ± SS | AP ort. ± SS (sink dahil) | Sink’e kritik sensör ort. | AP min–maks. |

| --- | --- | --- | --- | --- |

| Rastgele / 15 | 1,14 ± 0,37 | 0,67 ± 0,91 | 0,66 | 0–6 |

| Rastgele / 25 | 1,46 ± 0,62 | 1,27 ± 1,30 | 1,20 | 0–8 |

| Yaklaşık kare / 15 | 1,00 ± 0,00 | 0,00 ± 0,03 | 0,00 | 0–1 |

| Yaklaşık kare / 25 | 1,09 ± 0,29 | 0,02 ± 0,16 | 0,02 | 0–2 |

| Üçgen kafes / 15 | 1,00 ± 0,00 | 0,01 ± 0,09 | 0,01 | 0–1 |

| Üçgen kafes / 25 | 1,06 ± 0,24 | 0,14 ± 0,39 | 0,14 | 0–2 |

| Vogel / 15 | 1,00 ± 0,00 | 0,00 ± 0,00 | 0,00 | 0–0 |

| Vogel / 25 | 1,00 ± 0,00 | 0,07 ± 0,26 | 0,07 | 0–1 |

Tablo 12. AP, hasar sonrası çalışan grafın özelliğidir. AP sayısı artıp sonra azalabilir: kritik bir röle kaybolduğunda ağ zaten parçalanmış olabilir ve kalan graf daha az AP içerebilir. Bu nedenle AP sayısının azalması tek başına performans iyileşmesi olarak okunmaz.

## Simülasyonda görülenler

Arızalı sensörler gri çarpıyla yalnız eski konumlarında gösterilir; iletişim kenarları ve kapsama diskleri hesapta yoktur. Bölgesel hasar dairesi ayrıca çizilir. Altın halka, o anda sink’e kritik çalışan sensörü belirtir. AP sensör kimlikleri, sink’in AP bayrağı ve sink’e kritik sensör listesi kayıtlarda ayrıdır.

BFS yalnız seçilen sensör için minimum atlamalı yollardan birini gösterir; bütün yolları çizmez. Arızalı sensörün yolu hesaplanmaz. Çalışan fakat kopuk sensör ile fiziksel olarak arızalı sensör ayrı durumlardır.

## Sink bu aşamada arızalanmıyor

Sink hasar dairesi içinde olsa da grafın çalışan düğümü olarak tutulur. Bütün sensörler arızalıysa graf yalnız sink’ten oluşur: bileşen sayısı 1, AP sayısı 0, C_area=C_eff=R_sink=0 ve R_alive=null olur. Bu uç durum ayrı testle kontrol edilmiştir.


---


# 11. Menzil taraması: ayrı duyarlılık analizi

| rc (m) | Rastgele | Yaklaşık kare | Üçgen kafes | Vogel |

| --- | --- | --- | --- | --- |

| 8 | %2,88<br/>0/100 tam erişim | %3,04<br/>0/100 tam erişim | %3,24<br/>0/100 tam erişim | %2,44<br/>0/100 tam erişim |

| 12 | %13,98<br/>0/100 tam erişim | %5,62<br/>0/100 tam erişim | %6,96<br/>0/100 tam erişim | %20,78<br/>0/100 tam erişim |

| 16 | %51,92<br/>0/100 tam erişim | %100,00<br/>100/100 tam erişim | %100,00<br/>100/100 tam erişim | %100,00<br/>100/100 tam erişim |

| 20 | %88,42<br/>24/100 tam erişim | %100,00<br/>100/100 tam erişim | %100,00<br/>100/100 tam erişim | %100,00<br/>100/100 tam erişim |

| 24 | %98,70<br/>67/100 tam erişim | %100,00<br/>100/100 tam erişim | %100,00<br/>100/100 tam erişim | %100,00<br/>100/100 tam erişim |

| 28 | %99,62<br/>93/100 tam erişim | %100,00<br/>100/100 tam erişim | %100,00<br/>100/100 tam erişim | %100,00<br/>100/100 tam erişim |

| 32 | %99,98<br/>99/100 tam erişim | %100,00<br/>100/100 tam erişim | %100,00<br/>100/100 tam erişim | %100,00<br/>100/100 tam erişim |

| 35 | %100,00<br/>100/100 tam erişim | %100,00<br/>100/100 tam erişim | %100,00<br/>100/100 tam erişim | %100,00<br/>100/100 tam erişim |

| 40 | %100,00<br/>100/100 tam erişim | %100,00<br/>100/100 tam erişim | %100,00<br/>100/100 tam erişim | %100,00<br/>100/100 tam erişim |

Tablo 13. Arızasız 100 seedli yerleşimlerin korunmuş menzil sonuçlarıdır. Üst değer ortalama sensör erişim yüzdesi, alt değer bütün 50 sensörü erişen yerleşim sayısıdır. Buradaki menzil taraması, arıza olasılığı ile çaprazlanmış yeni bir deney değildir.

Temel yöntem testleri ve bütün arıza koşulları rc=28 m’de yürütüldü. Menzilde daha iyi görünen değer seçilip temel analiz yeniden tanımlanmadı. Bu ayrım, sonuç görüldükten sonra parametre seçimiyle oluşabilecek yanlılığı önler.

Arayüzde referans modunda dokuz rc değeri seçilebilir. Rastgele veya bölgesel arıza moduna geçildiğinde rc=28 m sabitlenir; yalnız mevcut 100 seedli temel yerleşimler kullanılır. Eski faz/yönelim taramaları referans modunda korunur.


---


# 12. Bootstrap: kümelenmeyi korumak

Rastgele arızada aynı temel yerleşimin 10 tekrarının hepsi aynı koordinatlara dayanır. Bu nedenle 1000 satır bağımsız yerleşim değildir. Her bootstrap örneğinde 100 temel seed yerine koyarak seçilir ve seçilen seedin bütün tekrarları birlikte alınır [K4]. Aynı indeksler yöntemler ve koşullar arasında paylaşılır.

Bölgesel arızada seçilen seedin bir yarıçaptaki 25 merkezinin tamamı birlikte tutulur. Merkezler sabit olduğundan yeniden örnekleme seed düzeyindedir. Her koşulun ortalaması için bootstrap dağılımının %2,5 ve %97,5 yüzdelikleri raporlanır; B=10.000, bootstrap seed=20261112.

Betimsel SS, min ve maks. bütün geçerli deney değerlerinden hesaplanır. Ortalamanın güven aralığı, bu yayılımı 1000 veya 2500 bağımsız gözlem varsayarak bölmez. R_alive ve ortalama hop tanımsız olduğunda sıfıra çevrilmez; geçerli gözlem ve küme sayıları ayrıca saklanır.

Bazı ölçütler bütün gözlemlerde aynı olabilir; örneğin AP sayısı 0 veya R_alive=%100. Böyle bir ampirik bootstrap dağılımı nokta aralığı verir. Bu aralık evrensel kesinlik veya gözlenmemiş bir olayın olasılığının sıfır olduğu anlamına gelmez. Küme bootstrap aralıkları grid hatasını ve gerçek radyo modelinin eksiklerini de kapsamaz.

## Yeniden üretim kayıtları

| Dosya | İçerik |

| --- | --- |

| referans.json | 400 temel yerleşim ve önceki dokuz menzil sonucu; kaynak SHA-256. |

| rastgele_uniformlar.npy | 4×100×10×50 uniform arıza çekilişi. |

| tum_deneyler.json.gz | 400 referans + 32.000 deney; kimlikler, BFS, AP, kritik düğümler ve bütün ölçütler. |

| ham_ariza_sonuclari.csv | Okunabilir ham ölçütler ve arızalı/ kritik sensör kimlikleri. |

| ariza_istatistik_ozeti.csv | Yöntem/koşul/ölçüt bazında ortalama, SS, min–maks., GA ve geçerli n. |

| bolgesel_merkez_ozetleri.csv | Her yöntem ve 50 hasar senaryosu için ayrı özet ve GA. |

| bootstrap_agirliklari.npy | Kullanılan 10.000 seed-kümesi ağırlığı. |


---


# 13. Doğrulama ve sonuç

Mevcut testlerle birlikte 22 test grubu geçti. Yeni arıza deneylerinin tamamında (32.000 graf) kenar sayısı, bağlı bileşen, BFS erişimi ve articulation point kimlikleri bağımsız NetworkX hesabıyla karşılaştırıldı. Kritik sensör tanımı seçili durumlarda düğüm silinip sink bileşeni yeniden hesaplanarak ayrıca denetlendi.

Arıza maskeleri kayıtlı uniform değerlerden ve bölgesel daire koşulundan yeniden üretildi. Seçilmiş deneylerin 0,5 m kapsaması önceki coverage_mask işleviyle karşılaştırıldı. İç içe hasar koşullarında C_area, R_sink ve C_eff monotonluğu; sink’in çalışır kalması ve bütün sensörlerin arızalı olduğu uç durum test edildi.

Özet ortalama ve SS değerleri bağımsız statistics.mean/stdev hesabıyla, t istatistikleri SciPy ile, küme güven aralıkları seed ortalamalarının yeniden örneklenmesiyle denetlendi. Aynı küme içindeki gözlemleri yapay olarak çoğaltmanın güven aralığını daraltmadığı birim testle kontrol edildi.

## Bilimsel sonuç

Mevcut üretim ve arıza modellerinde yerleşim stratejisi kapsama, etkin kapsama ve dayanıklılık üzerinde ölçülebilir farklar oluşturdu. Arızasız tabloda yakın görünen yöntemler ile daha büyük fark gösteren yöntemler etki büyüklüğüyle ayrıldı. Rastgele ve bölgesel arıza farklı riskleri temsil etti; aynı sayıda arızalı sensör dayatılmadı.

Bu sonuçlar 100 temel yerleşim, 50 sensör, verilen sınırlar ve birim disk iletişimiyle sınırlıdır. Hasar merkezi ve yarıçapı, kapsamanın yanı sıra sink’e yakın röleleri etkileyebilir. Sink arızası, paket kaybı, sinyal zayıflaması, enerji ve gerçek gecikme bu sürüme eklenmedi. Bir sonraki aşama danışmanın belirttiği gibi sink arızasını ayrı bir protokolle ele almaktır.


---


# Ek A. Bütün ana ölçütlerin özetleri

Aşağıdaki tabloda rastgele koşul başına n=1000, bölgesel yarıçap başına n=2500 gözlem bulunur; her grupta 100 temel seed kümesi vardır. SS betimseldir; %95 GA ortalama için küme bootstrap aralığıdır. Yüzdelik ölçütlerin SS birimi yüzde puandır. Bileşen ve AP sayım ölçütleridir.

| Yöntem | Koşul | Ölçüt | Ortalama | SS | Min–maks. | %95 küme GA |

| --- | --- | --- | --- | --- | --- | --- |

| Rastgele | p=0,05 | C_area (%) | 84,79 | 4,11 | 71,01–93,79 | 84,03 – 85,53 |

| Rastgele | p=0,05 | R_sink (%) | 94,50 | 3,85 | 70,00–100,00 | 93,98 – 94,90 |

| Rastgele | p=0,05 | R_alive (%) | 99,50 | 2,19 | 82,61–100,00 | 99,05 – 99,83 |

| Rastgele | p=0,05 | C_eff (%) | 84,39 | 4,77 | 64,96–93,79 | 83,51 – 85,24 |

| Rastgele | p=0,05 | Bileşen | 1,09 | 0,30 | 1,00–3,00 | 1,05 – 1,15 |

| Rastgele | p=0,05 | AP (sink dahil) | 0,48 | 0,74 | 0,00–5,00 | 0,37 – 0,61 |

| Rastgele | p=0,10 | C_area (%) | 83,22 | 4,42 | 68,31–93,76 | 82,46 – 83,98 |

| Rastgele | p=0,10 | R_sink (%) | 89,44 | 5,06 | 60,00–100,00 | 88,91 – 89,91 |

| Rastgele | p=0,10 | R_alive (%) | 99,33 | 2,46 | 81,40–100,00 | 98,85 – 99,68 |

| Rastgele | p=0,10 | C_eff (%) | 82,68 | 5,20 | 59,70–93,76 | 81,79 – 83,54 |

| Rastgele | p=0,10 | Bileşen | 1,13 | 0,35 | 1,00–4,00 | 1,08 – 1,19 |

| Rastgele | p=0,10 | AP (sink dahil) | 0,59 | 0,82 | 0,00–5,00 | 0,49 – 0,71 |

| Rastgele | p=0,20 | C_area (%) | 79,74 | 4,85 | 63,32–92,16 | 79,01 – 80,45 |

| Rastgele | p=0,20 | R_sink (%) | 79,05 | 6,72 | 48,00–94,00 | 78,46 – 79,60 |

| Rastgele | p=0,20 | R_alive (%) | 98,77 | 3,43 | 68,57–100,00 | 98,26 – 99,17 |

| Rastgele | p=0,20 | C_eff (%) | 78,77 | 6,14 | 46,66–92,16 | 77,88 – 79,64 |

| Rastgele | p=0,20 | Bileşen | 1,21 | 0,45 | 1,00–4,00 | 1,16 – 1,27 |

| Rastgele | p=0,20 | AP (sink dahil) | 0,89 | 1,08 | 0,00–7,00 | 0,77 – 1,02 |

| Yaklaşık kare | p=0,05 | C_area (%) | 87,73 | 2,10 | 81,66–94,84 | 87,36 – 88,12 |

| Yaklaşık kare | p=0,05 | R_sink (%) | 94,87 | 3,05 | 82,00–100,00 | 94,69 – 95,06 |

| Yaklaşık kare | p=0,05 | R_alive (%) | 100,00 | 0,00 | 100,00–100,00 | 100,00 – 100,00 |

| Yaklaşık kare | p=0,05 | C_eff (%) | 87,73 | 2,10 | 81,66–94,84 | 87,36 – 88,12 |

| Yaklaşık kare | p=0,05 | Bileşen | 1,00 | 0,00 | 1,00–1,00 | 1,00 – 1,00 |

| Yaklaşık kare | p=0,05 | AP (sink dahil) | 0,00 | 0,00 | 0,00–0,00 | 0,00 – 0,00 |

| Yaklaşık kare | p=0,10 | C_area (%) | 86,71 | 2,34 | 78,82–94,57 | 86,35 – 87,10 |

| Yaklaşık kare | p=0,10 | R_sink (%) | 89,75 | 4,18 | 74,00–100,00 | 89,51 – 89,99 |

| Yaklaşık kare | p=0,10 | R_alive (%) | 100,00 | 0,00 | 100,00–100,00 | 100,00 – 100,00 |

| Yaklaşık kare | p=0,10 | C_eff (%) | 86,71 | 2,34 | 78,82–94,57 | 86,35 – 87,10 |

| Yaklaşık kare | p=0,10 | Bileşen | 1,00 | 0,00 | 1,00–1,00 | 1,00 – 1,00 |

| Yaklaşık kare | p=0,10 | AP (sink dahil) | 0,00 | 0,00 | 0,00–0,00 | 0,00 – 0,00 |

| Yaklaşık kare | p=0,20 | C_area (%) | 84,03 | 2,93 | 71,88–92,59 | 83,68 – 84,39 |

| Yaklaşık kare | p=0,20 | R_sink (%) | 79,63 | 5,70 | 56,00–96,00 | 79,28 – 79,97 |

| Yaklaşık kare | p=0,20 | R_alive (%) | 100,00 | 0,00 | 100,00–100,00 | 100,00 – 100,00 |

| Yaklaşık kare | p=0,20 | C_eff (%) | 84,03 | 2,93 | 71,88–92,59 | 83,68 – 84,39 |

| Yaklaşık kare | p=0,20 | Bileşen | 1,00 | 0,00 | 1,00–1,00 | 1,00 – 1,00 |

| Yaklaşık kare | p=0,20 | AP (sink dahil) | 0,00 | 0,00 | 0,00–0,00 | 0,00 – 0,00 |

| Üçgen kafes | p=0,05 | C_area (%) | 80,43 | 1,71 | 75,81–84,67 | 80,13 – 80,73 |

| Üçgen kafes | p=0,05 | R_sink (%) | 95,06 | 2,96 | 82,00–100,00 | 94,89 – 95,22 |

| Üçgen kafes | p=0,05 | R_alive (%) | 100,00 | 0,00 | 100,00–100,00 | 100,00 – 100,00 |

| Üçgen kafes | p=0,05 | C_eff (%) | 80,43 | 1,71 | 75,81–84,67 | 80,13 – 80,73 |

| Üçgen kafes | p=0,05 | Bileşen | 1,00 | 0,00 | 1,00–1,00 | 1,00 – 1,00 |

| Üçgen kafes | p=0,05 | AP (sink dahil) | 0,00 | 0,00 | 0,00–0,00 | 0,00 – 0,00 |

| Üçgen kafes | p=0,10 | C_area (%) | 79,57 | 1,88 | 73,71–84,63 | 79,28 – 79,86 |

| Üçgen kafes | p=0,10 | R_sink (%) | 89,98 | 4,24 | 74,00–100,00 | 89,71 – 90,25 |

| Üçgen kafes | p=0,10 | R_alive (%) | 100,00 | 0,00 | 100,00–100,00 | 100,00 – 100,00 |

| Üçgen kafes | p=0,10 | C_eff (%) | 79,57 | 1,88 | 73,71–84,63 | 79,28 – 79,86 |

| Üçgen kafes | p=0,10 | Bileşen | 1,00 | 0,00 | 1,00–1,00 | 1,00 – 1,00 |

| Üçgen kafes | p=0,10 | AP (sink dahil) | 0,00 | 0,00 | 0,00–0,00 | 0,00 – 0,00 |

| Üçgen kafes | p=0,20 | C_area (%) | 77,43 | 2,42 | 67,57–83,96 | 77,15 – 77,71 |

| Üçgen kafes | p=0,20 | R_sink (%) | 79,78 | 5,59 | 60,00–96,00 | 79,47 – 80,09 |

| Üçgen kafes | p=0,20 | R_alive (%) | 100,00 | 0,00 | 100,00–100,00 | 100,00 – 100,00 |

| Üçgen kafes | p=0,20 | C_eff (%) | 77,43 | 2,42 | 67,57–83,96 | 77,15 – 77,71 |

| Üçgen kafes | p=0,20 | Bileşen | 1,00 | 0,00 | 1,00–1,00 | 1,00 – 1,00 |

| Üçgen kafes | p=0,20 | AP (sink dahil) | 0,00 | 0,05 | 0,00–1,00 | 0,00 – 0,01 |

| Vogel | p=0,05 | C_area (%) | 88,46 | 1,34 | 82,90–91,12 | 88,27 – 88,64 |

| Vogel | p=0,05 | R_sink (%) | 94,86 | 2,98 | 84,00–100,00 | 94,68 – 95,03 |

| Vogel | p=0,05 | R_alive (%) | 100,00 | 0,00 | 100,00–100,00 | 100,00 – 100,00 |

| Vogel | p=0,05 | C_eff (%) | 88,46 | 1,34 | 82,90–91,12 | 88,27 – 88,64 |

| Vogel | p=0,05 | Bileşen | 1,00 | 0,00 | 1,00–1,00 | 1,00 – 1,00 |

| Vogel | p=0,05 | AP (sink dahil) | 0,00 | 0,00 | 0,00–0,00 | 0,00 – 0,00 |

| Vogel | p=0,10 | C_area (%) | 87,40 | 1,72 | 79,03–91,09 | 87,22 – 87,58 |

| Vogel | p=0,10 | R_sink (%) | 89,94 | 4,13 | 74,00–100,00 | 89,69 – 90,19 |

| Vogel | p=0,10 | R_alive (%) | 100,00 | 0,00 | 100,00–100,00 | 100,00 – 100,00 |

| Vogel | p=0,10 | C_eff (%) | 87,40 | 1,72 | 79,03–91,09 | 87,22 – 87,58 |

| Vogel | p=0,10 | Bileşen | 1,00 | 0,00 | 1,00–1,00 | 1,00 – 1,00 |

| Vogel | p=0,10 | AP (sink dahil) | 0,00 | 0,00 | 0,00–0,00 | 0,00 – 0,00 |

| Vogel | p=0,20 | C_area (%) | 84,53 | 2,59 | 70,24–90,13 | 84,34 – 84,72 |

| Vogel | p=0,20 | R_sink (%) | 79,74 | 5,58 | 52,00–94,00 | 79,41 – 80,07 |

| Vogel | p=0,20 | R_alive (%) | 100,00 | 0,00 | 100,00–100,00 | 100,00 – 100,00 |

| Vogel | p=0,20 | C_eff (%) | 84,53 | 2,59 | 70,24–90,13 | 84,34 – 84,72 |

| Vogel | p=0,20 | Bileşen | 1,00 | 0,00 | 1,00–1,00 | 1,00 – 1,00 |

| Vogel | p=0,20 | AP (sink dahil) | 0,00 | 0,04 | 0,00–1,00 | 0,00 – 0,01 |

| Rastgele | Rf=15 | C_area (%) | 82,44 | 4,28 | 60,97–92,95 | 81,69 – 83,18 |

| Rastgele | Rf=15 | R_sink (%) | 92,04 | 4,97 | 54,00–100,00 | 91,49 – 92,48 |

| Rastgele | Rf=15 | R_alive (%) | 99,10 | 3,42 | 61,36–100,00 | 98,56 – 99,51 |

| Rastgele | Rf=15 | C_eff (%) | 81,67 | 5,70 | 44,12–92,95 | 80,73 – 82,58 |

| Rastgele | Rf=15 | Bileşen | 1,14 | 0,37 | 1,00–3,00 | 1,09 – 1,20 |

| Rastgele | Rf=15 | AP (sink dahil) | 0,67 | 0,91 | 0,00–6,00 | 0,55 – 0,80 |

| Rastgele | Rf=25 | C_area (%) | 72,78 | 4,39 | 54,77–84,27 | 72,11 – 73,43 |

| Rastgele | Rf=25 | R_sink (%) | 77,01 | 9,88 | 0,00–100,00 | 76,22 – 77,75 |

| Rastgele | Rf=25 | R_alive (%) | 95,82 | 9,85 | 0,00–100,00 | 94,92 – 96,62 |

| Rastgele | Rf=25 | C_eff (%) | 69,54 | 9,17 | 0,00–84,27 | 68,49 – 70,56 |

| Rastgele | Rf=25 | Bileşen | 1,46 | 0,62 | 1,00–4,00 | 1,39 – 1,53 |

| Rastgele | Rf=25 | AP (sink dahil) | 1,27 | 1,30 | 0,00–8,00 | 1,16 – 1,40 |

| Yaklaşık kare | Rf=15 | C_area (%) | 85,71 | 2,38 | 77,75–93,33 | 85,32 – 86,11 |

| Yaklaşık kare | Rf=15 | R_sink (%) | 91,21 | 1,28 | 86,00–94,00 | 91,14 – 91,28 |

| Yaklaşık kare | Rf=15 | R_alive (%) | 100,00 | 0,00 | 100,00–100,00 | 100,00 – 100,00 |

| Yaklaşık kare | Rf=15 | C_eff (%) | 85,71 | 2,38 | 77,75–93,33 | 85,32 – 86,11 |

| Yaklaşık kare | Rf=15 | Bileşen | 1,00 | 0,00 | 1,00–1,00 | 1,00 – 1,00 |

| Yaklaşık kare | Rf=15 | AP (sink dahil) | 0,00 | 0,03 | 0,00–1,00 | 0,00 – 0,00 |

| Yaklaşık kare | Rf=25 | C_area (%) | 75,21 | 2,95 | 66,27–85,94 | 74,84 – 75,61 |

| Yaklaşık kare | Rf=25 | R_sink (%) | 75,62 | 3,86 | 0,00–86,00 | 75,46 – 75,76 |

| Yaklaşık kare | Rf=25 | R_alive (%) | 99,63 | 3,54 | 0,00–100,00 | 99,48 – 99,75 |

| Yaklaşık kare | Rf=25 | C_eff (%) | 74,84 | 4,17 | 0,00–85,94 | 74,45 – 75,25 |

| Yaklaşık kare | Rf=25 | Bileşen | 1,09 | 0,29 | 1,00–2,00 | 1,09 – 1,10 |

| Yaklaşık kare | Rf=25 | AP (sink dahil) | 0,02 | 0,16 | 0,00–2,00 | 0,01 – 0,03 |

| Üçgen kafes | Rf=15 | C_area (%) | 78,28 | 2,11 | 70,47–83,61 | 78,00 – 78,57 |

| Üçgen kafes | Rf=15 | R_sink (%) | 90,06 | 1,98 | 86,00–96,00 | 89,98 – 90,14 |

| Üçgen kafes | Rf=15 | R_alive (%) | 100,00 | 0,00 | 100,00–100,00 | 100,00 – 100,00 |

| Üçgen kafes | Rf=15 | C_eff (%) | 78,28 | 2,11 | 70,47–83,61 | 78,00 – 78,57 |

| Üçgen kafes | Rf=15 | Bileşen | 1,00 | 0,00 | 1,00–1,00 | 1,00 – 1,00 |

| Üçgen kafes | Rf=15 | AP (sink dahil) | 0,01 | 0,09 | 0,00–1,00 | 0,01 – 0,01 |

| Üçgen kafes | Rf=25 | C_area (%) | 68,55 | 2,67 | 59,79–75,93 | 68,29 – 68,82 |

| Üçgen kafes | Rf=25 | R_sink (%) | 74,25 | 4,29 | 66,00–88,00 | 74,16 – 74,33 |

| Üçgen kafes | Rf=25 | R_alive (%) | 99,84 | 0,66 | 97,06–100,00 | 99,82 – 99,85 |

| Üçgen kafes | Rf=25 | C_eff (%) | 68,38 | 2,88 | 57,76–75,93 | 68,13 – 68,64 |

| Üçgen kafes | Rf=25 | Bileşen | 1,06 | 0,24 | 1,00–2,00 | 1,05 – 1,07 |

| Üçgen kafes | Rf=25 | AP (sink dahil) | 0,14 | 0,39 | 0,00–2,00 | 0,13 – 0,16 |

| Vogel | Rf=15 | C_area (%) | 86,59 | 1,63 | 78,69–90,19 | 86,41 – 86,77 |

| Vogel | Rf=15 | R_sink (%) | 90,98 | 1,52 | 86,00–94,00 | 90,91 – 91,04 |

| Vogel | Rf=15 | R_alive (%) | 100,00 | 0,00 | 100,00–100,00 | 100,00 – 100,00 |

| Vogel | Rf=15 | C_eff (%) | 86,59 | 1,63 | 78,69–90,19 | 86,41 – 86,77 |

| Vogel | Rf=15 | Bileşen | 1,00 | 0,00 | 1,00–1,00 | 1,00 – 1,00 |

| Vogel | Rf=15 | AP (sink dahil) | 0,00 | 0,00 | 0,00–0,00 | 0,00 – 0,00 |

| Vogel | Rf=25 | C_area (%) | 76,27 | 2,64 | 67,44–82,50 | 76,07 – 76,47 |

| Vogel | Rf=25 | R_sink (%) | 76,17 | 2,61 | 70,00–86,00 | 76,08 – 76,25 |

| Vogel | Rf=25 | R_alive (%) | 100,00 | 0,00 | 100,00–100,00 | 100,00 – 100,00 |

| Vogel | Rf=25 | C_eff (%) | 76,27 | 2,64 | 67,44–82,50 | 76,07 – 76,47 |

| Vogel | Rf=25 | Bileşen | 1,00 | 0,00 | 1,00–1,00 | 1,00 – 1,00 |

| Vogel | Rf=25 | AP (sink dahil) | 0,07 | 0,26 | 0,00–1,00 | 0,06 – 0,08 |


---


# Ek B. Çalıştırma ve kaynaklar

Mevcut referansı koruyarak yeni hesapları üretmek için proje klasöründe:
python kod/ariza_uret.py
python kod/ariza_gorseller.py
python -m unittest discover -s kod -v
python kod/ariza_rapor.py
python kod/simulasyon_paketle.py
python kod/teslim_paketle.py

Referans yerleşim üreticisi kod/deney.py bu yeni aşamanın ön koşulu olarak tekrar çalıştırılmaz. Hazır veriyle rapor ve simülasyon üretilebilir. Yeni yapı ayarlar/ariza_v3.json, kod/ariza/, veri/ariza_v3/, gorseller/ariza_v3/ ve rapor/ariza_v3_raporu.pdf olarak ayrılmıştır.

[K1] SciPy, ttest_rel: iki ilişkili örneklemin beklenen değerlerinin farkı için test.
<link href="https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.ttest_rel.html" color="#176b60">SciPy / ttest_rel</link>

[K2] Statsmodels, multipletests: Holm step-down Bonferroni düzeltmesi.
<link href="https://www.statsmodels.org/stable/generated/statsmodels.stats.multitest.multipletests.html" color="#176b60">Statsmodels / multipletests</link>

[K3] SciPy, bootstrap: eşlenmiş örneklerde ortak indekslerle yeniden örnekleme ve güven aralıkları.
<link href="https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.bootstrap.html" color="#176b60">SciPy / bootstrap</link>

[K4] Simple Approaches for Dealing With Correlated Data. American Journal of Epidemiology 192(4), 507. Küme birimlerini birlikte yeniden örnekleme ilkesi.
<link href="https://academic.oup.com/aje/article/192/4/507/6973188" color="#176b60">American Journal of Epidemiology / clustered bootstrap</link>

Kaynaklar yöntem açıklaması içindir. Projeye ait bütün sayısal bulgular teslim edilen veri ve Python kodlarından üretilmiştir. Önceki Huang/Caldin literatür incelemesi arşivde korunur; burada yeni bir literatür üstünlüğü iddiası kurulmaz.

Yeni protokol SHA-256:
eaf463e06db4bdf4a19015eee23dcbf5
5dbe6a385a18c27b6ea4d68ab20b06b2