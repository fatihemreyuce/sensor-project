from pathlib import Path
import json,csv,html,hashlib
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet,ParagraphStyle
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer,Table,TableStyle,Image,PageBreak,KeepTogether

ROOT=Path(__file__).resolve().parents[1]
RESULTS=json.loads((ROOT/'veri/sonuclar.json').read_text(encoding='utf-8'))
DATA=json.loads((ROOT/'veri/simulasyon_verisi.json').read_text(encoding='utf-8'))
OUT=ROOT/'rapor';OUT.mkdir(exist_ok=True)
pdfmetrics.registerFont(TTFont('Arial','C:/Windows/Fonts/arial.ttf'))
pdfmetrics.registerFont(TTFont('Arial-Bold','C:/Windows/Fonts/arialbd.ttf'))
pdfmetrics.registerFontFamily('Arial',normal='Arial',bold='Arial-Bold',italic='Arial',boldItalic='Arial-Bold')
styles=getSampleStyleSheet()
for name in styles.byName:styles[name].fontName='Arial'
styles['Normal'].fontSize=9.5;styles['Normal'].leading=14;styles['Normal'].spaceAfter=8
styles['Title'].fontName='Arial-Bold';styles['Title'].fontSize=26;styles['Title'].leading=31;styles['Title'].textColor=colors.HexColor('#143e3b');styles['Title'].alignment=TA_LEFT
styles['Heading1'].fontName='Arial-Bold';styles['Heading1'].fontSize=18;styles['Heading1'].leading=23;styles['Heading1'].textColor=colors.HexColor('#143e3b');styles['Heading1'].spaceAfter=14
styles['Heading2'].fontName='Arial-Bold';styles['Heading2'].fontSize=12;styles['Heading2'].leading=16;styles['Heading2'].textColor=colors.HexColor('#176b60')
styles.add(ParagraphStyle('Small',fontName='Arial',fontSize=7.5,leading=10,spaceAfter=5))
styles.add(ParagraphStyle('Formula',fontName='Arial',fontSize=10,leading=16,backColor=colors.HexColor('#edf4f1'),borderPadding=8,spaceBefore=6,spaceAfter=14))
story=[];md=[]

def para(text,style='Normal'):
    story.append(Paragraph(text,styles[style]));md.append(text.replace('<b>','**').replace('</b>','**').replace('<br/>','\n'))
def title(text):para(text,'Heading1');md[-1]='# '+md[-1]
def sub(text):para(text,'Heading2');md[-1]='## '+md[-1]
def page():story.append(PageBreak());md.append('\n---\n')
def figure(name,width=480):
    from PIL import Image as PI
    p=ROOT/'gorseller'/name
    with PI.open(p) as im:w,h=im.size
    story.append(Image(str(p),width=width,height=width*h/w));story.append(Spacer(1,10));md.append(f'![{name}](../gorseller/{name})')
def table(rows,widths=None,small=False):
    style=styles['Small'] if small else styles['Normal']
    cells=[[Paragraph(str(v),style) for v in row] for row in rows]
    t=Table(cells,colWidths=widths,repeatRows=1,hAlign='LEFT')
    t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#dcece6')),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,colors.HexColor('#f3f6f4')]),('VALIGN',(0,0),(-1,-1),'TOP'),('LEFTPADDING',(0,0),(-1,-1),6),('RIGHTPADDING',(0,0),(-1,-1),6),('TOPPADDING',(0,0),(-1,-1),4),('BOTTOMPADDING',(0,0),(-1,-1),4)]))
    story.append(t);story.append(Spacer(1,12))
    md.extend(['| '+' | '.join(map(str,row))+' |' for row in rows[:1]])
    md.append('| '+' | '.join('---' for _ in rows[0])+' |')
    md.extend('| '+' | '.join(map(str,row))+' |' for row in rows[1:])

