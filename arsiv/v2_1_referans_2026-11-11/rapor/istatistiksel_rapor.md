Kablosuz Sensör Ağlarında
Yerleşim Stratejilerinin
İstatistiksel Karşılaştırması

100 seed, faz/yönelim duyarlılığı ve iletişim menzili deneyleri

Fatih Emre Yüce • 10 Kasım 2026 • Danışman geri bildirimi sonrası sürüm v2.1

Bu çalışma önceki dört yerleşim analizini çoklu deney koşullarıyla genişletir. Her yöntemde 50 sensör, aynı 100 × 100 m kare, 12 m algılama yarıçapı ve (50,50) sink korunmuştur. Birincil karşılaştırmada her yöntem için seed 0–99 olmak üzere 100 yeniden üretilebilir örnek kullanılmıştır.

**Seed’in anlamı:** Rastgele yöntemde sensör koordinatlarını üretir. Yaklaşık kare, üçgen kafes ve Vogel’de temel geometrinin yönelimini ve alan içindeki öteleme fazını seçer. Düzenli yerleşimlere bağımsız konum gürültüsü eklenmez; aynı seed numarası dört yöntemde aynı koordinatlar anlamına gelmez.

| Yöntem / n=100 | Geometrik ort. ± SS | Etkin ort. ± SS | 50/50 erişim |

| --- | --- | --- | --- |

| Rastgele | %86,18 ± 3,92 | %85,86 ± 4,57 | 93/100 |

| Yaklaşık kare | %88,52 ± 2,07 | %88,52 ± 2,07 | 100/100 |

| Üçgen kafes | %81,09 ± 1,59 | %81,09 ± 1,59 | 100/100 |

| Vogel | %89,36 ± 0,91 | %89,36 ± 0,91 | 100/100 |

Tablo 1. rc=28 m; ortak 0,5 m hücre merkezi ızgarası. SS’nin birimi yüzde puandır. Sonuçlar tanımlanan örnekleme modellerine aittir; küresel optimumluk veya bütün koşullarda geçerli yöntem sıralaması çıkarılmaz.

![kapsama_dagilimlari.png](../gorseller/kapsama_dagilimlari.png)

Şekil 1. Her kutu 100 seed’den oluşur. Ortadaki çizgi medyan, kutu Q1–Q3, elmas ortalamadır; bıyıklar 1,5 IQR kuralını kullanır. Tekil v1 değerleri bu dağılımların yerine geçmez.


---


# 1. Geri bildirimin deney planına dönüşümü

| Danışman talebi | Bu sürümde yapılan |

| --- | --- |

| BFS’nin anlamını açıklaştırma | Vurgulanan yol en az atlamalı yollardan biridir. Bütün en kısa yollar veya bütün olası yollar listelenmez. |

| En az 30 rastgele seed | 0–99 arasındaki 100 seed; ortalama, SS, min–maks., medyan ve %5/%95 yüzdelikleri. |

| Faz / yönelim duyarlılığı | Düzenli yöntemlerde 100 seed ile faz/yönelim; ayrıca 18 açılı sabit tarama ve 5×5 öteleme fazı. |

| İletişim yarıçapı karşılaştırması | rc={8,12,16,20,24,28,32,35,40} m. Aynı koordinatlar her menzilde tekrar analiz edildi. |

| Kablosuz fizik modelini hemen büyütmeme | Birim disk modeli korundu. Paket kaybı, zayıflama, enerji ve gerçek gecikme eklenmedi. |

| Kullanıcı isteği: her yöntemde seed örneği | Dört yöntem için seed 0,14,42,99 örnek tabloları ve ayrı koordinat CSV’leri; arayüzde 0–99 seed seçimi. |

## Sabit fiziksel ve sayısal koşullar

Alan [0,100] × [0,100] m; 50 sensör (kimlik 1–50); sink (50,50), kimlik 51. Sink iletişim düğümüdür, algılama yapmaz. Engelsiz, simetrik ve hatasız birim disk grafında kenar koşulu (xᵢ−xⱼ)²+(yᵢ−yⱼ)² ≤ rc²’dir; öz kenar yoktur. Sensör sayısı ve algılama yarıçapı her deneyde aynıdır.

Ana istatistikler 0,5 m hücre merkezleriyle, 40.000 nokta üzerinden hesaplandı. Önceki teslimin 1 m sonuçları geriye dönük olarak değiştirilmedi. Harita okunaklılık için 1 m hücreler kullanır; üstündeki ölçütler 0,5 m hesabına aittir.

