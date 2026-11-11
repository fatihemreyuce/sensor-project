from pathlib import Path
import json
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet,ParagraphStyle
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer,Table,TableStyle,Image,PageBreak

ROOT=Path(__file__).resolve().parents[2]
D=json.loads((ROOT/'veri/ariza_v3/ozet.json').read_text(encoding='utf-8'));P=D['protocol'];N=D['methods']
OLD=json.loads((ROOT/'veri/deneyler.json').read_text(encoding='utf-8'))
for name,file in [('Arial','arial.ttf'),('Arial-Bold','arialbd.ttf')]:pdfmetrics.registerFont(TTFont(name,'C:/Windows/Fonts/'+file))
pdfmetrics.registerFontFamily('Arial',normal='Arial',bold='Arial-Bold',italic='Arial',boldItalic='Arial-Bold')
styles=getSampleStyleSheet()
for style in styles.byName.values():style.fontName='Arial'
styles['Normal'].fontSize=9.2;styles['Normal'].leading=13.3;styles['Normal'].spaceAfter=8
for name in ['Title','Heading1','Heading2']:styles[name].fontName='Arial-Bold';styles[name].textColor=colors.HexColor('#174c42')
styles['Title'].fontSize=25;styles['Title'].leading=30;styles['Title'].alignment=0
styles['Heading1'].fontSize=17.5;styles['Heading1'].leading=22;styles['Heading1'].spaceAfter=13
styles['Heading2'].fontSize=11.5;styles['Heading2'].leading=16
styles.add(ParagraphStyle('Small',fontName='Arial',fontSize=7.2,leading=10,spaceAfter=6))
styles.add(ParagraphStyle('Formula',fontName='Arial',fontSize=10,leading=16,spaceBefore=5,spaceAfter=12,backColor=colors.HexColor('#edf4f0'),borderPadding=7))
story=[];md=[]
LABELS={'C_area_pct':'C_area (%)','R_sink_pct':'R_sink (%)','R_alive_pct':'R_alive (%)','C_eff_pct':'C_eff (%)','component_count':'Bileşen','articulation_count':'AP (sink dahil)'}
def f(v,n=2):return '—' if v is None else f'{v:.{n}f}'.replace('.',',')
def ci(v):return '—' if v is None else f(v[0])+' – '+f(v[1])
def pv(v):return '&lt;0,0001' if v<.0001 else f(v,4)
def para(text,style='Normal'):
    story.append(Paragraph(text,styles[style]));md.append(text.replace('<b>','**').replace('</b>','**').replace('<br/>','\n'))
def title(t):para(t,'Heading1');md[-1]='# '+md[-1]
def sub(t):para(t,'Heading2');md[-1]='## '+md[-1]
def page():story.append(PageBreak());md.append('\n---\n')
def table(rows,widths=None):
    cells=[[Paragraph(str(v),styles['Small']) for v in row] for row in rows]
    tab=Table(cells,colWidths=widths,repeatRows=1,hAlign='LEFT')
    tab.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#dcebe3')),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,colors.HexColor('#f3f6f3')]),('VALIGN',(0,0),(-1,-1),'TOP'),('TOPPADDING',(0,0),(-1,-1),4),('BOTTOMPADDING',(0,0),(-1,-1),4),('LEFTPADDING',(0,0),(-1,-1),5),('RIGHTPADDING',(0,0),(-1,-1),5)]))
    story.extend([tab,Spacer(1,10)]);md.append('| '+' | '.join(map(str,rows[0]))+' |');md.append('| '+' | '.join('---' for _ in rows[0])+' |');md.extend('| '+' | '.join(map(str,row))+' |' for row in rows[1:])
def figure(name,width=475):
    from PIL import Image as PI
    p=ROOT/'gorseller/ariza_v3'/name
    with PI.open(p) as im:w,h=im.size
    story.extend([Image(str(p),width=width,height=width*h/w),Spacer(1,9)]);md.append(f'![{name}](../gorseller/ariza_v3/{name})')
def test_table(metric):
    rows=[['A − B','Fark (puan)','%95 bootstrap GA','Aile-%95 t GA','Hedges g_z','g_z %95 GA','Holm p']]
    for r in D['comparisons']:
        if r['metric']==metric:rows.append([N[r['method_a']]+' − '+N[r['method_b']],f(r['mean_difference_pp']),ci(r['ci95_bootstrap']),ci(r['ci95_familywise_t']),f(r['hedges_gz']),ci(r['hedges_gz_ci95']),pv(r['p_holm'])])
    table(rows,[100,40,75,75,40,90,55])

