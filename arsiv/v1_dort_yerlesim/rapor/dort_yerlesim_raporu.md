Kablosuz Sensör Ağlarında
Dört Yerleşim Stratejisinin
Karşılaştırmalı Analizi

Geometrik kapsama, sink erişilebilirliği ve etkin kapsama

Fatih Emre Yüce • 10 Kasım 2026 • Deney sözleşmesi v1

Danışman talebine göre 50 sensörün rastgele, yaklaşık kare ızgara, şaşırtmalı üçgen kafes ve Vogel ayçiçeği düzenlerinde yerleştirilmesi incelendi. Önceki doğrulanmış kapsama, iletişim grafı ve BFS işlevleri bu koordinatlara uygulandı.

**Temel sonuç:** Ana deneyde dört yerleşimin de bütün sensörleri sink’e erişti. Bu nedenle her birinde geometrik ve etkin kapsama eşit. Seçilen v1 koordinatları arasında en yüksek 1 m kapsama yaklaşık kare ızgarada elde edildi. Bu, tüm olası kare veya üçgen düzenler için bir optimumluk sonucu değildir.

| Yerleşim | Kenar | Erişim | Geometrik | Etkin |

| --- | --- | --- | --- | --- |

| Rastgele (42) | 250 | 50/50 | %87.55 | %87.55 |

| Yaklaşık kare ızgara | 352 | 50/50 | %95.12 | %95.12 |

| Üçgen kafes | 340 | 50/50 | %82.56 | %82.56 |

| Vogel ayçiçeği | 304 | 50/50 | %88.98 | %88.98 |

![karsilastirma.png](../gorseller/karsilastirma.png)

Tablo 1. Ana deney: 100 × 100 m kare, rs=12 m, rc=28 m, sink=(50,50). Rastgele satır tek seed 42 örneğidir; rastgele yöntemin ortalaması değildir.


---


# 1. Ortak koşullar ve koordinat kuralları

| Sabit | Tanım |

| --- | --- |

| Alan / sensör | [0,100] × [0,100] m; 50 sensör, kimlik 1–50 |

| Sink | (50,50) m; kimlik 51; iletişim yapar, algılama yapmaz |

| Algılama / iletişim | rs=12 m; rc=28 m; iki düğüm arası uzaklık ≤rc ise kenar |

| Sayısal kapsama | 1 m hücre merkezleri; 10.000 örnekleme noktası |

| Doğrulama | 0,1 m ızgara; kareye kırpılmış disk birleşiminin sayısal integrali |

Danışmanın sabitlediği koşullar korunmuştur. Satır aralığı, sınır payı, üçgen yamanın seçimi ve Vogel indekslemesi belirtilmediği için önceki mimari plandaki önerilen v1 tanımları kullanılmıştır. Bu tercihler sonuç görülmeden belirlenen sözleşmelerdir; danışman onayı alınmış ayrıntılar olarak sunulmaz.

## 1.1 Rastgele yerleşim

xᵢ,yᵢ bağımsız U(0,100); NumPy default_rng(42), PCG64; uniform((0,0),(100,100),(50,2)) tek çağrısı. Aynı seed farklı bir rastgele üreteçte aynı koordinatları garanti etmez. Kimlikler üretim sırasıdır. Seed 14 yalnız ek kopuk ağ gösterimidir.

## 1.2 Yaklaşık kare ızgara

n=(7,7,7,8,7,7,7), j=0…6, i=0…nⱼ−1, d=12,5 m.

yⱼ=12,5+j·d; xᵢⱼ=[100−(nⱼ−1)d]/2+i·d.

Yedi sensörlü satırlar x=12,5…87,5 m; sekiz sensörlü orta satır x=6,25…93,75 m. Kimlikler aşağıdan yukarı, satır içinde soldan sağa verilir. Orta satırın yarım adımlı farkı nedeniyle tüm noktalar tek kusursuz kare kafese ait değildir.

## 1.3 Şaşırtmalı satırlardan üçgen kafes

Aynı satır sayıları yalnız tam 50 noktayı belirlemek için seçildi. Ham xᵢⱼ=d[i+(j mod 2)/2], ham yᵢⱼ=j·√3·d/2. Kümenin sınırlayıcı kutusu tek bir öteleme ile (50,50)’ye merkezlenir. x ve y ayrı ölçeklenmez. Yatay aralık 12,5 m, düşey aralık yaklaşık 10,8253 m’dir. Sensörler bal peteği köşelerine yerleştirilmez.

## 1.4 Vogel ayçiçeği spirali

