# Kaynak İncelemesi ve Araştırma Kararları

10 Kasım 2026 • Kablosuz Sensör Ağlarında Yerleşim Stratejileri, Ağ Bağlantısallığı ve Etkin Kapsama Analizi

## 1. İncelemenin kapsamı

Yüklenen 10 WSN makalesi ve bir ptychography makalesinin metinleri çıkarılarak araştırma soruları, model varsayımları, ilgili yöntemler, sonuçlar ve bu projeye aktarılabilecek kararlar incelendi. WSN makaleleri toplam 124, optik makale 11 PDF sayfasıdır. Bu belge makalelerin tüm matematiksel ispatlarının yeniden yapılması veya deneylerinin yeniden üretilmesi anlamına gelmez. Bağımsız sayısal yeniden üretim yalnızca kullanıcının iki sensör ağı örneği için ve ayrıca 1000 rastgele yerleşim özeti için yapılmıştır.

İki “Optimization of overlap uniformness for ptychography” dosyasının SHA-256 özetleri aynıdır; bunlar tek kaynaktır. Hocanın belirttiği “Golden Angle and Fibonacci Spirals Link Sunflower Packing to Hexagonal Order — Andrew Stewart Caldin — 2026” başlıklı metin eklerde yoktur. Bu çalışma okunmuş veya bibliyografik olarak doğrulanmış sayılmamıştır. Dosya adları yerine PDF içindeki başlık ve yazarlar esas alınmıştır. Aşağıdaki sayfalar, aksi belirtilmedikçe PDF sayfa sırasıdır.

## 2. Kaynakların ayrıntılı değerlendirmesi

### [L1] Bai ve diğerleri, 2008

**Başlık:** Complete Optimal Deployment Patterns for Full-Coverage and k-Connectivity (k ≤ 6) Wireless Sensor Networks. **Dosya:** bai2008.pdf, 10 sayfa.

**Problem ve yöntem:** Algılama ve iletişim yarıçaplarının oranına bağlı olarak tam alan kapsaması ve birden fazla bağımsız iletişim yolu sağlayan düzenli yerleşimlerin tasarlanmasıdır. Özellikle 3 ve 5 bağlantısallık için yeni düzenler önerilir. Sensör sayısını azaltan düzenleri karşılaştırmak üzere deployment polygon yaklaşımı kullanılır. Düzenli desenler içindeki optimumluk için γ-optimality tanımlanır; bu kavram tüm olası sonlu yerleşimler içindeki küresel optimumlukla aynı değildir.

**İlgili bölümler:** s. 1 özet ve problem; s. 2–4 tanımlar ve desenler; s. 5–8 optimumluk ve değerlendirme; son bölümlerde sonuç ve ispat ekleri. s. 3'te desenin Rc/Rs oranıyla biçim değiştirmesi açıkça görülür.

**Projeye katkı:** Rc/Rs oranı deney tasarımının temel değişkenidir. Bizde 28/12=2,3333. Sadece tek sensör sayısı ve tek menzille “en iyi düzen” iddiası kurulamaz. Ayrıca k-bağlantısallık, sensörlerin derece sayısıyla veya BFS erişim oranıyla özdeş değildir.

**Aktarım sınırı:** Düzenli/asimptotik desen sonuçları, 100×100 m karede tam 50 sensör ve kenar kesilmeleri olan örneği otomatik olarak optimal yapmaz. Bu makale Vogel'in üstünlüğünü göstermiyor.

### [L2] Biagioni ve Sasaki, 2003

**Başlık:** Wireless Sensor Placement For Reliable and Efficient Data Collection. HICSS'03. **Dosya:** biagioni2003.pdf, 10 sayfa.

**Problem ve yöntem:** Sensörlerin ortamı yeterli mekânsal çözünürlükle örneklemesi ve düğüm arızalarında iletişimin sürmesi birlikte ele alınır. Bir ve iki boyutlu yerleşimler; kare, üçgen, altıgen, halka ve yıldız düzenleri geometrik olarak analiz edilir. Örnekleme mesafesi ile radyo menzili ayrı parametrelerdir.