para('Kablosuz Sensör Ağlarında<br/>Dört Yerleşim Stratejisinin<br/>Karşılaştırmalı Analizi','Title')
para('Geometrik kapsama, sink erişilebilirliği ve etkin kapsama','Heading2')
para('Fatih Emre Yüce • 10 Kasım 2026 • Deney sözleşmesi v1','Small')
para('Danışman talebine göre 50 sensörün rastgele, yaklaşık kare ızgara, şaşırtmalı üçgen kafes ve Vogel ayçiçeği düzenlerinde yerleştirilmesi incelendi. Önceki doğrulanmış kapsama, iletişim grafı ve BFS işlevleri bu koordinatlara uygulandı.')
para('<b>Temel sonuç:</b> Ana deneyde dört yerleşimin de bütün sensörleri sink’e erişti. Bu nedenle her birinde geometrik ve etkin kapsama eşit. Seçilen v1 koordinatları arasında en yüksek 1 m kapsama yaklaşık kare ızgarada elde edildi. Bu, tüm olası kare veya üçgen düzenler için bir optimumluk sonucu değildir.')
table([['Yerleşim','Kenar','Erişim','Geometrik','Etkin'],*[[r['name'].replace(' · seed 42',' (42)'),r['edge_count'],f"{r['reachable']}/50",f"%{r['geometric_pct']:.2f}",f"%{r['effective_pct']:.2f}"] for r in RESULTS[:4]]],[165,55,65,95,95])
figure('karsilastirma.png',470)
para('Tablo 1. Ana deney: 100 × 100 m kare, rs=12 m, rc=28 m, sink=(50,50). Rastgele satır tek seed 42 örneğidir; rastgele yöntemin ortalaması değildir.','Small')

page();title('1. Ortak koşullar ve koordinat kuralları')
table([['Sabit','Tanım'],['Alan / sensör','[0,100] × [0,100] m; 50 sensör, kimlik 1–50'],['Sink','(50,50) m; kimlik 51; iletişim yapar, algılama yapmaz'],['Algılama / iletişim','rs=12 m; rc=28 m; iki düğüm arası uzaklık ≤rc ise kenar'],['Sayısal kapsama','1 m hücre merkezleri; 10.000 örnekleme noktası'],['Doğrulama','0,1 m ızgara; kareye kırpılmış disk birleşiminin sayısal integrali']],[120,355])
para('Danışmanın sabitlediği koşullar korunmuştur. Satır aralığı, sınır payı, üçgen yamanın seçimi ve Vogel indekslemesi belirtilmediği için önceki mimari plandaki önerilen v1 tanımları kullanılmıştır. Bu tercihler sonuç görülmeden belirlenen sözleşmelerdir; danışman onayı alınmış ayrıntılar olarak sunulmaz.')
sub('1.1 Rastgele yerleşim')
para('xᵢ,yᵢ bağımsız U(0,100); NumPy default_rng(42), PCG64; uniform((0,0),(100,100),(50,2)) tek çağrısı. Aynı seed farklı bir rastgele üreteçte aynı koordinatları garanti etmez. Kimlikler üretim sırasıdır. Seed 14 yalnız ek kopuk ağ gösterimidir.')
sub('1.2 Yaklaşık kare ızgara')
para('n=(7,7,7,8,7,7,7), j=0…6, i=0…nⱼ−1, d=12,5 m.','Formula')
para('yⱼ=12,5+j·d; xᵢⱼ=[100−(nⱼ−1)d]/2+i·d.','Formula')
para('Yedi sensörlü satırlar x=12,5…87,5 m; sekiz sensörlü orta satır x=6,25…93,75 m. Kimlikler aşağıdan yukarı, satır içinde soldan sağa verilir. Orta satırın yarım adımlı farkı nedeniyle tüm noktalar tek kusursuz kare kafese ait değildir.')
sub('1.3 Şaşırtmalı satırlardan üçgen kafes')
para('Aynı satır sayıları yalnız tam 50 noktayı belirlemek için seçildi. Ham xᵢⱼ=d[i+(j mod 2)/2], ham yᵢⱼ=j·√3·d/2. Kümenin sınırlayıcı kutusu tek bir öteleme ile (50,50)’ye merkezlenir. x ve y ayrı ölçeklenmez. Yatay aralık 12,5 m, düşey aralık yaklaşık 10,8253 m’dir. Sensörler bal peteği köşelerine yerleştirilmez.')
sub('1.4 Vogel ayçiçeği spirali')
para('α=π(3−√5)≈137,507764°; i=0…49; rᵢ=50√[(i+0,5)/50]; θᵢ=iα.','Formula')
para('xᵢ=50+rᵢcosθᵢ; yᵢ=50+rᵢsinθᵢ. Yarım indeksli doğal disk varyantıdır; klasik r=c√i ile aynı koordinatlar değildir. Faz sıfırdır. Kimlik i+1’dir. Kareye germe, köşelere ek sensör veya sonuçtan sonra faz optimizasyonu uygulanmamıştır.')