α=π(3−√5)≈137,507764°; i=0…49; rᵢ=50√[(i+0,5)/50]; θᵢ=iα.

xᵢ=50+rᵢcosθᵢ; yᵢ=50+rᵢsinθᵢ. Yarım indeksli doğal disk varyantıdır; klasik r=c√i ile aynı koordinatlar değildir. Faz sıfırdır. Kimlik i+1’dir. Kareye germe, köşelere ek sensör veya sonuçtan sonra faz optimizasyonu uygulanmamıştır.


---


# 2. Yerleşimleri birlikte okumak

![dort_yerlesim.png](../gorseller/dort_yerlesim.png)

Şekil 1. Aynı eksen ve ölçek. İnce çemberler 12 m algılama yarıçapını, yıldız sink’i gösterir. Kimlikler CSV dosyaları ve koordinat eki ile aynıdır. Çemberlerin kare dışındaki parçaları kapsama hesabına katılmaz.


---


# 2.1 İletişim ve etkin kapsama haritaları

![dort_etkin_kapsama.png](../gorseller/dort_etkin_kapsama.png)

Şekil 2. Yeşil alan sink’e erişen sensörlerle kapsanır; açık alan kapsama dışındadır. İnce gri çizgiler iletişim kenarlarıdır. Ana koşullarda bütün sensörler eriştiğinden geometrik ve etkin kapsama bölgeleri örtüşür. Her harita aynı 100 × 100 m kareyi ve aynı 1 m ızgarayı kullanır.


---


# 3. Graf, BFS ve kapsama hesabı

## İletişim ve sink erişimi

Sensörler ile sink toplam 51 düğümlü yönsüz grafı oluşturur. Farklı i,j için (xᵢ−xⱼ)²+(yᵢ−yⱼ)²≤28² koşulunda bir kenar eklenir. Öz kenar yoktur; her yönsüz kenar bir kez sayılır. BFS sink’ten başlar. Doğrudan sink komşuluğu gerekmez: çok atlamalı yol yeterlidir. Ulaşılamayan düğümün atlama değeri −1’dir.

## İki farklı alan ölçütü

C_geo = kare içindeki bütün algılama disklerinin birleşim alanı / 10.000.

C_eff = kare içindeki yalnız sink’e erişen sensör disklerinin birleşim alanı / 10.000.

Örtüşen bölgeler bir kez sayılır. Sink’in algılama diski yoktur. Her zaman C_eff≤C_geo. Fark yüzde puan olarak raporlanır. Ana grid noktaları (a+0,5,b+0,5), a,b=0…99’dur. 1 m sonuçları sürekli alan için yaklaşık değerlerdir.

| Yerleşim | Bileşen | Sink kenarı | Maks. hop | Ort. hop |

| --- | --- | --- | --- | --- |

| Rastgele · seed 42 | 1 | 14 | 4 | 1.92 |

| Yaklaşık kare ızgara | 1 | 20 | 2 | 1.60 |

| Üçgen kafes | 1 | 18 | 3 | 1.68 |

| Vogel ayçiçeği | 1 | 16 | 2 | 1.68 |

Hop ortalaması erişilebilir 50 sensör üzerinden alınır; sink paydaya dahil değildir. BFS en kısa atlama sayısını verir. Gerçek radyo gecikmesi, paket teslim oranı, enerji tüketimi ve parazit bu modelde hesaplanmaz.

## Ek örnek: kapsama neden tek başına yeterli değil?

Seed 14’te 234 kenar, 42 erişen sensör ve 43/8 düğümlü iki bileşen vardır. Geometrik kapsama %81,35, etkin kapsama %68,54; fark 12,81 yüzde puandır. Erişilemeyenler 15,21,27,37,41,46,48,50 kimlikli sensörlerdir. Bu örnek ana rastgele satırın yerine geçirilmemiştir.


---


# 4. Sonuçların yorumu ve sayısal hassasiyet

| Yerleşim | 1 m (%) | 0,1 m (%) | İntegral (%) |

| --- | --- | --- | --- |

| Rastgele · seed 42 | 87.5500 | 87.4957 | 87.496829 |

| Yaklaşık kare ızgara | 95.1200 | 95.5628 | 95.560016 |

| Üçgen kafes | 82.5600 | 82.8420 | 82.838581 |

| Vogel ayçiçeği | 88.9800 | 88.9521 | 88.949638 |