## Planın sürümlenmesi

İlk sabit tarama protokolü çalıştırmadan önce kaydedildi. Kullanıcının bütün yöntemlerde seed talebi üzerine v2.1 eki, ilave seedli deneyler hesaplanmadan önce sabitlendi. İlk protokol protokol_v2_ilk.json, yürürlükteki plan protokol.json dosyasındadır. Bu yerel plan kaydıdır; dış bir platformda bilimsel ön kayıt yapıldığı iddia edilmez.


---


# 2. Seed her yöntemde neyi belirliyor?

## Rastgele: 100 bağımsız yerleşim örneği

Her seed için NumPy default_rng(seed)/PCG64 ile tek uniform((0,0),(100,100),(50,2)) çağrısı yapılır. x,y koordinatları karede bağımsız düzgün dağılımlıdır. Önceden sabitlenen seed 0–99 dizisinin tamamı kullanılır; başarısız veya düşük kapsamalı koşular elenmez. Seed 42 yalnız eski sonuçla bağlantıyı gösteren örnektir.

## Yaklaşık kare, üçgen ve Vogel: seedli rijit dönüşüm

Önceki v1 temel koordinatları korunur: karede 7-7-7-8-7-7-7 satır ve d=12,5 m; üçgende aynı satır sayıları, d/2 şaşırtma ve √3·d/2 düşey aralık; Vogel’de rᵢ=50√((i+0,5)/50), θᵢ=iπ(3−√5). Seed bu şekilleri başka bir noktalar bulutuna dönüştürmez.

Dönüşüm merkezi sabit sink=(50,50)’dir. Yönelim RNG’si SeedSequence([seed,1001]), faz RNG’si SeedSequence([seed,1002]) ile ayrılır. Yönelim için U(0°,90°) adayları üretilir; dönen sınırlayıcı kutu kareye sığana kadar aday reddedilir. Bütün aday açılar kayıtlıdır. Alan dışına taşanı ölçeklemek, kesmek, sarmak veya sensör silmek yoktur.

Faz RNG’si bağımsız uₓ,uᵧ ∼ U(0,1) üretir. Dönen noktalar q için Lₓ=max(qₓ)−min(qₓ) olmak üzere öteleme aşağıdaki kuralı izler.

tₓ = −min(qₓ) + uₓ(100−Lₓ); tᵧ = −min(qᵧ) + uᵧ(100−Lᵧ).

Son noktalar q+t’dir. Sensörler arası uzaklıklar korunur; alan sınırlarına ve sabit sink’e uzaklıklar değişebilir. Aynı seed, düzenli yöntemlerde aynı faz kesirlerini ve aynı aday açı dizisini verir. Karede bir aday reddedilebilirken diğer yöntemde kabul edilebilir. Bu nedenle aynı seed, aynı açı veya aynı metre ötelemesini zorunlu kılmaz.

## Neden 0–90°?

Kare alan, merkez sink ve izotropik disk modeli için 90°’lik dönüşler skaler ölçütler bakımından eşdeğerdir. Yarı açık 0–90° yönelim aralığı bu çeyrek tur tekrarlarını önler. Bu sonuç fiziksel gölgelenme veya yönlü anten modeli için ileri sürülmez.

Düzenli yöntemlerin seedli sonuçları, uygun açıya koşullu yönelim ve izinli öteleme aralığında düzgün faz modeline aittir. Bütün olası düzenler veya farklı nokta aralıkları örneklenmemiştir.


---


# 3. Rastgele yerleşimin istatistikleri

| Ölçüt | Ortalama | SS (puan) | Min–maks. | Medyan |

| --- | --- | --- | --- | --- |

| Geometrik (%) | 86,18 | 3,92 | 73,05–93,79 | 86,11 |

| Etkin (%) | 85,86 | 4,57 | 68,55–93,79 | 86,09 |

| Sink erişimi (%) | 99,62 | 2,02 | 84,00–100,00 | 100,00 |

| Kapsama farkı (puan) | 0,32 | 1,55 | 0,00–12,83 | 0,00 |

![rastgele_dagilim.png](../gorseller/rastgele_dagilim.png)

Şekil 2. rc=28 m’de 93/100 yerleşimde bütün sensörler sink’e erişti. Ortalama erişim %99,62’dir; bu değer tam erişen yerleşimlerin yüzdesiyle aynı değildir.