page();title('2. Yerleşimleri birlikte okumak')
figure('dort_yerlesim.png',475)
para('Şekil 1. Aynı eksen ve ölçek. İnce çemberler 12 m algılama yarıçapını, yıldız sink’i gösterir. Kimlikler CSV dosyaları ve koordinat eki ile aynıdır. Çemberlerin kare dışındaki parçaları kapsama hesabına katılmaz.','Small')

page();title('2.1 İletişim ve etkin kapsama haritaları')
figure('dort_etkin_kapsama.png',475)
para('Şekil 2. Yeşil alan sink’e erişen sensörlerle kapsanır; açık alan kapsama dışındadır. İnce gri çizgiler iletişim kenarlarıdır. Ana koşullarda bütün sensörler eriştiğinden geometrik ve etkin kapsama bölgeleri örtüşür. Her harita aynı 100 × 100 m kareyi ve aynı 1 m ızgarayı kullanır.','Small')

page();title('3. Graf, BFS ve kapsama hesabı')
sub('İletişim ve sink erişimi')
para('Sensörler ile sink toplam 51 düğümlü yönsüz grafı oluşturur. Farklı i,j için (xᵢ−xⱼ)²+(yᵢ−yⱼ)²≤28² koşulunda bir kenar eklenir. Öz kenar yoktur; her yönsüz kenar bir kez sayılır. BFS sink’ten başlar. Doğrudan sink komşuluğu gerekmez: çok atlamalı yol yeterlidir. Ulaşılamayan düğümün atlama değeri −1’dir.')
sub('İki farklı alan ölçütü')
para('C_geo = kare içindeki bütün algılama disklerinin birleşim alanı / 10.000.','Formula')
para('C_eff = kare içindeki yalnız sink’e erişen sensör disklerinin birleşim alanı / 10.000.','Formula')
para('Örtüşen bölgeler bir kez sayılır. Sink’in algılama diski yoktur. Her zaman C_eff≤C_geo. Fark yüzde puan olarak raporlanır. Ana grid noktaları (a+0,5,b+0,5), a,b=0…99’dur. 1 m sonuçları sürekli alan için yaklaşık değerlerdir.')
table([['Yerleşim','Bileşen','Sink kenarı','Maks. hop','Ort. hop'],*[[r['name'],r['component_count'],r['sink_edges'],r['max_hops'],f"{r['mean_hops']:.2f}"] for r in RESULTS[:4]]],[175,65,80,75,80],True)
para('Hop ortalaması erişilebilir 50 sensör üzerinden alınır; sink paydaya dahil değildir. BFS en kısa atlama sayısını verir. Gerçek radyo gecikmesi, paket teslim oranı, enerji tüketimi ve parazit bu modelde hesaplanmaz.')
sub('Ek örnek: kapsama neden tek başına yeterli değil?')
para('Seed 14’te 234 kenar, 42 erişen sensör ve 43/8 düğümlü iki bileşen vardır. Geometrik kapsama %81,35, etkin kapsama %68,54; fark 12,81 yüzde puandır. Erişilemeyenler 15,21,27,37,41,46,48,50 kimlikli sensörlerdir. Bu örnek ana rastgele satırın yerine geçirilmemiştir.')