**Bulgular ve önemi:** Düzen seçimi uygulamanın örnekleme ihtiyacına ve iletişim menziline bağlıdır. s. 2'deki model, mesafeye dayalı iletişim eşiğini açıkça tanımlar; s. 9'daki değerlendirme ve ek geometri, geniş alan varsayımını görünür kılar. Tek düğüm arızasına dayanma hedefi bugünkü başlangıç bağlılığından daha güçlüdür.

**Projeye karar:** “Alanı görüyor” ile “merkeze veri taşıyabiliyor” ayrı ölçülecek. Sonraki aşamada arızayla kaybolan sensörün kendi kapsaması ile onun röle görevi kaybolunca erişimi kesilen sağlam sensörlerin kapsaması ayrıştırılacak. Sınır etkisi ayrı raporlanacak.

### [L3] Alablani ve Alenazi, 2019

**Başlık:** Performance Evaluation of Sensor Deployment Strategies in WSNs Towards IoT. **Dosya:** alablani2019.pdf, 8 sayfa.

**Yöntem:** Rastgele, kare ızgara, üçgen ızgara, altıgen köşe düzeni ve tri-hexagon tiling karşılaştırılır. Kapsama, uçtan uca gecikme ve derece/betweenness temelli düğüm saldırıları karşısında dayanıklılık değerlendirilir. Engelli saha kullanılır; örnek deneylerde 500 m ölçeği, Rs=30 m ve Rc=60 m bulunur (s. 4).

**Sonuç:** Makalenin koşullarında kare ızgara kapsamada, THT gecikmede öne çıkar; düzenli yerleşimler rastgele yerleşimden daha dayanıklı bulunur. Bunlar koşula bağlı deney sonuçlarıdır, her sahaya geçerli sıralama değildir.

**Kritik ayrım:** s. 2–3 ve Şekil 1'deki triangle grid ile hexagon grid farklıdır. Hocanın istediği şaşırtmalı satırlar triangle grid ailesidir; bal peteğinin köşe noktaları değildir.

**Projeye karar:** Hedefli arızada derece ve betweenness sıralamaları ayrı senaryolar olacak; sıralamanın baştan sabit mi, her silmeden sonra yeniden mi hesaplandığı kaydedilecek. BFS atlama sayısı tek başına gerçek uçtan uca gecikme değildir; makalenin s. 3–4'teki gecikme modeli işlem, kuyruk, iletim ve yayılım bileşenleri içerir.

### [L4] Elloumi ve diğerleri, 2018

**Başlık:** Optimization of wireless sensor networks deployment with coverage and connectivity constraints. DOI: 10.1007/s10479-018-2943-7. **Dosya:** elloumi2018.pdf, 24 sayfa. PDF 2018 telifli sürümdür; dergi cilt/sayfa bilgisiyle çevrimiçi ilk yayım yılı karıştırılmamalıdır.

**Problem:** Önceden tanımlı aday konumlar ve hedef noktaları için minimum connected k-coverage. Amaç sabit N yerleşimlerini kıyaslamak değil, gerekli sensör sayısını en aza indirmektir.

**Yöntem:** Önceki MIP1 ile tek emtialı akış temelli MIP2 ve MTZ kısıtlı MIP3 karşılaştırılır. Algılama grafı ve iletişim grafı ayrı kurulur. MIP2'de akış korunumu, seçilen sensörlerin verisinin sink'e taşınmasını sağlar (özellikle s. 8–10). MIP3'te sıra kısıtları bağlantı yapısını düzenler. Sonuç bölümünde tek kapsamalı ızgaralarda MIP3, rastgele graflarda ve çoklu kapsamada MIP2'nin avantajları tartışılır.

**Önemli koşul:** s. 6 Corollary 1, d-düzenli hedef örüntüsü için Rco ≥ 2Rse+d koşulunu verir. Aynı eserde aktarılan sürekli alan tam kapsama sonuçlarıyla bu ayrık hedef sonucu birbirine karıştırılmamalıdır. Bizim %87,55 örnekleme sonucumuz tam sürekli alan kapsaması değildir; dolayısıyla yalnızca Rc≥2Rs diyerek bağlılık garantisi çıkaramayız. Sink'in ağa katılma koşulu da ayrıca denetlenir.