para('Yerleşim Stratejilerinin<br/>İstatistiksel Karşılaştırması<br/>ve Sensör Arızaları','Title')
para('Korunan 400 temel yerleşim • 32.000 yeni arıza deneyi','Heading2')
para('Fatih Emre Yüce • 11 Kasım 2026 • Danışman geri bildirimi sonrası sürüm v3','Small')
para('Bu rapor mevcut dört yerleşim yöntemini ve her yöntemin 100 seedli konfigürasyonunu korur. Temel karşılaştırma rc=28 m’de tamamlanmış; yöntem farkları test, etki büyüklüğü ve güven aralıklarıyla değerlendirilmiştir. Ardından bağımsız sensör arızaları ve dairesel bölgesel arızalar eklenmiştir. Sink bütün deneylerde çalışır kalmıştır.')
table([['Korunan koşul','Değer'],['Alan / sensör / sink','100 × 100 m / 50 sensör / (50,50) m'],['Algılama / temel iletişim','rs=12 m / rc=28 m'],['Rastgele arıza','p={0,05;0,10;0,20}; 100 seed × 10 tekrar / yöntem / p'],['Bölgesel arıza','Rf={15;25} m; 25 merkez / yarıçap / temel yerleşim'],['Belirsizlik','100 temel yerleşim kümesiyle 10.000 bootstrap yeniden örneği']],[145,330])
sub('Başlıca bulgular')
para('Korunan rc=28 m sonuçlarında rastgele yerleşimlerin 93/100’ü, diğer üç yöntemin 100/100’ü tam sink erişimi göstermektedir. Altı yöntem çifti ve iki kapsama ölçütündeki 12 karşılaştırma, Holm düzeltmesinden sonra anlamlıdır. Bulgular mevcut üretim kurallarına koşulludur; yöntemlerin bütün olası koşullardaki sıralaması olarak yorumlanmaz.')
table([['Yöntem','Referans C_eff (%)','p=0,20 C_eff (%)','Rf=25 m C_eff (%)'],*[[N[m],f(D['baseline_summary'][m]['C_eff_pct']['mean']),f(D['failure_summary']['random'][m]['2']['C_eff_pct']['mean']),f(D['failure_summary']['regional'][m]['1']['C_eff_pct']['mean'])] for m in N]],[115,120,120,120])
para('Tablo 1. Arızalı değerler arıza sonrası mutlak kapsama yüzdeleridir; yüzde kayıp değildir. Bölgesel değerler verilen 25 hasar merkezinin ortalamasıdır.','Small')

page();title('1. Korunan referans ve deney sözleşmesi')
para('Önceki aktif çalışma arsiv/v2_1_referans_2026-11-11/ altında dosya özetleriyle saklandı. Mevcut veri/deneyler.json dosyası yeniden üretilmedi veya değiştirilmedi. Her yöntemin seed 0–99 arasındaki 100 kaydı seçilerek veri/ariza_v3/referans.json içinde koordinatları, seedleri ve dokuz menzil sonucu ile donduruldu.')
para('Rastgele yerleşimde seed sensör koordinatlarını belirler. Yaklaşık kare, üçgen ve Vogel’de seed, v1 temel geometrisinin yönelim ve öteleme fazını seçer. Bu ayrım önceki protokolle aynıdır. Yeni sensör konumları üretilmedi, başarısız seedler elenmedi ve sensör kimlikleri değiştirilmedi.')
table([['Deney ailesi','Yöntem sayısı','Temel yerleşim','Koşul / tekrar','Toplam'],['Arızasız temel','4','100 / yöntem','rc=28 m','400'],['Rastgele arıza','4','100 / yöntem','3 p × 10 tekrar','12.000'],['Bölgesel arıza','4','100 / yöntem','2 Rf × 25 merkez','20.000']],[105,65,100,115,90])
para('Dokuz iletişim menzili {8,12,16,20,24,28,32,35,40} m korunmuştur; bu tarama ayrı bir duyarlılık analizidir. Arıza deneyleri yalnız önceden belirlenen rc=28 m’de yapılır. Sonuçlara bakılarak temel menzil değiştirilmemiştir.')
para('Kapsama, kare içine kırpılmış algılama disklerinin birleşimidir. Örtüşmeler bir kez sayılır. Yeni ve referans sonuçlar ortak 0,5 m hücre merkezi ızgarasında karşılaştırılır. Harita 1 m hücrelerle çizilir; gösterim çözünürlüğü ana hesapla karıştırılmamalıdır.')
sub('Dondurulan kaynak dosyasının SHA-256 özeti')
h=D['source_sha256'];para(h[:32]+'<br/>'+h[32:],'Formula')
para('Yeni protokol ayarlar/ariza_v3.json dosyasında, arıza sonuçları hesaplanmadan önce kaydedilmiştir. Kayıt yereldir; dış bir bilimsel ön kayıt platformuna başvurulduğu iddia edilmez.')