page();title('4. Sonuçların yorumu ve sayısal hassasiyet')
table([['Yerleşim','1 m (%)','0,1 m (%)','İntegral (%)'],*[[r['name'],f"{r['geometric_pct']:.4f}",f"{r['fine_geometric_pct']:.4f}",f"{r['integral_geometric_pct']:.6f}"] for r in RESULTS[:4]]],[180,90,95,110],True)
para('Tablo 3. Ana koşullarda tüm sensörler eriştiği için bu değerler hem geometrik hem etkin kapsama için geçerlidir. İntegral, düşey kesitlerdeki disk aralıklarını birleştirip x boyunca sayısal integrasyon yapar; analitik kesin alan değildir. Hata kestirimleri sonuç JSON’unda saklanır; formal üst sınır sayılmaz.')
para('Özellikle düzenli yerleşimlerde 1 m ızgaranın konumu disk sınırlarıyla sistematik biçimde çakışabilir. Yaklaşık kare düzende 1 m sonuç %95,12, integral sonucu yaklaşık %95,56’dır; fark yaklaşık 0,44 yüzde puandır. Bu nedenle yüzde değerleri kesin alanlar olarak yorumlanmamalıdır. Bu dört örnekte integral kontrolü ana sıralamayı değiştirmemektedir.','Small')
sub('Yaklaşık kare neden önde?')
para('Bu koordinatlar kare alanı üst ve alt sınırlara kadar daha dengeli kullanıyor. Üçgen kafesin yatay açıklığı 93,75 m, düşey açıklığı yaklaşık 64,952 m’dir; merkezlenince üst ve altta yaklaşık 17,524 m merkez boşluğu oluşur. Bu, tüm üçgen kafeslerin zayıf olduğu anlamına gelmez: seçilen sonlu yamanın sınır etkisidir.')
para('Vogel noktaları 50 m yarıçaplı doğal diskte bulunduğu için kare köşelerinin algılanması sınırlanabilir. Aynı kare içinde kalmak ile merkezlerin kareyi aynı şekilde kullanması farklı koşullardır. Sonuçların geometrik nedeni raporlanmalı; daha iyi sonuç için yöntem sessizce değiştirilmemelidir.')
table([['Yerleşim','En yakın komşu min.','Ortalama','Maks.'],*[[r['name'],f"{r['nearest_min_m']:.4f} m",f"{r['nearest_mean_m']:.4f} m",f"{r['nearest_max_m']:.4f} m"] for r in RESULTS[:4]]],[175,110,95,95],True)
sub('İletişim menzili duyarlılığı: ayrı deney')
table([['rc (m)','Rastgele 42','Yaklaşık kare','Üçgen','Vogel'],*[[rc,*[f"{DATA['layouts'][k]['states'][str(rc)]['reachable']}/50" for k in ['random42','square','triangular','vogel']]] for rc in [16,20,24,28,35]]],[60,110,110,95,100],True)
para('Tablo 5. Yalnız iletişim menzili değişir; koordinatlar, algılama yarıçapı ve sink sabittir. Ana karşılaştırma rc=28 m’dir. Simülasyondaki 0–50 m taraması öğretici ek deneydir; ana deneyin yerine geçmez. Rastgele stratejinin genel başarısı için önceden belirlenmiş çoklu seed karşılaştırması sonraki çalışmadır.')

page();title('5. Gönderilen makalenin değerlendirmesi')
sub('Huang ve diğerleri, 2014')
para('Optimization of overlap uniformness for ptychography. Xiaojing Huang, Hanfei Yan, Ross Harder, Yeukuang Hwu, Ian K. Robinson, Yong S. Chu. Optics Express 22(10), 12634–12644. DOI: 10.1364/OE.22.012634. Kullanıcının F: sürücüsündeki 11 sayfalık PDF’nin tamamı incelendi.')
para('<b>Araştırma sorusu:</b> Optik ptychography ölçümlerinde tarama noktalarının örtüşme düzeni, yeniden oluşturulan görüntünün kalitesini nasıl etkiler? Bu problem kablosuz sensörlerin haberleşmesi değildir. Ölçülen başlıca çıktılar görüntü hatası R ve yeniden oluşturma SNR değerleridir.')
para('<b>Geometri (PDF s.3–4):</b> Vogel’in r=c√n, θ=nα formu ve yaklaşık 137,508° altın açısı açıklanır. Karekök ölçekleme, disk alanının nokta sayısıyla orantılı büyümesini sağlar. Makaledeki klasik formdan burada kullanılan yarım indeksli varyanta geçiş bu projenin açık deney tercihidir.')
para('<b>Sayısal deneyler (s.4–8):</b> Mesh, eşmerkezli ve Fermat taramaları değerlendirilir. İdeal veri koşulunda mesh kaynaklı periyodik görüntü kusurları görülür; eşmerkezli ile Fermat arasında genlik görüntüsü kalitesi benzerdir. Gürültü, konum hatası ve veri kırpma içeren deneyde Fermat lehine daha belirgin farklar raporlanır. Aynı tekrarlar bizim sensör ağı deneyimizde yeniden üretilmedi.')
para('<b>Gerçek ölçümler (s.8–9):</b> İki tarama ailesi, yüksek ve düşük örtüşmede, her biri 323 konumla sınanır. Yüksek örtüşmede fark daha küçük; düşük örtüşmede Fermat yeniden oluşturması daha güçlüdür. Görüntü SNR’sindeki bu iyileşme kablosuz ağ paket teslimi veya etkin kapsama iyileşmesi olarak okunamaz.')
para('<b>Tartışma (s.9–11):</b> Üçgen/altıgen kafes ve gürültü eklenmiş ızgara da tartışılır. Hareket mesafesini azaltan ziyaret sırası ayrı optimizasyon problemidir. Bir nokta dizisinin spiral üretim sırası, bizim iletişim grafımızın kenarlarını tanımlamaz; kenarlar yalnız uzaklık kuralıyla kurulur.')
sub('Bu projeye aktarılabilecekler')
para('Altın açılı koordinat üretimi için kaynak; periyodik düzen ile düşük simetrili düzeni karşılaştırma motivasyonu; örtüşmenin dağılımını ileride ayrıca ölçme fikri. Üstünlük, kendi kare alanımız ve kendi ağ ölçütlerimizle sınanmalıdır. Makale, 50 düğümlü bu WSN için en iyi yerleşimi veya sink bağlılığını kanıtlamaz.')
para('Kaynak: <link href="https://doi.org/10.1364/OE.22.012634" color="#176b60">doi.org/10.1364/OE.22.012634</link>; kurumsal kayıt: <link href="https://discovery.ucl.ac.uk/id/eprint/1433922/" color="#176b60">UCL Discovery</link>.','Small')