**Projeye karar:** Bugün MILP çözücü gerekli değildir. Önce sabit 50 düğümün analizi doğrulanır; sonraki araştırma aşamasında küçük aday kümelerinde optimum referans çözümü üretilebilir. Hedef kapsama ile alan kapsama farklı veri modelleri olarak tutulur.

### [L5] Fellah ve Kaddour, 2017

**Başlık:** Exact and Efficient Heuristic Deployment in WSN under Coverage, Connectivity, and Lifetime Constraints. DOI: 10.4018/IJMCMC.2017040103. **Dosya:** fellah2017.pdf, 17 sayfa, basılı s. 27–43.

**Yöntem:** Sonlu aday konumlar üzerinden minimum sensör yerleştirme için lifetime-unaware ve lifetime-aware MILP modelleri kurulur. Hedeflerin izlenmesiyle oluşan veri ve röle trafiği akış değişkenleriyle temsil edilir. Ömürlü sürümde alma ve uzaklığa bağlı gönderme enerjisi, istenen çalışma süresini sağlayacak şekilde sınırlandırılır. Büyük problemler için LP gevşetmesi ve sequential fixing temelli üç sezgisel kullanılır (PDF s. 4–7).

**Bulgular:** Ömür şartı aynı kapsama için daha fazla sensör veya daha dengeli röle yükü gerektirebilir. Makalede ağ ömrü ilk sensörün enerjisinin bitmesiyle tanımlanır; tüm makaleler aynı ömür tanımını kullanmaz.

**Projeye karar:** Enerji hesabı trafik modeli ve donanım katsayıları gelmeden eklenmeyecek. Arıza dayanıklılığı, enerji verimliliği diye adlandırılmayacak. İleride energy model eklentisi ve “ilk düğüm kaybı / etkin kapsama eşiği / sink erişim eşiği” ayrı durma ölçütleri olacak.

### [L6] Hoyingcharoen ve Teerapabkajorndet, 2019

**Başlık:** Expected Probabilistic Detection and Sink Connectivity in Wireless Sensor Networks. IEEE Sensors Journal 19(12), başlangıç s. 4480. **Dosya:** hoyingcharoen2019.pdf, 14 sayfa.

**Yöntem:** Sonlu dikdörtgende bağımsız düzgün rastgele yerleşim ve merkez sink için beklenen algılama olasılığı ile beklenen sink bağlantı derecesi türetilir. Algılama Gaussian benzeri olasılıksal, iletişim ikili disk modelidir. Sınır etkileri analize katılır. MATLAB simülasyonlarıyla karşılaştırılır.

**Bulgular ve sınır:** Özellikle s. 10–12, analitik sink bağlantı yaklaşımının yoğunluk ve göreli menzile bağlı hatalarını ve kapsamaya bağlılığın basit olmadığını tartışır. Beklenen sink bağlantı derecesi, belirli bir gerçekleşimde BFS ile erişen sensör oranıyla aynı nicelik değildir. Makale s. 11'de beklenen dayanma davranışını katı k-bağlantısallık tanımından ayırır.

**Projeye karar:** Rastgele yöntem tek seed ile temsil edilmeyecek. Sonlu kare sınırları korunacak; diskte düzgün rastgele üretim formülü kareye uygulanmayacak. Olasılıksal algılama ayrı bir sonraki model olacak, mevcut 12 m sert eşik sonucu ile karıştırılmayacak.

### [L7] Hung ve diğerleri, 2009

**Başlık:** Spiral Movement Deployment Mechanism for Obstacle-Resistance in Wireless Sensor Networks. DOI: 10.1109/MDM.2009.84. **Dosya:** hung2009.pdf, 6 sayfa, basılı s. 478–483.

**Yöntem:** Robot, altı yönlü hareket dizisiyle sensör bırakır; engelle karşılaşınca yönlendiren/referans sensörler ve sol el kuralı kullanılarak engel çevresine geçilir. Kararlı durum ve engel durumu ayrı işlenir (s. 2–4).

**Kritik ayrım:** Buradaki spiral robotun hareket kuralıdır. r=c√i ve altın açılı Vogel nokta üreticisinin WSN testi değildir. Bu kaynağı “ayçiçeği zaten üstün bulundu” diye kullanmak hatalı olur.