## Özetlerin tanımı

Ortalama x̄=Σxᵢ/n; standart sapma s=√[Σ(xᵢ−x̄)²/(n−1)]. Min–maks. gözlenen en küçük ve en büyük değerdir; nüfus sınırı veya güven aralığı değildir. Yüzdelikler sıralı gözlemler arasında doğrusal enterpolasyonla hesaplanır. Bütün ham tekrarlar CSV/JSON içinde saklanır.

Etkin kapsama ortalaması için yaklaşık %95 t aralığı %84,95–%86,76’dir. x̄ ± t(0,975;n−1)·s/√n formülü kullanılır [K1]. Bu, simülasyon örneklemesinin ortalama tahminine ilişkin bir aralıktır; tek bir yerleşimin başarısını, grid hatasını veya radyo modelinin gerçekçiliğini kapsamaz. Kapsama dağılımının normal olduğu kanıtlanmış değildir; n=100 için ortalama üzerinde yaklaşık kullanım söz konusudur.


---


# 4. Dört yöntemde 100 seed karşılaştırması

| Yöntem | Geo. ort. ± SS | Geo. min–maks. | Etkin ort. ± SS | Etkin min–maks. |

| --- | --- | --- | --- | --- |

| Rastgele | 86,18 ± 3,92 | 73,05–93,79 | 85,86 ± 4,57 | 68,55–93,79 |

| Yaklaşık kare | 88,52 ± 2,07 | 85,72–94,84 | 88,52 ± 2,07 | 85,72–94,84 |

| Üçgen kafes | 81,09 ± 1,59 | 77,23–84,67 | 81,09 ± 1,59 | 77,23–84,67 |

| Vogel | 89,36 ± 0,91 | 87,33–91,12 | 89,36 ± 0,91 | 87,33–91,12 |

Tablo 3. n=100/yöntem; yüzdelik alan ve yüzde puan SS. Üç düzenli yöntemin ana koşuldaki bütün seedlerinde sink erişimi tam olduğundan geometrik ve etkin kapsama eşittir. Rastgele yöntemde iki ölçüt farklılaşabilir. Başka menzillerde bu eşitlik yeniden denetlenir.

## Tekil referansın genelleştirilmemesi

Önceki 1 m griddeki %95,12 kare ve %82,56 üçgen değerleri tek bir sınır/faz/yönelim seçimine aitti. Bu sürümde aynı referansların 0,5 m değerleri sırasıyla %95,57 ve %82,865’tir. Bunun yanında seedli faz/yönelim örnekleri kendi dağılımlarını oluşturur. Referans nokta ile örneklem ortalaması farklı soruları yanıtlar.

Bu örnekleme modelinde rc=28 m için Vogel’in ortalama etkin kapsaması %89,36, karenin %88,52’dir. Bu gözlem Vogel’in her koşulda üstün olduğunu göstermez. Faz dağılımı, kafes aralığı, sınır payı, sonlu yama biçimi veya sink değişirse sıralama değişebilir. Bu çalışmada anlamlılık testi veya küresel optimumluk iddiası kurulmadı.

## Ortalama güven aralıkları: yalnız tanımlı seed örneklemi

| Yöntem | Geometrik ortalama %95 aralığı | Etkin ortalama %95 aralığı |

| --- | --- | --- |

| Rastgele | %85,40–%86,96 | %84,95–%86,76 |

| Yaklaşık kare | %88,11–%88,93 | %88,11–%88,93 |

| Üçgen kafes | %80,78–%81,41 | %80,78–%81,41 |

| Vogel | %89,18–%89,54 | %89,18–%89,54 |

Bu aralıklar seed ile üretilen örneklemlerin ortalamalarına aittir. Aynı seed’lerin kullanılması yöntem çıktılarının otomatik olarak bağımsız eşler olduğu anlamına gelmez. Karşılaştırmalı fark için eşlenmiş bir çıkarım yapılmadı. Ek deterministik taramanın ortalamasına bu güven aralıkları atanmaz.


---


# 5. Ek sabit faz / yönelim taraması

Seedli örneklemden ayrı olarak yönelim açıları 0°,5°,…,85° sabit 18 değerle tarandı. Yalnız dönüş ailesinde öteleme yapılmaz. Faz/yönelim ailesinde her uygun açıda uₓ,uᵧ={0;0,25;0,5;0,75;1} olmak üzere 25 konum denenir. Köşe ve kenar fazları dahil edilir. Bu ızgara sürekli parametre uzayının tamamı değildir.