Tablo 3. Ana koşullarda tüm sensörler eriştiği için bu değerler hem geometrik hem etkin kapsama için geçerlidir. İntegral, düşey kesitlerdeki disk aralıklarını birleştirip x boyunca sayısal integrasyon yapar; analitik kesin alan değildir. Hata kestirimleri sonuç JSON’unda saklanır; formal üst sınır sayılmaz.

Özellikle düzenli yerleşimlerde 1 m ızgaranın konumu disk sınırlarıyla sistematik biçimde çakışabilir. Yaklaşık kare düzende 1 m sonuç %95,12, integral sonucu yaklaşık %95,56’dır; fark yaklaşık 0,44 yüzde puandır. Bu nedenle yüzde değerleri kesin alanlar olarak yorumlanmamalıdır. Bu dört örnekte integral kontrolü ana sıralamayı değiştirmemektedir.

## Yaklaşık kare neden önde?

Bu koordinatlar kare alanı üst ve alt sınırlara kadar daha dengeli kullanıyor. Üçgen kafesin yatay açıklığı 93,75 m, düşey açıklığı yaklaşık 64,952 m’dir; merkezlenince üst ve altta yaklaşık 17,524 m merkez boşluğu oluşur. Bu, tüm üçgen kafeslerin zayıf olduğu anlamına gelmez: seçilen sonlu yamanın sınır etkisidir.

Vogel noktaları 50 m yarıçaplı doğal diskte bulunduğu için kare köşelerinin algılanması sınırlanabilir. Aynı kare içinde kalmak ile merkezlerin kareyi aynı şekilde kullanması farklı koşullardır. Sonuçların geometrik nedeni raporlanmalı; daha iyi sonuç için yöntem sessizce değiştirilmemelidir.

| Yerleşim | En yakın komşu min. | Ortalama | Maks. |

| --- | --- | --- | --- |

| Rastgele · seed 42 | 1.3418 m | 7.5958 m | 17.6443 m |

| Yaklaşık kare ızgara | 12.5000 m | 12.5000 m | 12.5000 m |

| Üçgen kafes | 12.5000 m | 12.5000 m | 12.5000 m |

| Vogel ayçiçeği | 10.9321 m | 11.8248 m | 12.1883 m |

## İletişim menzili duyarlılığı: ayrı deney

| rc (m) | Rastgele 42 | Yaklaşık kare | Üçgen | Vogel |

| --- | --- | --- | --- | --- |

| 16 | 27/50 | 50/50 | 50/50 | 50/50 |

| 20 | 48/50 | 50/50 | 50/50 | 50/50 |

| 24 | 48/50 | 50/50 | 50/50 | 50/50 |

| 28 | 50/50 | 50/50 | 50/50 | 50/50 |

| 35 | 50/50 | 50/50 | 50/50 | 50/50 |

Tablo 5. Yalnız iletişim menzili değişir; koordinatlar, algılama yarıçapı ve sink sabittir. Ana karşılaştırma rc=28 m’dir. Simülasyondaki 0–50 m taraması öğretici ek deneydir; ana deneyin yerine geçmez. Rastgele stratejinin genel başarısı için önceden belirlenmiş çoklu seed karşılaştırması sonraki çalışmadır.


---


# 5. Gönderilen makalenin değerlendirmesi

## Huang ve diğerleri, 2014

Optimization of overlap uniformness for ptychography. Xiaojing Huang, Hanfei Yan, Ross Harder, Yeukuang Hwu, Ian K. Robinson, Yong S. Chu. Optics Express 22(10), 12634–12644. DOI: 10.1364/OE.22.012634. Kullanıcının F: sürücüsündeki 11 sayfalık PDF’nin tamamı incelendi.

**Araştırma sorusu:** Optik ptychography ölçümlerinde tarama noktalarının örtüşme düzeni, yeniden oluşturulan görüntünün kalitesini nasıl etkiler? Bu problem kablosuz sensörlerin haberleşmesi değildir. Ölçülen başlıca çıktılar görüntü hatası R ve yeniden oluşturma SNR değerleridir.

**Geometri (PDF s.3–4):** Vogel’in r=c√n, θ=nα formu ve yaklaşık 137,508° altın açısı açıklanır. Karekök ölçekleme, disk alanının nokta sayısıyla orantılı büyümesini sağlar. Makaledeki klasik formdan burada kullanılan yarım indeksli varyanta geçiş bu projenin açık deney tercihidir.