**Projeye karar:** Gelecekte kurulum rotası ve yerleşim koordinatları ayrı modüller olmalı. Engel etrafında yürümek ile radyo/algılama engel modeli de ayrı kararlardır. Bugünkü engelsiz modelde robot hareketi uygulanmaz.

### [L8] Farsi ve diğerleri, 2019

**Başlık:** Deployment Techniques in Wireless Sensor Networks, Coverage and Connectivity: A Survey. DOI: 10.1109/ACCESS.2019.2902072. **Dosya:** farsi2019.pdf, 15 sayfa.

**Kapsam:** Klasik yerleşim, meta-sezgisel ve self-scheduling yaklaşımlarını sınıflandırır; kapsama türleri, algılama modelleri, bağlantı, enerji, ölçütler ve simülatör seçeneklerini karşılaştırır.

**Projeye katkı:** Literatür bölümünün omurgası ve kavram sözlüğüdür. Sonuç bölümünde verinin sink'e ulaşmadığı kapsamanın hizmet kalitesini tek başına açıklamadığı vurgulanır.

**Aktarım sınırı:** Derleme makalesi tek bir yöntemin bizim parametrelerde kazandığını ispatlamaz. Belirli bir nicel iddia kullanılacaksa derlemenin atıf yaptığı asıl deney/teorem kontrol edilmelidir. Bu nedenle şu aşamada özgünlük iddiamız “literatürde hiç yapılmadı” değildir.

### [L9] Kim ve diğerleri, 2012

**Başlık:** Regular Sensor Deployment Patterns for p-Coverage and q-Connectivity in Wireless Sensor Networks. **Dosya:** kim2012.pdf, 6 sayfa.

**Yöntem:** Üçgen, kare ve altıgen düzenlerde düğümler arası uzaklık ile algılama/iletişim menzillerinden kapsama düzeyi ve bağlantısallık koşulları türetilir. İstenen p ve q için aralıkların ters yönde bulunması ele alınır. Sayısal karşılaştırma, hedeflenen kapsama düzeyini sağlamak için gereken sensör sayısı üzerindendir.

**İlgili bölümler:** s. 3–5 düzenlere ait teoremler; s. 5 sayısal sonuçlar ve sonuç. Üçgen düzenin yüksek çoklu kapsama taleplerinde güçlü oluşu tartışılır.

**Projeye karar:** p-kapsama (bir noktayı kaç sensörün görmesi) ile q-bağlantısallık (grafın bağımsız yol/arıza toleransı) ayrı sembollerle saklanacak. Minimum derece ≥q, genel bir grafın q-bağlantılı olduğunu kanıtlamaz. Sonlu 50 sensör sınırında bu özellikler ayrıca hesaplanır.

### [L10] Yun ve diğerleri, 2010

**Başlık:** Optimal Deployment Patterns for Full Coverage and k-Connectivity (k ≤ 6) Wireless Sensor Networks. DOI: 10.1109/TNET.2010.2040191. **Dosya:** ziqiuyun2010.pdf, 14 sayfa, basılı s. 934–947.

**Yöntem ve ilişki:** L1'in önceki konferans sürümünü açıkça belirtir; genişletilmiş dergi çalışmasıdır. 3, 4, 5 ve 6 bağlantısallık düzenleri, deployment polygon yaklaşımı ve farklı menzil oranları incelenir. Gerçekçi bağlantı olasılığına ilişkin tartışma da içerir.

**Projeye karar:** L1 ve L10 iki bağımsız deneysel doğrulama gibi sayılmayacak. Düzenli desen optimumluğu, teoremdeki sınıf ve menzil aralığıyla birlikte ifade edilecek. Gerçek radyo için deterministic disk bir başlangıç yaklaşımıdır; paket teslimini kanıtlamaz.

### [L11] Huang ve diğerleri, 2014

**Başlık:** Optimization of overlap uniformness for ptychography. Optics Express 22(10), 12634–12644. DOI: 10.1364/OE.22.012634. **Dosya:** iki özdeş PDF, tek kaynak.