page();title('6. Caldin 2026: kaynak durumu ve sınırları')
para('Danışmanın belirttiği “Golden Angle and Fibonacci Spirals Link Sunflower Packing to Hexagonal Order” başlığının birebir tam metni bu çalışmada doğrulanamadı. Bunun yerine aynı yazarın 2026 tarihli, yakın konulu bir birincil kaydına ulaşıldı. İki eser aynı kabul edilmedi.')
para('<b>İncelenen yakın kayıt:</b> Andrew Stewart Caldin, Golden Angle and Fibonacci Spirals Optimize Sunflower Seed Packing Density — E8 Intelligence Research. Zenodo DOI: 10.5281/zenodo.21617533. Zenodo API’sindeki kayıt tarihi 27 Temmuz 2026; eklenen metnin üst bilgisi 22 Temmuz 2026. Kayıt türü preprint. Ek, 3904 baytlık kısa bir TXT dosyasıdır; bir dergi makalesi PDF’si değildir.')
para('Metadata ve ek metin doğrudan Zenodo API üzerinden alındı ve kaynaklar klasöründe saklandı. Metin altın oran, altın açı, Fibonacci sayıları ve genel paketleme iddiaları içeriyor; ardından E8 platformunun dört aşamalı işlem hattını tarif ediyor.')
sub('Neyi doğruluyor, neyi doğrulamıyor?')
para('Altın açı formülü standart Vogel geometrisiyle uyumludur. Ancak ekte sonlu kare alanda 50 nokta için optimize edilmiş koordinat seti, WSN iletişim modeli, BFS deneyi, ölçülmüş kapsama tablosu veya yeniden üretilebilir karşılaştırma kodu bulunmuyor. Küresel optimumluk ve evrensel paketleme iddiaları bu metinde ayrıntılı bir ispatla desteklenmiyor.')
para('Sabit altın açılı sonlu nokta kümesi, yalnız bu açı kullanıldığı için tam beş katlı dönme simetrisine sahip sayılmaz. Metindeki simetri ve kuazikristal benzetmeleri WSN başarısına ilişkin kanıt yerine kullanılmadı. Kaynakçada Vogel makalesinin tam künyesi de verilmemiş. Zenodo’da barındırılma tek başına hakem değerlendirmesi kanıtı değildir.')
para('<b>Proje kararı:</b> Yakın kayıt motivasyon olarak not edildi; yöntem üstünlüğünün dayanağı yapılmadı. Danışmanın kastettiği tam eser daha sonra gelirse ayrıca değerlendirilecek. Bu kaynak belirsizliği dört yerleşimin hesaplanmasını engellemiyor.')
para('Birincil kayıt: <link href="https://zenodo.org/records/21617533" color="#176b60">zenodo.org/records/21617533</link><br/>API: <link href="https://zenodo.org/api/records/21617533" color="#176b60">zenodo.org/api/records/21617533</link>. Erişim: 10 Kasım 2026.','Small')
sub('Kaynak hiyerarşisi')
para('Vogel modeli: Huang ve diğerlerinin s.3–4’teki formülü ve orada verilen Vogel 1979 atfı. Bizim sonuçlar: teslim edilen Python kodu ve ham koordinatlar. Caldin’in yakın metni: ayrı, sınırlı içerikli ön baskı. Bu kaynakların kanıt düzeyleri birbirine karıştırılmadı.')