| Yöntem | Yalnız dönüş: uygun açı / 18 | Öteleme ile uygun açı / 18 | Birleşik benzersiz durum |

| --- | --- | --- | --- |

| Yaklaşık kare | 11 | 11 | 275 |

| Üçgen kafes | 3 | 18 | 452 |

| Vogel | 18 | 18 | 468 |

Yalnız döndürmede uygun olmayan üçgen yamalar, sınır kutusu sığıyorsa öteleme ailesinde uygun hâle gelebilir; bu iki aile birbirine karıştırılmaz. Reddedilen durumlar sıfır kapsama diye ortalamaya eklenmez. Kabul/ret kayıtları ve gerekçeleri veri/gecerlilik.csv dosyasındadır.

![yonelim_faz.png](../gorseller/yonelim_faz.png)

Şekil 3. Koyu kesikli çizgi yalnız yönelim; renkli bant her açının 25 fazındaki min–maks.; renkli çizgi medyandır. Çizgi boşlukları geçersiz yönelimleri belirtir. Bant güven aralığı değildir.

| Yöntem | Yalnız dönüş min–maks. (%) | Birleşik sabit tarama min–maks. (%) |

| --- | --- | --- |

| Yaklaşık kare | 85,83–95,57 | 80,98–95,57 |

| Üçgen kafes | 82,86–83,02 | 71,02–84,86 |

| Vogel | 88,96–91,06 | 86,02–91,13 |

Aynı nokta kümesi farklı parametrelerle tekrar oluşursa, sensör koordinatları sıralanıp 9 ondalık basamakta eşleştirilir. Birleşik deterministik özette ilk temsilci bir kez sayılır; ham kayıtlar silinmez. Her kabul edilen kaydın grafı kendi tam hassasiyetli koordinatlarından hesaplanır.


---


# 6. Alan sınırının etkisini görmek

![faz_haritasi.png](../gorseller/faz_haritasi.png)

Şekil 4. θ=0° iken fazın kapsama etkisi. Her hücre tam 50 sensör içerir. uₓ/uᵧ, farklı yöntemlerde aynı fiziksel metre ötelemesini ifade etmez; her yamanın izinli öteleme aralığına göre tanımlıdır.

## Geometrik yorum

Yaklaşık kare yerleşimin yüksek referans kapsaması, sonlu kare sınırlarıyla seçilen hizalanmaya bağlıdır. Döndürme ve öteleme, disk birleşiminin kare içinde kalan bölümünü değiştirebilir. Üçgen yamanın v1 biçimi yaklaşık 93,75 m yatay ve 64,95 m düşey açıklıktadır; bu yama bütün olası üçgen yerleşimleri temsil etmez.

Vogel’in merkezleri doğal bir diskte bulunur. Dönüş ve öteleme, kare köşeleriyle ilişkisini değiştirir; fakat disk temel geometrisi korunur. Bir yöntemin geometrisini alanı daha iyi doldursun diye x ve y yönlerinde ayrı germek farklı bir algoritma oluşturacağından uygulanmadı.

## Sabit tarama ile seedli örneklem farklıdır

Sabit faz taraması kenarlara tam yaslanan u=0 ve u=1 durumlarını içerir. Sürekli U(0,1) ile seçilen 100 seedde bu uç noktalar hemen hemen kesin olarak oluşmaz. Açılar da sabit grid ile sürekli örneklemede farklı ağırlıklandırılır. Bu nedenle iki deney ailesinin ortalamasının farklı olması beklenebilir; sonuçlar tek tabloda karıştırılıp tekrar sayısı şişirilmez.

Birincil tablo her yöntem için 100 seed kullanır. Ek sabit tarama, parametrelerin nasıl etkili olduğunu görmeye yarar; rastgele bağımsız 275, 452 veya 468 gözlem varmış gibi güven aralığı üretilmez.


---


# 7. İletişim menziline göre sink erişimi

![menzil_karsilastirma.png](../gorseller/menzil_karsilastirma.png)

Şekil 5. Her yöntemde aynı 100 seedin koordinatları, dokuz rc değerinde tekrar analiz edildi. Sol: sensör erişim oranı ortalaması. Sağ: 50/50 erişen yerleşimlerin payı. Paket teslim olasılığı ölçülmedi.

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