page();title('2. Ölçütlerin açık tanımları')
table([['Ölçüt','Tanım ve payda'],['C_area','Çalışan sensörlerin kare içinde kapsadığı birleşim alanı / 10.000 m².'],['R_sink','Sink’e erişen çalışan sensör sayısı / başlangıçtaki 50 sensör.'],['R_alive','Sink’e erişen çalışan sensör sayısı / çalışan sensör sayısı. Hiç çalışan sensör yoksa null.'],['C_eff','Yalnız sink’e erişen çalışan sensörlerin kare içindeki birleşim alanı / 10.000 m².'],['Kenar sayısı','Çalışan sensörler ve sink arasındaki yönsüz bağlantı sayısı; her kenar bir kez.'],['Bağlı bileşen','Yalnız çalışan düğümlerin grafındaki bileşen sayısı; izole sink bir bileşendir. Arızalı düğüm bileşen sayılmaz.'],['Articulation point (AP)','Grafından çıkarılması bileşen sayısını artıran düğüm. Genel AP sayısı sink’i de içerir; sensör-only sayı ve sink bayrağı ayrıca saklanır.'],['Sink’e kritik sensör','Sink bileşenindeki articulation sensör; çıkarılırsa en az bir başka erişen sensör sink’ten kopar. Sink bu sensör listesine katılmaz.'],['Ortalama minimum hop','Erişebilen çalışan sensörlerin BFS atlama ortalaması. Sink ve erişilemeyenler hariç; erişen sensör yoksa null.']],[115,360])
para('Alan ve erişim oranları yüzde olarak raporlanır. Farkların birimi yüzde puandır. Örnek: 40 çalışan sensörün tamamı erişirse R_sink=%80, R_alive=%100 olur. Çalışanların erişimi korunurken başlangıç sensör bütçesine göre hizmet azalabilir.')
para('Articulation point sayısı, şu anda kopuk sensör sayısıyla aynı değildir. Sink’ten kopuk başka bir bileşendeki AP, sink erişimini etkilemeyebilir. Bu nedenle AP kimlikleri ve sink’e kritik sensör kimlikleri ayrı tutulur. Sink’in AP olarak işaretlenmesi bir topolojik sınıflamadır; bu sürümde sink arızası uygulanmaz.')

page();title('3. Temel graf ölçütlerinin özeti · rc=28 m')
rows=[['Yöntem','Kenar ort. ± SS','Bileşen ort. ± SS','Tam sink erişimi','Ort. minimum hop ± SS']]
for m in N:
    s=D['baseline_summary'][m];rows.append([N[m],f(s['edge_count']['mean'])+' ± '+f(s['edge_count']['std']),f(s['component_count']['mean'])+' ± '+f(s['component_count']['std']),str(round(s['fully_connected_alive']['mean']*100))+'/100',f(s['mean_hops']['mean'])+' ± '+f(s['mean_hops']['std'])])
table(rows,[95,100,95,85,100])
para('Tablo 3. Her satır 100 temel yerleşimin özetidir. Hop değeri önce her yerleşimin erişebilen sensörleri üzerinde, sonra 100 yerleşim üzerinde ortalanır. Böylece çok sensörü erişen bir yerleşime sessizce daha fazla ağırlık verilmez. SS, yerleşimler arasındaki standart sapmadır.')
rows=[['Yöntem','Kenar min–maks.','Bileşen min–maks.','Hop min–maks.','AP ort.']]
for m in N:
    s=D['baseline_summary'][m];rows.append([N[m],f(s['edge_count']['min'],0)+'–'+f(s['edge_count']['max'],0),f(s['component_count']['min'],0)+'–'+f(s['component_count']['max'],0),f(s['mean_hops']['min'])+'–'+f(s['mean_hops']['max']),f(s['articulation_count']['mean'])])
table(rows,[95,100,95,100,85])
sub('Yorum sınırı')
para('Daha fazla kenar tek başına daha yüksek kapsama veya enerji verimliliği kanıtı değildir. Bir bileşenli graf yol varlığını gösterir; tek sensör arızasına dayanıklılık anlamına gelmez. Minimum hop fiziksel gecikme değildir. Mevcut modelde parazit, kuyruk, radyo paket kaybı ve enerji hesaplanmaz.')
para('Kenar, bileşen, tam erişim ve hop için bütün özetler veri/ariza_v3/graf_ozeti.csv içinde; bu ölçütlerin temel kayıtları tum_deneyler.json.gz dosyasının baseline bölümünde saklanır.')