page();title('7. Doğrulama ve kullanım')
para('Önceki analiz.py dosyası onceki_analiz.py adıyla değiştirilmeden korundu. Yeni çekirdek onun graph, bfs, components, coverage_mask ve union_area işlevlerini çağırır. Eklenen yerleşim üreticileri ve sonuç dışa aktarımı ayrı dosyalardadır.')
para('Altı yeni otomatik test grubu geçti. Bunlar 50 nokta/sınır/benzersizlik, kare satır sayıları, gerçek üçgen kafes koordinatları, Vogel yarıçap-açı sözleşmesi, eski iki örneğin regresyonu ve bütün dışa aktarılan durumların bağımsız kontrolünü içerir. Son testte 5 yerleşim × 51 menzil = 255 durum NetworkX ile karşılaştırıldı; hücre maskeleri sensör diskleri üzerinden ayrıca hesaplandı. BFS ebeveyn kenarları ve menzil arttıkça erişimin azalmaması kontrol edildi.')
para('Mevcut 12 test de önceki incelemede geçmişti. Bu teslimin ana dört yerleşimi ek olarak ince grid ve sayısal integralle kontrol edildi. Tam hassasiyetli koordinatlar CSV/JSON dosyalarında; rapor ekinde okunabilirlik için altı basamakla gösterilir.')
sub('Etkileşimli simülasyonda ne gösteriliyor?')
para('Çalışmanın sonuçlarını anlaşılır kılmak için etkileşimli bir simülasyon hazırlanmıştır. Tarayıcı Python’un ürettiği koordinat, graf, BFS ve kapsama verilerini okur; başka bir rastgele üreteçle yeni konumlar üretmez. Dört yöntem arasında geçiş, iletişim menzili duyarlılığı, BFS katman animasyonu, sensör yolu seçimi, koordinat indirme ve seed 14 örneği sunulur. Tüm sayısal sonuçlar tamamlanmış BFS’ye aittir; animasyon yalnız aramanın katmanlarını açıklar.')
para('Ana karşılaştırmaya dön düğmesi rc=28 m ve seed 42 koşulunu geri getirir. Algılama yarıçapı 12 m, alan 100 × 100 m, sensör sayısı 50 ve sink konumu bütün menzil senaryolarında sabittir. rc=0…50 m durumları 1 m aralıkla önceden hesaplanmıştır. Bu uygulama zamanlı radyo paket simülatörü değildir.')
sub('Yeniden üretim')
para('Windows: py -3.12 -m venv .venv<br/>.venv\\Scripts\\python.exe -m pip install -r requirements.txt<br/>.venv\\Scripts\\python.exe kod\\uret.py<br/>.venv\\Scripts\\python.exe -m unittest discover -s kod -v<br/>.venv\\Scripts\\python.exe kod\\rapor_uret.py<br/>.venv\\Scripts\\python.exe kod\\simulasyon_paketle.py','Small')
para('Simülasyon: simulasyon.html dosyasını çift tıklayarak aç. Ağ bağlantısı, kurulum veya sunucu gerekmez. Gerekiyorsa aynı klasörde python -m http.server 8765 komutuyla yerel sunucudan da açılabilir.')
sub('Sonraki bilimsel adım')
para('Önce danışmanla v1 koordinat kurallarını sabitlemek; sonra önceden belirlenmiş çoklu seed, yerleşim fazı ve sınır payı duyarlılığı deneyi yapmak. Arıza, engel, enerji ve gerçek trafik ayrı araştırma aşamalarıdır. Bu rapor tekil başlangıç karşılaştırması ve koordinat teslimidir.')