**Sayısal deneyler (s.4–8):** Mesh, eşmerkezli ve Fermat taramaları değerlendirilir. İdeal veri koşulunda mesh kaynaklı periyodik görüntü kusurları görülür; eşmerkezli ile Fermat arasında genlik görüntüsü kalitesi benzerdir. Gürültü, konum hatası ve veri kırpma içeren deneyde Fermat lehine daha belirgin farklar raporlanır. Aynı tekrarlar bizim sensör ağı deneyimizde yeniden üretilmedi.

**Gerçek ölçümler (s.8–9):** İki tarama ailesi, yüksek ve düşük örtüşmede, her biri 323 konumla sınanır. Yüksek örtüşmede fark daha küçük; düşük örtüşmede Fermat yeniden oluşturması daha güçlüdür. Görüntü SNR’sindeki bu iyileşme kablosuz ağ paket teslimi veya etkin kapsama iyileşmesi olarak okunamaz.

**Tartışma (s.9–11):** Üçgen/altıgen kafes ve gürültü eklenmiş ızgara da tartışılır. Hareket mesafesini azaltan ziyaret sırası ayrı optimizasyon problemidir. Bir nokta dizisinin spiral üretim sırası, bizim iletişim grafımızın kenarlarını tanımlamaz; kenarlar yalnız uzaklık kuralıyla kurulur.

## Bu projeye aktarılabilecekler

Altın açılı koordinat üretimi için kaynak; periyodik düzen ile düşük simetrili düzeni karşılaştırma motivasyonu; örtüşmenin dağılımını ileride ayrıca ölçme fikri. Üstünlük, kendi kare alanımız ve kendi ağ ölçütlerimizle sınanmalıdır. Makale, 50 düğümlü bu WSN için en iyi yerleşimi veya sink bağlılığını kanıtlamaz.

Kaynak: <link href="https://doi.org/10.1364/OE.22.012634" color="#176b60">doi.org/10.1364/OE.22.012634</link>; kurumsal kayıt: <link href="https://discovery.ucl.ac.uk/id/eprint/1433922/" color="#176b60">UCL Discovery</link>.


---


# 6. Caldin 2026: kaynak durumu ve sınırları

Danışmanın belirttiği “Golden Angle and Fibonacci Spirals Link Sunflower Packing to Hexagonal Order” başlığının birebir tam metni bu çalışmada doğrulanamadı. Bunun yerine aynı yazarın 2026 tarihli, yakın konulu bir birincil kaydına ulaşıldı. İki eser aynı kabul edilmedi.

**İncelenen yakın kayıt:** Andrew Stewart Caldin, Golden Angle and Fibonacci Spirals Optimize Sunflower Seed Packing Density — E8 Intelligence Research. Zenodo DOI: 10.5281/zenodo.21617533. Zenodo API’sindeki kayıt tarihi 27 Temmuz 2026; eklenen metnin üst bilgisi 22 Temmuz 2026. Kayıt türü preprint. Ek, 3904 baytlık kısa bir TXT dosyasıdır; bir dergi makalesi PDF’si değildir.

Metadata ve ek metin doğrudan Zenodo API üzerinden alındı ve kaynaklar klasöründe saklandı. Metin altın oran, altın açı, Fibonacci sayıları ve genel paketleme iddiaları içeriyor; ardından E8 platformunun dört aşamalı işlem hattını tarif ediyor.

## Neyi doğruluyor, neyi doğrulamıyor?

Altın açı formülü standart Vogel geometrisiyle uyumludur. Ancak ekte sonlu kare alanda 50 nokta için optimize edilmiş koordinat seti, WSN iletişim modeli, BFS deneyi, ölçülmüş kapsama tablosu veya yeniden üretilebilir karşılaştırma kodu bulunmuyor. Küresel optimumluk ve evrensel paketleme iddiaları bu metinde ayrıntılı bir ispatla desteklenmiyor.

Sabit altın açılı sonlu nokta kümesi, yalnız bu açı kullanıldığı için tam beş katlı dönme simetrisine sahip sayılmaz. Metindeki simetri ve kuazikristal benzetmeleri WSN başarısına ilişkin kanıt yerine kullanılmadı. Kaynakçada Vogel makalesinin tam künyesi de verilmemiş. Zenodo’da barındırılma tek başına hakem değerlendirmesi kanıtı değildir.

**Proje kararı:** Yakın kayıt motivasyon olarak not edildi; yöntem üstünlüğünün dayanağı yapılmadı. Danışmanın kastettiği tam eser daha sonra gelirse ayrıca değerlendirilecek. Bu kaynak belirsizliği dört yerleşimin hesaplanmasını engellemiyor.