page();title('4. Yöntemler arası istatistiksel yaklaşım')
para('Birincil çıkarım, rc=28 m’deki 100 seed bloğu üzerinden yapılır. Aynı seed indeksleri yöntemler arasında korunur. Düzenli yöntemlerin faz ve açı üreteçleri ortak seed akışlarını kullandığından kovaryans göz ardı edilmez. Rastgele koordinat üretiminin anlamı farklıdır; eşleşme aynı fiziksel yerleşim veya aynı hasar noktası demek değildir.')
para('Her yöntem çifti için d_s=C_A,s−C_B,s farkları oluşturulur. İki yönlü eşlenmiş t-testi H0:E[d_s]=0 hipotezini değerlendirir [K1]. Seed bloklarının bağımsız ve sonlu varyanslı farklar üretmesi varsayılır. n=100 için ortalama üzerinde yaklaşık çıkarım yapılır; farkların tam normal dağıldığı kanıtlanmış değildir.')
para('Altı yöntem çifti × iki sonuç ölçütü = 12 test tek aile kabul edilir. Holm step-down düzeltmesiyle aile düzeyinde α=0,05 kontrol edilir [K2]. Sonuç görüldükten sonra test ailesi veya temel rc değiştirilmez.')
sub('Etki büyüklüğü ve fark aralıkları')
para('Ham etki = d̄ (yüzde puan); Cohen d_z = d̄ / s_d; Hedges g_z = J(99)·d_z.','Formula')
para('J, gamma fonksiyonlu küçük örnek düzeltmesidir. d_z/g_z, eşlenmiş farkın standart sapmasını kullanır; seed eşleşmesine bağlıdır. Ham yüzde puan farkı pratik yorumun merkezindedir. Etiket eşiklerinden otomatik “küçük/büyük etki” sonucu çıkarılmaz.')
para('10.000 paired seed-bootstrap örneğiyle ham farkın ve standartlaştırılmış etkinin noktasal %95 percentile aralıkları elde edilir [K3]. Bütün yöntemlerde aynı seed indeksleri birlikte yeniden örneklenir. Ayrıca 12 karşılaştırma için Bonferroni t aralıkları verilir: her tekil aralığın düzeyi 1−0,05/12, aile kapsaması yaklaşık en az %95’tir. Bunlar noktasal bootstrap aralıklarıyla aynı şey değildir.')
sub('Geometrik kapsama karşılaştırmaları')
test_table('C_area_pct')
para('Tablo 5. Fark A−B’dir. GA=güven aralığı; “Aile-%95” sütunu eşzamanlı aile t aralığıdır. Ham p, t, df, Cohen d_z ve bütün aralıklar yontem_karsilastirmalari.csv dosyasındadır.','Small')

page();title('5. Etkin kapsama farkları ve yorum')
test_table('C_eff_pct')
figure('yontem_farklari.png',475)
para('Şekil 1. Sıfır çizgisi fark yokluğu; noktalar ortalama yüzde puan farkı; çubuklar noktasal %95 paired-bootstrap GA. Grafikteki aralıklar çoklu karşılaştırmaya göre ayarlı değildir; p-değerleri Holm ile düzeltilmiştir.','Small')
para('Bu örnekleme modeli altında 12 karşılaştırmanın tamamı Holm düzeltmesinden sonra anlamlıdır. Ancak anlamlılık farkın büyüklüğü değildir: kare−Vogel farkı yaklaşık −0,84 yüzde puandır; üçgen−Vogel farkı yaklaşık −8,27 puandır. İki sonuç aynı p-eşiği altında olsa da pratik büyüklükleri farklıdır.')
para('Temel sonuçlar seçilen sonlu yamalara, doğal Vogel diskine ve faz/yönelim dağılımına aittir. Bu testler bütün olası kare, üçgen veya Vogel yerleşimlerinin evrensel sıralamasını kanıtlamaz.')

page();title('6. Bağımsız rastgele sensör arızası')
para('Her sensör bağımsız Bernoulli(p) ile arızalanır; p={0,05;0,10;0,20}. Her yöntem ve p için 100 temel yerleşim × 10 bağımsız tekrar = 1000 deney vardır. Toplam 12.000 koşu yapılmıştır. Arızalı sensör sayısı sabitlenmemiştir: X~Binom(50,p).')
table([['p','E[X]','Teorik SS(X)','Deney / yöntem'],*[[f(p),f(50*p),f((50*p*(1-p))**.5),1000] for p in P['random_failure_probabilities']]],[70,110,140,155])
para('Her (yöntem, temel seed, tekrar) için ayrı PCG64 akışından 50 uniform değer üretilir. Aynı akış p düzeylerinde eşiklenir. Böylece her p’de doğru Bernoulli/Binom marjinali ve o p içindeki bağımsız 10 tekrar korunur; p düzeyleri kasıtlı olarak eşlenmiş ve hasar kümeleri iç içedir. Yöntemler ve tekrarlar ayrı akışlar kullanır.')
para('Bu eşleme, p arttıkça C_area, R_sink ve C_eff’in aynı koşuda artmaması kontrolünü sağlar. R_alive bir oran olduğundan zorunlu monotonluk taşımaz; bileşen ve AP sayısı da hasarla her adımda artmak zorunda değildir.')
figure('binom_dogrulama.png',475)
para('Şekil 2. Arızalı sensör sayılarının gözlenen dağılımları ve teorik Binom(50,p) eğrileri. Bu grafik ampirik bir uyum kontrolüdür; yalnız grafiğe bakılarak kesin dağılım ispatı yapılmaz. Üretim mekanizması bağımsız uniform eşiklemeyle tanımlıdır.','Small')

page();title('7. Rastgele arıza: kapsama ve erişim eğrileri')
figure('rastgele_ariza_egri.png',475)
para('Şekil 3. Noktalar 1000 deneyin ortalaması; bantlar 100 temel yerleşimin bütün 10 tekrarıyla birlikte yeniden örneklendiği %95 küme bootstrap GA. p=0, arızasız 100 referansın özetidir; yeni bir 1000 deneme grubu değildir.','Small')
para('R_sink başlangıçtaki 50 sensöre göre azalır. R_alive ise yalnız çalışanlar arasındaki yol varlığını ölçer. Düzenli yöntemlerde bu aşamada çalışan sensörler çoğunlukla sink’e bağlı kalırken, sensör kaybı nedeniyle toplam algılanan alan yine de azalır. R_alive=%100, arıza olmadığı veya alanın tam kapsandığı anlamına gelmez.')
para('Rastgele yerleşimde arızalar kapsama disklerini azaltmanın yanında röle yollarını da kesebilir; bu nedenle C_eff, C_area’dan daha fazla kayıp gösterebilir. Bu topolojik etkinin fiziksel paket kaybıyla aynı olduğu ileri sürülmez.')