Tablo 6. Her hücre üstte ortalama erişen sensör yüzdesini, altta tamamen erişen yerleşim sayısını verir. Aynı sensörler ve algılama diskleri korunur. rc arttığında grafın kenarları yalnız eklenebilir; erişim ve etkin kapsama azalmamalıdır. Bu özellik bütün kayıtlarda test edildi.

Taranan değerler arasında düzenli yerleşim örneklerinin tamamı rc=16 m ve üzerindeki değerlerde tam erişim gösterdi. Rastgele örneklerin tamamı rc=35 m’de erişti. Bu gözlemler evrensel eşik teoremi değildir; 12–16 m veya 32–35 m arasındaki kesin kritik menziller bu taramayla belirlenmez.


---


# 8. BFS: bir yol, bütün yollar değil

Sink’ten başlatılan BFS, ağırlıksız grafta minimum atlama sayılarını verir. Her düğüm için bir ebeveyn seçilir; komşular artan sensör kimliğiyle ziyaret edilir. Seçilen sensörden ebeveynler izlenerek sink’e giden tek bir minimum atlamalı yol vurgulanır. Graf yönsüz olduğundan sink’ten sensöre bulunan yol tersine çevrilebilir [K2].

**Üç ayrı kavram:** (1) BFS’nin seçtiği tek minimum atlamalı yol; (2) aynı minimum uzunluğa sahip bütün alternatifler; (3) daha uzun yolları da içeren bütün olası basit yollar. Mevcut arayüz yalnız (1)’i çizer. (2)’nin sayısını ayrıca hesaplar; yolların listesini oluşturmaz. (3) hesaplanmaz.

## Minimum atlamalı alternatifleri sayma

Sink için w(s)=1; erişilemeyen düğüm için w(v)=0. Erişilebilir v için, BFS mesafesi bir az olan komşuların sayıları toplanır:

w(v) = Σ w(u), toplam koşulu: (u,v) kenarı var ve h(u)=h(v)−1.

Bu dinamik sayım, tüm yolları tek tek üretmeden yalnız minimum atlamalı alternatif sayısını verir. Ebeveyn tek kaldığından vurgulanan yol yine tektir. Hop sayısı gerçek gecikme veya en düşük enerji yolunun ölçüsü değildir.

## Gerçek örnek: seed 42, rastgele, rc=28 m

| Sensör | Minimum hop | En kısa yol sayısı | BFS’nin seçtiği yol |

| --- | --- | --- | --- |

| 1 | 2 | 6 | 1 → 22 → Sink |

| 2 | 2 | 2 | 2 → 33 → Sink |

| 3 | 4 | 4 | 3 → 50 → 6 → 32 → Sink |

| 4 | 2 | 2 | 4 → 32 → Sink |

| 5 | 2 | 3 | 5 → 17 → Sink |

Doğrulama için ayrıca iki farklı 2-atlamalı yol ve bir 3-atlamalı yol içeren küçük bir öğretici graf kullanıldı. BFS tek bir 2-atlamalı yolu seçti; alternatif minimum yol sayısı 2, bütün basit yol sayısı 3 çıktı. Bu küçük graf ana istatistiklere dahil edilmedi.


---


# 9. Dört yöntemde seed örnekleri

![seed_42_yerlesimleri.png](../gorseller/seed_42_yerlesimleri.png)

Şekil 6. Her panelde seed 42, 50 sensör ve sabit sink. Rastgelede seed koordinatları, diğerlerinde açı ve fazı belirler. Bu nedenle kare, üçgen ve Vogel’deki seed 42, eski sıfır dönüşlü v1 referans koordinatlarıyla aynı değildir. Arayüzde v1 referansları ayrı seçenek olarak korunmuştur.


---


# 9.1 Seed örneklerinin sayısal karşılığı

| Seed | Yöntem | Açı (°) | Δx / Δy (m) | Geo. / etkin (%) | Erişim |

| --- | --- | --- | --- | --- | --- |

| 0 | Rastgele | 0,000 | 0,000 / 0,000 | 84,65 / 84,65 | 50/50 |

| 0 | Yaklaşık kare | 8,405 | -1,470 / -5,765 | 89,57 / 89,57 | 50/50 |

| 0 | Üçgen kafes | 37,282 | 7,352 / 4,556 | 79,61 / 79,61 | 50/50 |

| 0 | Vogel | 37,282 | -0,832 / -3,670 | 88,15 / 88,15 | 50/50 |