Birincil kayıt: <link href="https://zenodo.org/records/21617533" color="#176b60">zenodo.org/records/21617533</link>
API: <link href="https://zenodo.org/api/records/21617533" color="#176b60">zenodo.org/api/records/21617533</link>. Erişim: 10 Kasım 2026.

## Kaynak hiyerarşisi

Vogel modeli: Huang ve diğerlerinin s.3–4’teki formülü ve orada verilen Vogel 1979 atfı. Bizim sonuçlar: teslim edilen Python kodu ve ham koordinatlar. Caldin’in yakın metni: ayrı, sınırlı içerikli ön baskı. Bu kaynakların kanıt düzeyleri birbirine karıştırılmadı.


---


# 7. Doğrulama ve kullanım

Önceki analiz.py dosyası onceki_analiz.py adıyla değiştirilmeden korundu. Yeni çekirdek onun graph, bfs, components, coverage_mask ve union_area işlevlerini çağırır. Eklenen yerleşim üreticileri ve sonuç dışa aktarımı ayrı dosyalardadır.

Altı yeni otomatik test grubu geçti. Bunlar 50 nokta/sınır/benzersizlik, kare satır sayıları, gerçek üçgen kafes koordinatları, Vogel yarıçap-açı sözleşmesi, eski iki örneğin regresyonu ve bütün dışa aktarılan durumların bağımsız kontrolünü içerir. Son testte 5 yerleşim × 51 menzil = 255 durum NetworkX ile karşılaştırıldı; hücre maskeleri sensör diskleri üzerinden ayrıca hesaplandı. BFS ebeveyn kenarları ve menzil arttıkça erişimin azalmaması kontrol edildi.

Mevcut 12 test de önceki incelemede geçmişti. Bu teslimin ana dört yerleşimi ek olarak ince grid ve sayısal integralle kontrol edildi. Tam hassasiyetli koordinatlar CSV/JSON dosyalarında; rapor ekinde okunabilirlik için altı basamakla gösterilir.

## Etkileşimli simülasyonda ne gösteriliyor?

Çalışmanın sonuçlarını anlaşılır kılmak için etkileşimli bir simülasyon hazırlanmıştır. Tarayıcı Python’un ürettiği koordinat, graf, BFS ve kapsama verilerini okur; başka bir rastgele üreteçle yeni konumlar üretmez. Dört yöntem arasında geçiş, iletişim menzili duyarlılığı, BFS katman animasyonu, sensör yolu seçimi, koordinat indirme ve seed 14 örneği sunulur. Tüm sayısal sonuçlar tamamlanmış BFS’ye aittir; animasyon yalnız aramanın katmanlarını açıklar.

Ana karşılaştırmaya dön düğmesi rc=28 m ve seed 42 koşulunu geri getirir. Algılama yarıçapı 12 m, alan 100 × 100 m, sensör sayısı 50 ve sink konumu bütün menzil senaryolarında sabittir. rc=0…50 m durumları 1 m aralıkla önceden hesaplanmıştır. Bu uygulama zamanlı radyo paket simülatörü değildir.

## Yeniden üretim

Windows: py -3.12 -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe kod\uret.py
.venv\Scripts\python.exe -m unittest discover -s kod -v
.venv\Scripts\python.exe kod\rapor_uret.py
.venv\Scripts\python.exe kod\simulasyon_paketle.py

Simülasyon: simulasyon.html dosyasını çift tıklayarak aç. Ağ bağlantısı, kurulum veya sunucu gerekmez. Gerekiyorsa aynı klasörde python -m http.server 8765 komutuyla yerel sunucudan da açılabilir.

## Sonraki bilimsel adım

Önce danışmanla v1 koordinat kurallarını sabitlemek; sonra önceden belirlenmiş çoklu seed, yerleşim fazı ve sınır payı duyarlılığı deneyi yapmak. Arıza, engel, enerji ve gerçek trafik ayrı araştırma aşamalarıdır. Bu rapor tekil başlangıç karşılaştırması ve koordinat teslimidir.


---


# 8. Sonuç ve değerlendirme

Danışmanın istediği dört strateji için 50’şer sensör koordinatı oluşturulmuş; alan, algılama yarıçapı, iletişim yarıçapı ve sink konumu sabit tutularak mevcut graf, BFS ve kapsama kodları uygulanmıştır. Algoritmalar, tam hassasiyetli ham veriler, kimlikli yerleşim görselleri ve karşılaştırmalı sonuçlar birlikte hazırlanmıştır.