page();title('7.1 Rastgele arıza: sayısal sonuçlar')
rows=[['Yöntem / p','C_area ort. ± SS','C_eff ort. ± SS','C_eff min–maks.','C_eff %95 küme GA']]
for m in N:
    for i,p in enumerate(P['random_failure_probabilities']):
        s=D['failure_summary']['random'][m][str(i)];a=s['C_area_pct'];e=s['C_eff_pct'];rows.append([N[m]+' / '+f(p),f(a['mean'])+' ± '+f(a['std']),f(e['mean'])+' ± '+f(e['std']),f(e['min'])+'–'+f(e['max']),ci(e['ci95'])])
table(rows,[105,95,95,85,95])
rows=[['Yöntem','p=0,05: R_sink / R_alive','p=0,10: R_sink / R_alive','p=0,20: R_sink / R_alive']]
for m in N:rows.append([N[m],*[f(s['R_sink_pct']['mean'])+' / '+f(s['R_alive_pct']['mean']) for s in D['failure_summary']['random'][m].values()]])
table(rows,[100,125,125,125])
para('Tablo 8. Alan ve erişim değerleri yüzdedir; SS yüzde puandır. SS, 1000 gözlemin betimsel yayılımıdır. Güven aralığı ise 100 temel yerleşimi küme olarak kullanır; SS/√1000 gibi bağımsızlık varsayan bir hesap yapılmadı. Bütün altı ana ölçütün ortalama, SS, min–maks. ve GA değerleri Ek A’da ve CSV’de verilir.','Small')

page();title('8. Bölgesel arıza modeli')
para('Hasar bölgesi merkez z ve yarıçap Rf ile tanımlanan dairedir. Rf={15,25} m ve Z={25;37,5;50;62,5;75}² kullanılır. Bu, beş x ve beş y değerinin Kartezyen çarpımıdır: her yarıçapta 25 merkez, toplam 50 sabit senaryo.')
para('Sensör arızası koşulu: (xᵢ−zₓ)²+(yᵢ−zᵧ)² ≤ Rf².','Formula')
para('Daire içindeki bütün sensörler graf ve algılama hesabından çıkarılır. Daire alanın dışına taşsa bile sensör seçimi aynı geometrik kuralla yapılır. Sink hasar dairesi içinde olsa dahi çalışır kalır. Arızalanan sensörlerin kimlikleri ve sayıları her koşuda kayıtlıdır.')
para('Her yöntemin 100 temel konfigürasyonu üzerinde 50 senaryo uygulanmıştır: 4 × 100 × 50 = 20.000 deney. Bir yarıçapın yöntem ortalaması 100 yerleşim × 25 sabit merkez = 2500 gözlem üzerinden hesaplanır.')
table([['Yöntem / Rf','Ort. arızalı sayı','C_area ort.','R_sink ort.','R_alive ort.','C_eff ort.'],*[[N[m]+' / '+str(P['regional_radii_m'][i]),f(s['failed_count']['mean']),f(s['C_area_pct']['mean']),f(s['R_sink_pct']['mean']),f(s['R_alive_pct']['mean']),f(s['C_eff_pct']['mean'])] for m in N for i in range(2) for s in [D['failure_summary']['regional'][m][str(i)]]]],[105,75,75,75,75,70])
para('Tablo 9. Aynı daire dört yerleşimde farklı sayıda sensörü etkileyebilir. Bu fark hata değil, mekânsal yoğunluk farkının parçasıdır. “Aynı sayıda arızalı sensör” dayatılmamıştır.')
para('Bootstrap yalnız temel seedleri yeniden örnekler; her seedin 25 merkezi birlikte tutulur. Hasar merkezleri verilmiş sabit bir taramadır; sonuçlar bu merkez kümesine koşulludur. Merkezleri rastgele seçilmiş konumlarmış gibi yeniden örnekleyerek başka bir hedef dağılım tanımlanmadı.')

page();title('9. Bölgesel arıza: yarıçap etkisi')
figure('bolgesel_ariza_egri.png',475)
para('Şekil 4. Rf=0 noktası arızasız referanstır. Rf=15 ve 25 m değerleri 25 sabit merkezin ortalamasıdır. Bantlar 100 seed bloğu üzerinden %95 bootstrap aralıklarıdır.','Small')
para('Yarıçap büyüdükçe aynı merkez için hasar kümesi genişler; C_area, R_sink ve C_eff artamaz. Bu özellik bütün eşlenmiş bölgesel koşul çiftlerinde denetlendi. R_alive ve articulation point sayısı için aynı monotonluk kuralı geçerli değildir.')
para('Rf=25 m’de ortalama etkin kapsama rastgelede yaklaşık %69,54, karede %74,84, üçgende %68,38 ve Vogel’de %76,27’dir. Bunlar mevcut üretim ve hasar senaryosu dağılımının ortalamalarıdır; farklı merkez aralığı veya başka sink konumu için genellenmez.')