| 14 | Rastgele | 0,000 | 0,000 / 0,000 | 81,38 / 68,55 | 42/50 |

| 14 | Yaklaşık kare | 67,217 | -0,724 / 0,427 | 86,33 / 86,33 | 50/50 |

| 14 | Üçgen kafes | 60,614 | 1,956 / 8,529 | 79,76 / 79,76 | 50/50 |

| 14 | Vogel | 60,614 | -0,347 / 3,387 | 90,44 / 90,44 | 50/50 |

| 42 | Rastgele | 0,000 | 0,000 / 0,000 | 87,50 / 87,50 | 50/50 |

| 42 | Yaklaşık kare | 12,156 | -4,857 / 0,304 | 89,20 / 89,20 | 50/50 |

| 42 | Üçgen kafes | 12,156 | 2,744 / 2,552 | 84,20 / 84,20 | 50/50 |

| 42 | Vogel | 12,156 | -4,609 / 1,480 | 88,86 / 88,86 | 50/50 |

| 99 | Rastgele | 0,000 | 0,000 / 0,000 | 82,34 / 82,34 | 50/50 |

| 99 | Yaklaşık kare | 23,186 | 0,587 / -0,014 | 86,20 / 86,20 | 50/50 |

| 99 | Üçgen kafes | 23,186 | 6,791 / 3,592 | 81,34 / 81,34 | 50/50 |

| 99 | Vogel | 23,186 | 0,955 / 0,535 | 90,19 / 90,19 | 50/50 |

Tablo 8. Bütün örnekler rc=28 m ve 0,5 m grid ile hesaplandı. Rastgele satırındaki açı/öteleme sıfırdır; bu yöntemde koordinatlar doğrudan üretilir. Sayısal açı ve öteleme parametreleri raporda yuvarlanır, tam değerler JSON’da bulunur.

Seed 0,14,42,99 için dört yöntemin ayrı 51 satırlık (50 sensör + sink) koordinat CSV’leri veri/seed_ornekleri/ klasöründedir. Tüm 100 seed ve sabit tarama koordinatları veri/tum_koordinatlar.csv dosyasındadır. Arayüzden seçili seedin CSV’si de indirilebilir.


---


# 10. Sayısal hassasiyet ve doğrulama

| Referans | 1 m (%) | 0,5 m (%) | 0,1 m (%) | İntegral (%) |

| --- | --- | --- | --- | --- |

| Rastgele 0 | 84,6500 | 84,6500 | 84,6521 | 84,6540 |

| Rastgele 14 | 81,3500 | 81,3850 | 81,4071 | 81,4058 |

| Rastgele 42 | 87,5500 | 87,5025 | 87,4957 | 87,4968 |

| Rastgele 99 | 82,3600 | 82,3450 | 82,3580 | 82,3578 |

| Yaklaşık kare v1 | 95,1200 | 95,5700 | 95,5628 | 95,5600 |

| Üçgen kafes v1 | 82,5600 | 82,8650 | 82,8420 | 82,8386 |

| Vogel v1 | 88,9800 | 88,9575 | 88,9521 | 88,9496 |

Tablo 9. Çalıştırma öncesi seçilen rastgele seedler 0,14,42,99 ve üç v1 referansı kontrol edildi. Bu yedi kontrol bütün 1.610 kaydın sürekli alanının kesin doğrulandığı anlamına gelmez. İntegral de sayısal yaklaşımdır; hata kestirimi formal üst sınır değildir.

Önceki kare %95,12 ve üçgen %82,56 değerleri 1 m gridde yeniden üretildi. 0,5 m sonuçlarındaki değişim aynı koordinatların daha ince örneklenmesinden gelir. Disklerin kare dışındaki bölümleri ve örtüşmeler iki kez sayılmaz. Etkin alan yalnız sink’e erişen sensörlerle hesaplanır.

## Otomatik kontroller

11 test grubu geçti. 1.610 kabul edilen koordinat kaydı × 9 menzil = 14.490 graf durumu. bağımsız NetworkX graf analiziyle karşılaştırıldı. Erişim. bileşenler. ebeveyn kenarları ve minimum yol sayıları denetlendi. Tekil örneklerin kapsaması önceki coverage_mask işleviyle ayrıca karşılaştırıldı. Python statistics.mean/stdev sonuçları özetlerle eşleşti.