Ana koşullarda dört stratejinin de 50 sensörü sink’e erişmektedir. Bu nedenle geometrik ve etkin kapsama eşittir. 1 m örneklemede yaklaşık kare düzen %95,12 ile en yüksek, üçgen kafes %82,56 ile en düşük kapsama vermiştir. Vogel %88,98, rastgele seed 42 ise %87,55 değerindedir. Bu bulgular seçilen v1 koordinatlarının karşılaştırmasıdır; evrensel bir yöntem sıralaması veya optimumluk ispatı değildir.

## Bağlılık kaybının görünür olduğu kontrol örneği

![random14.png](../gorseller/random14.png)

Şekil 3. Aynı fiziksel koşullarda seed 14: 42/50 sensör erişimi, %81,35 geometrik kapsama ve %68,54 etkin kapsama. Turuncu bölge algılanmakta, fakat erişen sensörlerle kapsanmamaktadır. Fark 12,81 yüzde puandır.

Bu örnek, algılanan alanın büyüklüğü ile merkeze aktarılabilir kapsamanın birlikte değerlendirilmesi gerektiğini gösterir. Etkileşimli gösterim aynı hesapları kullanarak bu ayrımı ve BFS’nin çok atlamalı erişim mantığını görünür kılar.

Sonraki aşamada yerleşim parametreleri danışmanla kesinleştirilmeli; rastgele yerleşim çoklu seed ile, düzenli yöntemler ise önceden belirlenen sınır/faz duyarlılığıyla değerlendirilmelidir. Kaynak incelemesindeki optik bulgular ve Caldin’in yakın başlıklı ön baskısı, bu ağda yöntem üstünlüğü kanıtı olarak kullanılmamıştır.


---


# Koordinat eki · Rastgele · seed 42

Kimlikler 1–50 sensör; 51 sink=(50,50). Birim metre. Bu tablo altı ondalık basamak gösterir; hesap girdisi CSV/JSON dosyalarındaki tam hassasiyettir.

| ID | x (m) | y (m) | ID | x (m) | y (m) |

| --- | --- | --- | --- | --- | --- |

| 1 | 77.395605 | 43.887844 | 26 | 19.990820 | 0.736227 |

| 2 | 85.859792 | 69.736803 | 27 | 78.692438 | 66.485086 |

| 3 | 9.417735 | 97.562235 | 28 | 70.516538 | 78.072903 |

| 4 | 76.113970 | 78.606431 | 29 | 45.891578 | 56.874120 |

| 5 | 12.811363 | 45.038594 | 30 | 13.979700 | 11.453007 |

| 6 | 37.079802 | 92.676499 | 31 | 66.840296 | 47.109621 |

| 7 | 64.386512 | 82.276161 | 32 | 56.523611 | 76.499886 |

| 8 | 44.341420 | 22.723872 | 33 | 63.471832 | 55.357940 |

| 9 | 55.458479 | 6.381726 | 34 | 55.920716 | 30.395010 |

| 10 | 82.763117 | 63.166440 | 35 | 3.081783 | 43.671739 |

| 11 | 75.808774 | 35.452597 | 36 | 21.458467 | 40.852864 |

| 12 | 97.069802 | 89.312112 | 37 | 85.340307 | 23.393949 |

| 13 | 77.838350 | 19.463871 | 38 | 5.830274 | 28.138389 |

| 14 | 46.672100 | 4.380377 | 39 | 29.359376 | 66.191651 |

| 15 | 15.428949 | 68.304895 | 40 | 55.703215 | 78.389821 |

| 16 | 74.476216 | 96.750973 | 41 | 66.431354 | 40.638686 |

| 17 | 32.582536 | 37.045971 | 42 | 81.402038 | 16.697292 |

| 18 | 46.955581 | 18.947136 | 43 | 2.271207 | 9.004786 |

| 19 | 12.992151 | 47.570493 | 44 | 72.235935 | 46.187723 |

| 20 | 22.690935 | 66.981399 | 45 | 16.127178 | 50.104478 |

| 21 | 43.715192 | 83.267820 | 46 | 15.231210 | 69.632038 |

| 22 | 70.026510 | 31.236664 | 47 | 44.615628 | 38.102123 |

| 23 | 83.225980 | 80.476436 | 48 | 30.151209 | 63.028259 |

| 24 | 38.747838 | 28.832810 | 49 | 36.181261 | 8.764992 |

| 25 | 68.249550 | 13.975248 | 50 | 11.800590 | 96.189766 |