for radius in P['regional_radii_m']:
    page();title(f'9.{1 if radius==15 else 2} Hasar merkezi etkisi · Rf={radius} m')
    figure(f'bolgesel_harita_{radius}.png',470)
    para('Şekil. Her hücre belirtilen hasar merkezinde 100 temel seedin etkin kapsama ortalamasıdır. Renk ölçeği iki yarıçap ve dört yöntemde ortaktır. Merkezin yeri ile sensör yoğunluğu ve sink’e yakın rölelerin kaybı birlikte etkili olabilir.','Small')
    ri=P['regional_radii_m'].index(radius);rows=[['Yöntem','En düşük ort. C_eff merkezi','C_eff (%)','Merkezler arası ort. min–maks.']]
    for m in N:
        vals=[D['scenario_summaries'][m][f'{ri}:{i}']['C_eff_pct']['mean'] for i in range(25)];worst=min(range(25),key=lambda i:vals[i]);center=D['centers'][worst]
        rows.append([N[m],f'({f(center[0],1)}, {f(center[1],1)})',f(vals[worst]),f(min(vals))+'–'+f(max(vals))])
    table(rows,[100,155,70,150])
    para('Tablodaki en düşük merkez, tamamı değerlendirilen sabit taramanın sonradan yapılan betimsel özetidir; temel deney koşulu bu merkeze göre değiştirilmedi. Her merkezin güven aralığı ve diğer ölçütleri bolgesel_merkez_ozetleri.csv dosyasındadır.')

page();title('10. Bağlı bileşenler ve kritik düğümler')
rows=[['Yöntem / Rf','Bileşen ort. ± SS','AP ort. ± SS (sink dahil)','Sink’e kritik sensör ort.','AP min–maks.']]
for m in N:
    for i,radius in enumerate(P['regional_radii_m']):
        s=D['failure_summary']['regional'][m][str(i)];c=s['component_count'];a=s['articulation_count'];rows.append([N[m]+' / '+str(radius),f(c['mean'])+' ± '+f(c['std']),f(a['mean'])+' ± '+f(a['std']),f(s['sink_critical_sensor_count']['mean']),f(a['min'],0)+'–'+f(a['max'],0)])
table(rows,[105,95,105,95,75])
para('Tablo 12. AP, hasar sonrası çalışan grafın özelliğidir. AP sayısı artıp sonra azalabilir: kritik bir röle kaybolduğunda ağ zaten parçalanmış olabilir ve kalan graf daha az AP içerebilir. Bu nedenle AP sayısının azalması tek başına performans iyileşmesi olarak okunmaz.')
sub('Simülasyonda görülenler')
para('Arızalı sensörler gri çarpıyla yalnız eski konumlarında gösterilir; iletişim kenarları ve kapsama diskleri hesapta yoktur. Bölgesel hasar dairesi ayrıca çizilir. Altın halka, o anda sink’e kritik çalışan sensörü belirtir. AP sensör kimlikleri, sink’in AP bayrağı ve sink’e kritik sensör listesi kayıtlarda ayrıdır.')
para('BFS yalnız seçilen sensör için minimum atlamalı yollardan birini gösterir; bütün yolları çizmez. Arızalı sensörün yolu hesaplanmaz. Çalışan fakat kopuk sensör ile fiziksel olarak arızalı sensör ayrı durumlardır.')
sub('Sink bu aşamada arızalanmıyor')
para('Sink hasar dairesi içinde olsa da grafın çalışan düğümü olarak tutulur. Bütün sensörler arızalıysa graf yalnız sink’ten oluşur: bileşen sayısı 1, AP sayısı 0, C_area=C_eff=R_sink=0 ve R_alive=null olur. Bu uç durum ayrı testle kontrol edilmiştir.')

page();title('11. Menzil taraması: ayrı duyarlılık analizi')
rows=[['rc (m)',*N.values()]]
for rc in P['preserved_rc_sensitivity_m']:
    rows.append([rc,*[f"%{f(OLD['seeded_summaries'][m][str(rc)]['reachable_pct']['mean'])}<br/>{OLD['seeded_summaries'][m][str(rc)]['fully_connected_count']}/100 tam erişim" for m in N]])