Koordinat sayısı, alan içinde kalma, benzersizlik, rijit dönüşte sensörler arası uzaklıkların korunması, uygun olmayan açıların reddi, seed üretim kuralı ve aynı fazların yöntemler arasında yeniden üretimi test edildi. Önceki iki örneğin iletişim sonuçları korundu. Komşuluk, karekök yuvarlamasının eşikte farklılık üretmemesi için karesel uzaklık eşitsizliğiyle denetlenir; iletişim menzilini büyüten epsilon eklenmez.

Tarayıcı yalnız kaydedilmiş BFS/ölçüt verilerini okur. Harita kenarlarını aynı koordinatlardan çizer, 1 m görsel maskeyi oluşturur. Bu görsel katman, Python’daki 0,5 m ana hesabın yerine geçmez. Tarayıcıdaki 14.490 grafın kenar sayısı Python kayıtlarıyla eşleşti. Dört yöntemde seed 0,14,42,99 ve üç menzil için 48 görsel maske de Python’un 1 m referansıyla eşleşti; son kontrol kaydı dogrulama/ klasöründedir.


---


# 11. Sonuç, sınırlar ve yeniden üretim

Bu aşamada dört yerleşimin tekil sonuçlarından, tekrarlanabilir çoklu deneylere geçildi. Rastgelede 100 koordinat örneği, düzenli yöntemlerde 100 seedli faz/yönelim örneği üretildi. Ek sabit tarama, alan sınırı ve yönelimin etkisini ayrıca gösterdi. Aynı örnekler dokuz iletişim menzilinde karşılaştırıldı.

rc=28 m’de rastgele örneklerin 93/100’ü, düzenli yöntemlerin seedli örneklerinin 100/100’ü tam sink erişimi sağladı. Daha düşük menzillerde sonuçlar değişti. Bulguların kapsamı bu alan, sensör bütçesi, temel yerleşim geometrileri ve örnekleme kurallarıyla sınırlıdır. En iyi seed, en iyi açı veya en iyi faz seçilip genel yöntem sonucu gibi sunulmadı.

Paket kaybı, sinyal zayıflaması, enerji tüketimi ve gerçek uçtan uca gecikme bu sürüme eklenmedi. Grafik yol varlığı fiziksel veri teslim garantisi değildir. Bir sonraki aşama, danışmanla üretim/örnekleme sözleşmesini değerlendirmek ve gerekirse farklı kafes aralıklarını ayrı bir deney ailesi olarak planlamaktır.

## Yeniden çalıştırma: paket kökünde PowerShell

py -3.12 -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe kod\deney.py
.venv\Scripts\python.exe kod\gorseller.py
.venv\Scripts\python.exe -m unittest discover -s kod -v
.venv\Scripts\python.exe kod\rapor.py
.venv\Scripts\python.exe kod\simulasyon_paketle.py

Hazır simülasyon için simulasyon.html dosyasını açmak yeterlidir; kurulum ve internet gerekmez. Python verisi, görseller ve uygulama kodu HTML içine gömülüdür. PDF bağlantısı için klasör yapısı korunmalıdır. Bütün parametreler protokol.json, ham tekrarlar ve koordinatlar veri/ altında saklanır.

## Kaynaklar ve izlenebilirlik

[K1] NIST/SEMATECH e-Handbook, Confidence Limits for the Mean.
<link href="https://www.itl.nist.gov/div898/handbook/eda/section3/eda352.htm" color="#176b60">www.itl.nist.gov/div898/handbook/eda/section3/eda352.htm</link>

[K2] NetworkX, shortest_path ve all_shortest_paths dokümantasyonu. Birden çok en kısa yol olabileceği ve tek yol çıktısının sınırı.
<link href="https://networkx.org/documentation/stable/reference/algorithms/generated/networkx.algorithms.shortest_paths.generic.shortest_path.html" color="#176b60">networkx.org / shortest_path</link>

[K3] Önceki proje teslimi: dört v1 yerleşim formülü, Python graf/BFS/kapsama kodu ve 1 m sonuçları. Çekirdek kod bu pakette korunmuştur. Huang 2014 ve Caldin kaynağına ilişkin önceki literatür değerlendirmesi değiştirilmemiştir; bu istatistiksel ek yeni bir literatür üstünlüğü iddiası içermez.

Yürürlükteki protokol SHA-256:
188c64d9fa22001f68a178de615b5d1a
e46c8a96e1bfd3eb95dcbc31c7851517