Merkezlerin sınır kutusu: x=[2.271207, 97.069802], y=[0.736227, 97.562235] m. Alan sınırı her yöntem için [0,100] × [0,100] olarak kalır.


---


# Koordinat eki · Yaklaşık kare ızgara

Kimlikler 1–50 sensör; 51 sink=(50,50). Birim metre. Bu tablo altı ondalık basamak gösterir; hesap girdisi CSV/JSON dosyalarındaki tam hassasiyettir.

| ID | x (m) | y (m) | ID | x (m) | y (m) |

| --- | --- | --- | --- | --- | --- |

| 1 | 12.500000 | 12.500000 | 26 | 56.250000 | 50.000000 |

| 2 | 25.000000 | 12.500000 | 27 | 68.750000 | 50.000000 |

| 3 | 37.500000 | 12.500000 | 28 | 81.250000 | 50.000000 |

| 4 | 50.000000 | 12.500000 | 29 | 93.750000 | 50.000000 |

| 5 | 62.500000 | 12.500000 | 30 | 12.500000 | 62.500000 |

| 6 | 75.000000 | 12.500000 | 31 | 25.000000 | 62.500000 |

| 7 | 87.500000 | 12.500000 | 32 | 37.500000 | 62.500000 |

| 8 | 12.500000 | 25.000000 | 33 | 50.000000 | 62.500000 |

| 9 | 25.000000 | 25.000000 | 34 | 62.500000 | 62.500000 |

| 10 | 37.500000 | 25.000000 | 35 | 75.000000 | 62.500000 |

| 11 | 50.000000 | 25.000000 | 36 | 87.500000 | 62.500000 |

| 12 | 62.500000 | 25.000000 | 37 | 12.500000 | 75.000000 |

| 13 | 75.000000 | 25.000000 | 38 | 25.000000 | 75.000000 |

| 14 | 87.500000 | 25.000000 | 39 | 37.500000 | 75.000000 |

| 15 | 12.500000 | 37.500000 | 40 | 50.000000 | 75.000000 |

| 16 | 25.000000 | 37.500000 | 41 | 62.500000 | 75.000000 |

| 17 | 37.500000 | 37.500000 | 42 | 75.000000 | 75.000000 |

| 18 | 50.000000 | 37.500000 | 43 | 87.500000 | 75.000000 |

| 19 | 62.500000 | 37.500000 | 44 | 12.500000 | 87.500000 |

| 20 | 75.000000 | 37.500000 | 45 | 25.000000 | 87.500000 |

| 21 | 87.500000 | 37.500000 | 46 | 37.500000 | 87.500000 |

| 22 | 6.250000 | 50.000000 | 47 | 50.000000 | 87.500000 |

| 23 | 18.750000 | 50.000000 | 48 | 62.500000 | 87.500000 |

| 24 | 31.250000 | 50.000000 | 49 | 75.000000 | 87.500000 |

| 25 | 43.750000 | 50.000000 | 50 | 87.500000 | 87.500000 |

Merkezlerin sınır kutusu: x=[6.250000, 93.750000], y=[12.500000, 87.500000] m. Alan sınırı her yöntem için [0,100] × [0,100] olarak kalır.


---


# Koordinat eki · Üçgen kafes

Kimlikler 1–50 sensör; 51 sink=(50,50). Birim metre. Bu tablo altı ondalık basamak gösterir; hesap girdisi CSV/JSON dosyalarındaki tam hassasiyettir.

| ID | x (m) | y (m) | ID | x (m) | y (m) |

| --- | --- | --- | --- | --- | --- |

| 1 | 3.125000 | 17.524047 | 26 | 59.375000 | 50.000000 |

| 2 | 15.625000 | 17.524047 | 27 | 71.875000 | 50.000000 |

| 3 | 28.125000 | 17.524047 | 28 | 84.375000 | 50.000000 |

| 4 | 40.625000 | 17.524047 | 29 | 96.875000 | 50.000000 |

| 5 | 53.125000 | 17.524047 | 30 | 3.125000 | 60.825318 |

| 6 | 65.625000 | 17.524047 | 31 | 15.625000 | 60.825318 |

| 7 | 78.125000 | 17.524047 | 32 | 28.125000 | 60.825318 |

| 8 | 9.375000 | 28.349365 | 33 | 40.625000 | 60.825318 |

| 9 | 21.875000 | 28.349365 | 34 | 53.125000 | 60.825318 |

| 10 | 34.375000 | 28.349365 | 35 | 65.625000 | 60.825318 |

| 11 | 46.875000 | 28.349365 | 36 | 78.125000 | 60.825318 |