table(rows,[50,105,105,105,110])
para('Tablo 13. Arızasız 100 seedli yerleşimlerin korunmuş menzil sonuçlarıdır. Üst değer ortalama sensör erişim yüzdesi, alt değer bütün 50 sensörü erişen yerleşim sayısıdır. Buradaki menzil taraması, arıza olasılığı ile çaprazlanmış yeni bir deney değildir.')
para('Temel yöntem testleri ve bütün arıza koşulları rc=28 m’de yürütüldü. Menzilde daha iyi görünen değer seçilip temel analiz yeniden tanımlanmadı. Bu ayrım, sonuç görüldükten sonra parametre seçimiyle oluşabilecek yanlılığı önler.')
para('Arayüzde referans modunda dokuz rc değeri seçilebilir. Rastgele veya bölgesel arıza moduna geçildiğinde rc=28 m sabitlenir; yalnız mevcut 100 seedli temel yerleşimler kullanılır. Eski faz/yönelim taramaları referans modunda korunur.')

page();title('12. Bootstrap: kümelenmeyi korumak')
para('Rastgele arızada aynı temel yerleşimin 10 tekrarının hepsi aynı koordinatlara dayanır. Bu nedenle 1000 satır bağımsız yerleşim değildir. Her bootstrap örneğinde 100 temel seed yerine koyarak seçilir ve seçilen seedin bütün tekrarları birlikte alınır [K4]. Aynı indeksler yöntemler ve koşullar arasında paylaşılır.')
para('Bölgesel arızada seçilen seedin bir yarıçaptaki 25 merkezinin tamamı birlikte tutulur. Merkezler sabit olduğundan yeniden örnekleme seed düzeyindedir. Her koşulun ortalaması için bootstrap dağılımının %2,5 ve %97,5 yüzdelikleri raporlanır; B=10.000, bootstrap seed=20261112.')
para('Betimsel SS, min ve maks. bütün geçerli deney değerlerinden hesaplanır. Ortalamanın güven aralığı, bu yayılımı 1000 veya 2500 bağımsız gözlem varsayarak bölmez. R_alive ve ortalama hop tanımsız olduğunda sıfıra çevrilmez; geçerli gözlem ve küme sayıları ayrıca saklanır.')
para('Bazı ölçütler bütün gözlemlerde aynı olabilir; örneğin AP sayısı 0 veya R_alive=%100. Böyle bir ampirik bootstrap dağılımı nokta aralığı verir. Bu aralık evrensel kesinlik veya gözlenmemiş bir olayın olasılığının sıfır olduğu anlamına gelmez. Küme bootstrap aralıkları grid hatasını ve gerçek radyo modelinin eksiklerini de kapsamaz.')
sub('Yeniden üretim kayıtları')
table([['Dosya','İçerik'],['referans.json','400 temel yerleşim ve önceki dokuz menzil sonucu; kaynak SHA-256.'],['rastgele_uniformlar.npy','4×100×10×50 uniform arıza çekilişi.'],['tum_deneyler.json.gz','400 referans + 32.000 deney; kimlikler, BFS, AP, kritik düğümler ve bütün ölçütler.'],['ham_ariza_sonuclari.csv','Okunabilir ham ölçütler ve arızalı/ kritik sensör kimlikleri.'],['ariza_istatistik_ozeti.csv','Yöntem/koşul/ölçüt bazında ortalama, SS, min–maks., GA ve geçerli n.'],['bolgesel_merkez_ozetleri.csv','Her yöntem ve 50 hasar senaryosu için ayrı özet ve GA.'],['bootstrap_agirliklari.npy','Kullanılan 10.000 seed-kümesi ağırlığı.']],[145,330])

page();title('13. Doğrulama ve sonuç')
para('Mevcut testlerle birlikte 22 test grubu geçti. Yeni arıza deneylerinin tamamında (32.000 graf) kenar sayısı, bağlı bileşen, BFS erişimi ve articulation point kimlikleri bağımsız NetworkX hesabıyla karşılaştırıldı. Kritik sensör tanımı seçili durumlarda düğüm silinip sink bileşeni yeniden hesaplanarak ayrıca denetlendi.')
para('Arıza maskeleri kayıtlı uniform değerlerden ve bölgesel daire koşulundan yeniden üretildi. Seçilmiş deneylerin 0,5 m kapsaması önceki coverage_mask işleviyle karşılaştırıldı. İç içe hasar koşullarında C_area, R_sink ve C_eff monotonluğu; sink’in çalışır kalması ve bütün sensörlerin arızalı olduğu uç durum test edildi.')
para('Özet ortalama ve SS değerleri bağımsız statistics.mean/stdev hesabıyla, t istatistikleri SciPy ile, küme güven aralıkları seed ortalamalarının yeniden örneklenmesiyle denetlendi. Aynı küme içindeki gözlemleri yapay olarak çoğaltmanın güven aralığını daraltmadığı birim testle kontrol edildi.')
sub('Bilimsel sonuç')
para('Mevcut üretim ve arıza modellerinde yerleşim stratejisi kapsama, etkin kapsama ve dayanıklılık üzerinde ölçülebilir farklar oluşturdu. Arızasız tabloda yakın görünen yöntemler ile daha büyük fark gösteren yöntemler etki büyüklüğüyle ayrıldı. Rastgele ve bölgesel arıza farklı riskleri temsil etti; aynı sayıda arızalı sensör dayatılmadı.')
para('Bu sonuçlar 100 temel yerleşim, 50 sensör, verilen sınırlar ve birim disk iletişimiyle sınırlıdır. Hasar merkezi ve yarıçapı, kapsamanın yanı sıra sink’e yakın röleleri etkileyebilir. Sink arızası, paket kaybı, sinyal zayıflaması, enerji ve gerçek gecikme bu sürüme eklenmedi. Bir sonraki aşama danışmanın belirttiği gibi sink arızasını ayrı bir protokolle ele almaktır.')