**Yöntem:** Mesh, eşmerkezli ve Fermat spiral tarama noktaları optik görüntü yeniden oluşturması için karşılaştırılır. s. 3'te Vogel formu r=c√n, θ=nφ0 ve yaklaşık 137,508° altın açı verilir. Örtüşme tekdüzeliği ve periyodik taramanın oluşturduğu görüntü artefaktları analiz edilir; sayısal deneyler ve gerçek ölçümler kullanılır.

**Sonuç ve sınır:** Fermat taraması özellikle düşük örtüşme ve kusurlu ölçüm koşullarında görüntü kalitesini artırır. Bu sonuç kablosuz iletişim grafının bağlı, enerji açısından iyi veya arızalara dayanıklı olduğunu göstermez. Optik rekonstrüksiyonun hata ölçütüyle WSN etkin kapsaması farklıdır.

**Projeye karar:** Vogel için motivasyon ve koordinat formülü kaynağı olabilir. “Düşük simetri / örtüşme dağılımı avantajı WSN'de de görülür mü?” bir hipotezdir, sonuç değil. Disk biçimli doğal düzeni kareye uyarlama tercihi mutlaka belgelenmelidir.

## 3. Birlikte okunduğunda çıkan mimari gereksinimler

1. Yerleşim, algılama, iletişim ve arıza modelleri ayrı işlevler olmalı; aynı koordinatlar farklı bağlantı modelleriyle tekrar değerlendirilebilmeli.
2. Geometrik kapsama, sink erişimi ve etkin kapsama her deneyde birlikte saklanmalı. Etkin kapsama geometrik kapsamayı aşamaz.
3. Sink grafın parçasıdır; bugünkü görevde algılama sensörü değildir. Kenar ve bağlı bileşen sayısına katılır, sensör erişim paydasına katılmaz.
4. Alanın dışındaki disk parçaları sayılmamalı; örtüşen bölgeler alan toplamında bir kez sayılmalı.
5. BFS ağı analiz eder; gerçek veri yönlendirme protokolü veya paket kaybı simülatörü değildir.
6. Temel deneyde tek radyo eşiği korunmalı. Olasılıksal bağlantı, enerji, engeller ve zamanlı trafik sonraki sürümler olmalı.
7. “Vogel en iyi” sonucu peşinen belirlenmemeli. Önce hangi menzil, sınır ve arıza koşullarında hangi ödünleşim bulunduğu ölçülmeli.

## 4. Proje metninde düzeltilmesi gereken ifadeler

- “Eş alanlı rastgele: diskte r=R√u” eski dairesel saha fikrine aittir. Hocanın kare alanı için x,y bağımsız U(0,100) kullanılacak.
- “Izgarayı kırp, N'i eşitle” tek başına algoritma değildir. Hangi noktaların atıldığı, sıra, kaydırma ve aralık açık olmalı; aksi halde yöntemler yeniden üretilemez.
- “Altıgen” etiketine açıkça “şaşırtmalı satırlar / üçgen kafes” eklenmeli.
- “Ayçiçeği için literatürde ölçülmemiştir” doğrulanmış kapsamlı tarama olmadan kurulamaz. Bu ekler, bu iddiayı kanıtlamaya yetmez.
- AS4 artımlı büyüme için c sabit tutulmalı. Her N değişiminde c yeniden hesaplanırsa eski sensörler yer değiştirir; o durumda artımlı büyüme iddiası geçersizdir.
- Bağlı bileşen sayısının bir olması, tek düğüm arızasına dayanıklılık sağlamaz. Sink'e kritik düğümler ayrıca bulunmalı.

## 5. Araştırmanın savunulabilir çerçevesi

Araştırma alanı kablosuz iletişim ve ağlardır; graf teorisi analiz aracıdır. Ana soru: “Aynı fiziksel bütçede yerleşim stratejisi, geometrik kapsama ile sink'e erişen kapsama arasındaki farkı ve arıza sonrası hizmet kaybını nasıl değiştirir?” Başlangıç çıktısı karşılaştırılabilir, yeniden üretilebilir analiz çekirdeğidir. Canlı izleme bunun daha sonraki uygulama katmanıdır. Yenilik iddiası, sonuçlar ve ek literatür taraması tamamlandıktan sonra daraltılarak yazılmalıdır.