| 12 | 59.375000 | 28.349365 | 37 | 9.375000 | 71.650635 |

| 13 | 71.875000 | 28.349365 | 38 | 21.875000 | 71.650635 |

| 14 | 84.375000 | 28.349365 | 39 | 34.375000 | 71.650635 |

| 15 | 3.125000 | 39.174682 | 40 | 46.875000 | 71.650635 |

| 16 | 15.625000 | 39.174682 | 41 | 59.375000 | 71.650635 |

| 17 | 28.125000 | 39.174682 | 42 | 71.875000 | 71.650635 |

| 18 | 40.625000 | 39.174682 | 43 | 84.375000 | 71.650635 |

| 19 | 53.125000 | 39.174682 | 44 | 3.125000 | 82.475953 |

| 20 | 65.625000 | 39.174682 | 45 | 15.625000 | 82.475953 |

| 21 | 78.125000 | 39.174682 | 46 | 28.125000 | 82.475953 |

| 22 | 9.375000 | 50.000000 | 47 | 40.625000 | 82.475953 |

| 23 | 21.875000 | 50.000000 | 48 | 53.125000 | 82.475953 |

| 24 | 34.375000 | 50.000000 | 49 | 65.625000 | 82.475953 |

| 25 | 46.875000 | 50.000000 | 50 | 78.125000 | 82.475953 |

Merkezlerin sınır kutusu: x=[3.125000, 96.875000], y=[17.524047, 82.475953] m. Alan sınırı her yöntem için [0,100] × [0,100] olarak kalır.


---


# Koordinat eki · Vogel ayçiçeği

Kimlikler 1–50 sensör; 51 sink=(50,50). Birim metre. Bu tablo altı ondalık basamak gösterir; hesap girdisi CSV/JSON dosyalarındaki tam hassasiyettir.

| ID | x (m) | y (m) | ID | x (m) | y (m) |

| --- | --- | --- | --- | --- | --- |

| 1 | 55.000000 | 50.000000 | 26 | 15.982064 | 39.147350 |

| 2 | 43.614198 | 55.849918 | 27 | 83.044096 | 34.732789 |

| 3 | 50.977449 | 38.862469 | 28 | 35.684472 | 84.206222 |

| 4 | 58.048890 | 60.498351 | 29 | 37.223707 | 14.478650 |

| 5 | 35.229298 | 47.387271 | 30 | 83.996345 | 67.867526 |

| 6 | 63.992099 | 41.099372 | 31 | 12.238614 | 59.953780 |

| 7 | 45.319917 | 67.409676 | 32 | 71.463832 | 16.618809 |

| 8 | 41.074574 | 32.814635 | 33 | 56.827772 | 89.728850 |

| 9 | 69.364605 | 57.071923 | 34 | 17.642352 | 24.940419 |

| 10 | 29.854356 | 58.315829 | 35 | 91.391312 | 46.570814 |

| 11 | 59.711532 | 29.247021 | 36 | 21.389879 | 80.926703 |

| 12 | 57.176575 | 72.880052 | 37 | 50.208400 | 7.280490 |

| 13 | 28.369720 | 37.464810 | 38 | 79.093481 | 82.071317 |

| 14 | 75.374781 | 44.421426 | 39 | 6.312405 | 45.951044 |

| 15 | 34.514166 | 72.027005 | 40 | 85.399876 | 23.132756 |

| 16 | 46.422414 | 22.392014 | 41 | 41.945739 | 94.273343 |

| 17 | 71.962870 | 68.510330 | 42 | 25.738661 | 11.446305 |

| 18 | 20.444861 | 51.222198 | 43 | 94.458356 | 62.184192 |

| 19 | 71.558205 | 28.546707 | 44 | 8.507793 | 71.293116 |

| 20 | 48.557673 | 81.191661 | 45 | 66.397053 | 5.771766 |

| 21 | 29.487299 | 25.418928 | 46 | 67.983788 | 94.176729 |

| 22 | 82.494384 | 54.372073 | 47 | 6.427293 | 29.350081 |

| 23 | 22.467574 | 69.156345 | 48 | 96.570805 | 35.641723 |

| 24 | 57.523442 | 16.557545 | 49 | 25.100987 | 92.485752 |

| 25 | 67.401331 | 80.367642 | 50 | 39.555001 | 1.359461 |

Merkezlerin sınır kutusu: x=[6.312405, 96.570805], y=[1.359461, 94.273343] m. Alan sınırı her yöntem için [0,100] × [0,100] olarak kalır.