page();title('Ek A. Bütün ana ölçütlerin özetleri')
para('Aşağıdaki tabloda rastgele koşul başına n=1000, bölgesel yarıçap başına n=2500 gözlem bulunur; her grupta 100 temel seed kümesi vardır. SS betimseldir; %95 GA ortalama için küme bootstrap aralığıdır. Yüzdelik ölçütlerin SS birimi yüzde puandır. Bileşen ve AP sayım ölçütleridir.','Small')
rows=[['Yöntem','Koşul','Ölçüt','Ortalama','SS','Min–maks.','%95 küme GA']]
for kind in ['random','regional']:
    for m in N:
        for condition,s in D['failure_summary'][kind][m].items():
            label='p='+f(P['random_failure_probabilities'][int(condition)]) if kind=='random' else 'Rf='+str(P['regional_radii_m'][int(condition)])
            for metric in LABELS:
                r=s[metric];rows.append([N[m],label,LABELS[metric],f(r['mean']),f(r['std']),f(r['min'])+'–'+f(r['max']),ci(r['ci95'])])
table(rows,[65,55,75,55,45,80,110])

page();title('Ek B. Çalıştırma ve kaynaklar')
para('Mevcut referansı koruyarak yeni hesapları üretmek için proje klasöründe:<br/>python kod/ariza_uret.py<br/>python kod/ariza_gorseller.py<br/>python -m unittest discover -s kod -v<br/>python kod/ariza_rapor.py<br/>python kod/simulasyon_paketle.py<br/>python kod/teslim_paketle.py','Small')
para('Referans yerleşim üreticisi kod/deney.py bu yeni aşamanın ön koşulu olarak tekrar çalıştırılmaz. Hazır veriyle rapor ve simülasyon üretilebilir. Yeni yapı ayarlar/ariza_v3.json, kod/ariza/, veri/ariza_v3/, gorseller/ariza_v3/ ve rapor/ariza_v3_raporu.pdf olarak ayrılmıştır.')
para('[K1] SciPy, ttest_rel: iki ilişkili örneklemin beklenen değerlerinin farkı için test.<br/><link href="https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.ttest_rel.html" color="#176b60">SciPy / ttest_rel</link>','Small')
para('[K2] Statsmodels, multipletests: Holm step-down Bonferroni düzeltmesi.<br/><link href="https://www.statsmodels.org/stable/generated/statsmodels.stats.multitest.multipletests.html" color="#176b60">Statsmodels / multipletests</link>','Small')
para('[K3] SciPy, bootstrap: eşlenmiş örneklerde ortak indekslerle yeniden örnekleme ve güven aralıkları.<br/><link href="https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.bootstrap.html" color="#176b60">SciPy / bootstrap</link>','Small')
para('[K4] Simple Approaches for Dealing With Correlated Data. American Journal of Epidemiology 192(4), 507. Küme birimlerini birlikte yeniden örnekleme ilkesi.<br/><link href="https://academic.oup.com/aje/article/192/4/507/6973188" color="#176b60">American Journal of Epidemiology / clustered bootstrap</link>','Small')
para('Kaynaklar yöntem açıklaması içindir. Projeye ait bütün sayısal bulgular teslim edilen veri ve Python kodlarından üretilmiştir. Önceki Huang/Caldin literatür incelemesi arşivde korunur; burada yeni bir literatür üstünlüğü iddiası kurulmaz.','Small')
para('Yeni protokol SHA-256:<br/>'+D['config_sha256'][:32]+'<br/>'+D['config_sha256'][32:],'Small')

def footer(canvas,doc):
    canvas.setStrokeColor(colors.HexColor('#d8e4df'));canvas.line(40,39,555,39);canvas.setFont('Arial',7);canvas.setFillColor(colors.HexColor('#526a65'));canvas.drawString(40,27,'Sensör Atlası / İstatistik ve arıza deneyleri / 11 Kasım 2026 / v3');canvas.drawRightString(555,27,str(doc.page))
def main():
    folder=ROOT/'rapor';folder.mkdir(exist_ok=True)
    doc=SimpleDocTemplate(str(folder/'ariza_v3_raporu.pdf'),pagesize=A4,rightMargin=48,leftMargin=48,topMargin=42,bottomMargin=50,title='Yerleşim Karşılaştırması ve Sensör Arızaları',author='Fatih Emre Yüce')
    doc.build(story,onFirstPage=footer,onLaterPages=footer)
    (folder/'ariza_v3_raporu.md').write_text('\n\n'.join(md),encoding='utf-8')
    print('Ariza v3 PDF ve Markdown raporu olusturuldu.')
if __name__=='__main__':main()