page();title('8. Sonuç ve değerlendirme')
para('Danışmanın istediği dört strateji için 50’şer sensör koordinatı oluşturulmuş; alan, algılama yarıçapı, iletişim yarıçapı ve sink konumu sabit tutularak mevcut graf, BFS ve kapsama kodları uygulanmıştır. Algoritmalar, tam hassasiyetli ham veriler, kimlikli yerleşim görselleri ve karşılaştırmalı sonuçlar birlikte hazırlanmıştır.')
para('Ana koşullarda dört stratejinin de 50 sensörü sink’e erişmektedir. Bu nedenle geometrik ve etkin kapsama eşittir. 1 m örneklemede yaklaşık kare düzen %95,12 ile en yüksek, üçgen kafes %82,56 ile en düşük kapsama vermiştir. Vogel %88,98, rastgele seed 42 ise %87,55 değerindedir. Bu bulgular seçilen v1 koordinatlarının karşılaştırmasıdır; evrensel bir yöntem sıralaması veya optimumluk ispatı değildir.')
sub('Bağlılık kaybının görünür olduğu kontrol örneği')
figure('random14.png',475)
para('Şekil 3. Aynı fiziksel koşullarda seed 14: 42/50 sensör erişimi, %81,35 geometrik kapsama ve %68,54 etkin kapsama. Turuncu bölge algılanmakta, fakat erişen sensörlerle kapsanmamaktadır. Fark 12,81 yüzde puandır.','Small')
para('Bu örnek, algılanan alanın büyüklüğü ile merkeze aktarılabilir kapsamanın birlikte değerlendirilmesi gerektiğini gösterir. Etkileşimli gösterim aynı hesapları kullanarak bu ayrımı ve BFS’nin çok atlamalı erişim mantığını görünür kılar.')
para('Sonraki aşamada yerleşim parametreleri danışmanla kesinleştirilmeli; rastgele yerleşim çoklu seed ile, düzenli yöntemler ise önceden belirlenen sınır/faz duyarlılığıyla değerlendirilmelidir. Kaynak incelemesindeki optik bulgular ve Caldin’in yakın başlıklı ön baskısı, bu ağda yöntem üstünlüğü kanıtı olarak kullanılmamıştır.')

for r in RESULTS[:4]:
    page();title('Koordinat eki · '+r['name'])
    para('Kimlikler 1–50 sensör; 51 sink=(50,50). Birim metre. Bu tablo altı ondalık basamak gösterir; hesap girdisi CSV/JSON dosyalarındaki tam hassasiyettir.','Small')
    points=DATA['layouts'][r['key']]['points']
    rows=[['ID','x (m)','y (m)','ID','x (m)','y (m)']]
    for i in range(25):
        j=i+25;rows.append([i+1,f'{points[i][0]:.6f}',f'{points[i][1]:.6f}',j+1,f'{points[j][0]:.6f}',f'{points[j][1]:.6f}'])
    table(rows,[35,100,100,35,100,105],True)
    lo,hi=r['bbox'];para(f"Merkezlerin sınır kutusu: x=[{lo[0]:.6f}, {hi[0]:.6f}], y=[{lo[1]:.6f}, {hi[1]:.6f}] m. Alan sınırı her yöntem için [0,100] × [0,100] olarak kalır.")

def footer(canvas,doc):
    canvas.setStrokeColor(colors.HexColor('#d8e4df'));canvas.line(40,39,555,39)
    canvas.setFont('Arial',7);canvas.setFillColor(colors.HexColor('#526a65'))
    canvas.drawString(40,27,'Sensör ağı / Dört yerleşim / 10 Kasım 2026');canvas.drawRightString(555,27,str(doc.page))

def main():
    doc=SimpleDocTemplate(str(OUT/'dort_yerlesim_raporu.pdf'),pagesize=A4,rightMargin=48,leftMargin=48,topMargin=42,bottomMargin=52,title='Dört Yerleşim Stratejisi - Sensör Ağı',author='Fatih Emre Yüce')
    doc.build(story,onFirstPage=footer,onLaterPages=footer)
    (OUT/'dort_yerlesim_raporu.md').write_text('\n\n'.join(md),encoding='utf-8')
    print('Rapor PDF ve Markdown oluşturuldu.')

if __name__=='__main__':main()
