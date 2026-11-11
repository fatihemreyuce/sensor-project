"""Danışman geri bildirimi ve dört yöntemde seed örnekleri için PDF/Markdown."""
from pathlib import Path
import json,csv
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet,ParagraphStyle
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer,Table,TableStyle,Image,PageBreak

ROOT=Path(__file__).resolve().parents[1]
D=json.loads((ROOT/'veri/deneyler.json').read_text(encoding='utf-8'));P=D['protocol'];S=D['seeded_summaries'];N=D['methods']
OUT=ROOT/'rapor';OUT.mkdir(exist_ok=True)
for name,file in [('Arial','arial.ttf'),('Arial-Bold','arialbd.ttf')]:pdfmetrics.registerFont(TTFont(name,'C:/Windows/Fonts/'+file))
pdfmetrics.registerFontFamily('Arial',normal='Arial',bold='Arial-Bold',italic='Arial',boldItalic='Arial-Bold')
styles=getSampleStyleSheet()
for style in styles.byName.values():style.fontName='Arial'
styles['Normal'].fontSize=9.3;styles['Normal'].leading=13.5;styles['Normal'].spaceAfter=8
for name in ['Title','Heading1','Heading2']:styles[name].fontName='Arial-Bold';styles[name].textColor=colors.HexColor('#174c42')
styles['Title'].fontSize=25;styles['Title'].leading=30;styles['Title'].alignment=0
styles['Heading1'].fontSize=18;styles['Heading1'].leading=23;styles['Heading1'].spaceAfter=14
styles['Heading2'].fontSize=11.5;styles['Heading2'].leading=16
styles.add(ParagraphStyle('Small',fontName='Arial',fontSize=7.4,leading=10,spaceAfter=7))
styles.add(ParagraphStyle('Formula',fontName='Arial',fontSize=10,leading=16,spaceAfter=12,spaceBefore=5,backColor=colors.HexColor('#edf4f0'),borderPadding=7))
story=[];md=[]
def f(x,n=2):return f'{x:.{n}f}'.replace('.',',')
def para(text,style='Normal'):
    story.append(Paragraph(text,styles[style]));md.append(text.replace('<b>','**').replace('</b>','**').replace('<br/>','\n'))
def title(text):para(text,'Heading1');md[-1]='# '+md[-1]
def sub(text):para(text,'Heading2');md[-1]='## '+md[-1]
def page():story.append(PageBreak());md.append('\n---\n')
def table(rows,widths=None):
    cells=[[Paragraph(str(v),styles['Small']) for v in row] for row in rows]
    t=Table(cells,colWidths=widths,repeatRows=1,hAlign='LEFT')
    t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#dcebe3')),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,colors.HexColor('#f3f6f3')]),('VALIGN',(0,0),(-1,-1),'TOP'),('TOPPADDING',(0,0),(-1,-1),5),('BOTTOMPADDING',(0,0),(-1,-1),5),('LEFTPADDING',(0,0),(-1,-1),6),('RIGHTPADDING',(0,0),(-1,-1),6)]))
    story.extend([t,Spacer(1,10)])
    md.append('| '+' | '.join(map(str,rows[0]))+' |');md.append('| '+' | '.join('---' for _ in rows[0])+' |')
    md.extend('| '+' | '.join(map(str,row))+' |' for row in rows[1:])
def figure(file,width=475):
    from PIL import Image as PI
    p=ROOT/'gorseller'/file
    with PI.open(p) as im:w,h=im.size
    story.extend([Image(str(p),width=width,height=width*h/w),Spacer(1,9)]);md.append(f'![{file}](../gorseller/{file})')

para('Kablosuz Sensör Ağlarında<br/>Yerleşim Stratejilerinin<br/>İstatistiksel Karşılaştırması','Title')
para('100 seed, faz/yönelim duyarlılığı ve iletişim menzili deneyleri','Heading2')
para('Fatih Emre Yüce • 10 Kasım 2026 • Danışman geri bildirimi sonrası sürüm v2.1','Small')
para('Bu çalışma önceki dört yerleşim analizini çoklu deney koşullarıyla genişletir. Her yöntemde 50 sensör, aynı 100 × 100 m kare, 12 m algılama yarıçapı ve (50,50) sink korunmuştur. Birincil karşılaştırmada her yöntem için seed 0–99 olmak üzere 100 yeniden üretilebilir örnek kullanılmıştır.')
para('<b>Seed’in anlamı:</b> Rastgele yöntemde sensör koordinatlarını üretir. Yaklaşık kare, üçgen kafes ve Vogel’de temel geometrinin yönelimini ve alan içindeki öteleme fazını seçer. Düzenli yerleşimlere bağımsız konum gürültüsü eklenmez; aynı seed numarası dört yöntemde aynı koordinatlar anlamına gelmez.')
table([['Yöntem / n=100','Geometrik ort. ± SS','Etkin ort. ± SS','50/50 erişim'],*[[N[m],f"%{f(s['28']['geometric_pct']['mean'])} ± {f(s['28']['geometric_pct']['std'])}",f"%{f(s['28']['effective_pct']['mean'])} ± {f(s['28']['effective_pct']['std'])}",f"{s['28']['fully_connected_count']}/100"] for m,s in S.items()]],[125,130,130,90])
para('Tablo 1. rc=28 m; ortak 0,5 m hücre merkezi ızgarası. SS’nin birimi yüzde puandır. Sonuçlar tanımlanan örnekleme modellerine aittir; küresel optimumluk veya bütün koşullarda geçerli yöntem sıralaması çıkarılmaz.','Small')
figure('kapsama_dagilimlari.png',470)
para('Şekil 1. Her kutu 100 seed’den oluşur. Ortadaki çizgi medyan, kutu Q1–Q3, elmas ortalamadır; bıyıklar 1,5 IQR kuralını kullanır. Tekil v1 değerleri bu dağılımların yerine geçmez.','Small')

page();title('1. Geri bildirimin deney planına dönüşümü')
table([['Danışman talebi','Bu sürümde yapılan'],['BFS’nin anlamını açıklaştırma','Vurgulanan yol en az atlamalı yollardan biridir. Bütün en kısa yollar veya bütün olası yollar listelenmez.'],['En az 30 rastgele seed','0–99 arasındaki 100 seed; ortalama, SS, min–maks., medyan ve %5/%95 yüzdelikleri.'],['Faz / yönelim duyarlılığı','Düzenli yöntemlerde 100 seed ile faz/yönelim; ayrıca 18 açılı sabit tarama ve 5×5 öteleme fazı.'],['İletişim yarıçapı karşılaştırması','rc={8,12,16,20,24,28,32,35,40} m. Aynı koordinatlar her menzilde tekrar analiz edildi.'],['Kablosuz fizik modelini hemen büyütmeme','Birim disk modeli korundu. Paket kaybı, zayıflama, enerji ve gerçek gecikme eklenmedi.'],['Kullanıcı isteği: her yöntemde seed örneği','Dört yöntem için seed 0,14,42,99 örnek tabloları ve ayrı koordinat CSV’leri; arayüzde 0–99 seed seçimi.']],[140,335])
sub('Sabit fiziksel ve sayısal koşullar')
para('Alan [0,100] × [0,100] m; 50 sensör (kimlik 1–50); sink (50,50), kimlik 51. Sink iletişim düğümüdür, algılama yapmaz. Engelsiz, simetrik ve hatasız birim disk grafında kenar koşulu (xᵢ−xⱼ)²+(yᵢ−yⱼ)² ≤ rc²’dir; öz kenar yoktur. Sensör sayısı ve algılama yarıçapı her deneyde aynıdır.')
para('Ana istatistikler 0,5 m hücre merkezleriyle, 40.000 nokta üzerinden hesaplandı. Önceki teslimin 1 m sonuçları geriye dönük olarak değiştirilmedi. Harita okunaklılık için 1 m hücreler kullanır; üstündeki ölçütler 0,5 m hesabına aittir.')
sub('Planın sürümlenmesi')
para('İlk sabit tarama protokolü çalıştırmadan önce kaydedildi. Kullanıcının bütün yöntemlerde seed talebi üzerine v2.1 eki, ilave seedli deneyler hesaplanmadan önce sabitlendi. İlk protokol protokol_v2_ilk.json, yürürlükteki plan protokol.json dosyasındadır. Bu yerel plan kaydıdır; dış bir platformda bilimsel ön kayıt yapıldığı iddia edilmez.')

page();title('2. Seed her yöntemde neyi belirliyor?')
sub('Rastgele: 100 bağımsız yerleşim örneği')
para('Her seed için NumPy default_rng(seed)/PCG64 ile tek uniform((0,0),(100,100),(50,2)) çağrısı yapılır. x,y koordinatları karede bağımsız düzgün dağılımlıdır. Önceden sabitlenen seed 0–99 dizisinin tamamı kullanılır; başarısız veya düşük kapsamalı koşular elenmez. Seed 42 yalnız eski sonuçla bağlantıyı gösteren örnektir.')
sub('Yaklaşık kare, üçgen ve Vogel: seedli rijit dönüşüm')
para('Önceki v1 temel koordinatları korunur: karede 7-7-7-8-7-7-7 satır ve d=12,5 m; üçgende aynı satır sayıları, d/2 şaşırtma ve √3·d/2 düşey aralık; Vogel’de rᵢ=50√((i+0,5)/50), θᵢ=iπ(3−√5). Seed bu şekilleri başka bir noktalar bulutuna dönüştürmez.')
para('Dönüşüm merkezi sabit sink=(50,50)’dir. Yönelim RNG’si SeedSequence([seed,1001]), faz RNG’si SeedSequence([seed,1002]) ile ayrılır. Yönelim için U(0°,90°) adayları üretilir; dönen sınırlayıcı kutu kareye sığana kadar aday reddedilir. Bütün aday açılar kayıtlıdır. Alan dışına taşanı ölçeklemek, kesmek, sarmak veya sensör silmek yoktur.')
para('Faz RNG’si bağımsız uₓ,uᵧ ∼ U(0,1) üretir. Dönen noktalar q için Lₓ=max(qₓ)−min(qₓ) olmak üzere öteleme aşağıdaki kuralı izler.','Normal')
para('tₓ = −min(qₓ) + uₓ(100−Lₓ); tᵧ = −min(qᵧ) + uᵧ(100−Lᵧ).','Formula')
para('Son noktalar q+t’dir. Sensörler arası uzaklıklar korunur; alan sınırlarına ve sabit sink’e uzaklıklar değişebilir. Aynı seed, düzenli yöntemlerde aynı faz kesirlerini ve aynı aday açı dizisini verir. Karede bir aday reddedilebilirken diğer yöntemde kabul edilebilir. Bu nedenle aynı seed, aynı açı veya aynı metre ötelemesini zorunlu kılmaz.')
sub('Neden 0–90°?')
para('Kare alan, merkez sink ve izotropik disk modeli için 90°’lik dönüşler skaler ölçütler bakımından eşdeğerdir. Yarı açık 0–90° yönelim aralığı bu çeyrek tur tekrarlarını önler. Bu sonuç fiziksel gölgelenme veya yönlü anten modeli için ileri sürülmez.')
para('Düzenli yöntemlerin seedli sonuçları, uygun açıya koşullu yönelim ve izinli öteleme aralığında düzgün faz modeline aittir. Bütün olası düzenler veya farklı nokta aralıkları örneklenmemiştir.','Small')

page();title('3. Rastgele yerleşimin istatistikleri')
random=S['random']['28']
rows=[['Ölçüt','Ortalama','SS (puan)','Min–maks.','Medyan']]
for metric,label in [('geometric_pct','Geometrik (%)'),('effective_pct','Etkin (%)'),('reachable_pct','Sink erişimi (%)'),('gap_pp','Kapsama farkı (puan)')]:
    s=random[metric];rows.append([label,f(s['mean']),f(s['std']),f"{f(s['min'])}–{f(s['max'])}",f(s['median'])])
table(rows,[115,80,80,120,80])
figure('rastgele_dagilim.png',475)
para(f"Şekil 2. rc=28 m’de {random['fully_connected_count']}/100 yerleşimde bütün sensörler sink’e erişti. Ortalama erişim %{f(random['reachable_pct']['mean'])}’dir; bu değer tam erişen yerleşimlerin yüzdesiyle aynı değildir.",'Small')
sub('Özetlerin tanımı')
para('Ortalama x̄=Σxᵢ/n; standart sapma s=√[Σ(xᵢ−x̄)²/(n−1)]. Min–maks. gözlenen en küçük ve en büyük değerdir; nüfus sınırı veya güven aralığı değildir. Yüzdelikler sıralı gözlemler arasında doğrusal enterpolasyonla hesaplanır. Bütün ham tekrarlar CSV/JSON içinde saklanır.')
ci=random['effective_pct']['mean_ci95']
para(f"Etkin kapsama ortalaması için yaklaşık %95 t aralığı %{f(ci[0])}–%{f(ci[1])}’dir. x̄ ± t(0,975;n−1)·s/√n formülü kullanılır [K1]. Bu, simülasyon örneklemesinin ortalama tahminine ilişkin bir aralıktır; tek bir yerleşimin başarısını, grid hatasını veya radyo modelinin gerçekçiliğini kapsamaz. Kapsama dağılımının normal olduğu kanıtlanmış değildir; n=100 için ortalama üzerinde yaklaşık kullanım söz konusudur.")

page();title('4. Dört yöntemde 100 seed karşılaştırması')
rows=[['Yöntem','Geo. ort. ± SS','Geo. min–maks.','Etkin ort. ± SS','Etkin min–maks.']]
for m in N:
    g=S[m]['28']['geometric_pct'];e=S[m]['28']['effective_pct']
    rows.append([N[m],f"{f(g['mean'])} ± {f(g['std'])}",f"{f(g['min'])}–{f(g['max'])}",f"{f(e['mean'])} ± {f(e['std'])}",f"{f(e['min'])}–{f(e['max'])}"])
table(rows,[95,100,90,100,90])
para('Tablo 3. n=100/yöntem; yüzdelik alan ve yüzde puan SS. Üç düzenli yöntemin ana koşuldaki bütün seedlerinde sink erişimi tam olduğundan geometrik ve etkin kapsama eşittir. Rastgele yöntemde iki ölçüt farklılaşabilir. Başka menzillerde bu eşitlik yeniden denetlenir.')
sub('Tekil referansın genelleştirilmemesi')
para('Önceki 1 m griddeki %95,12 kare ve %82,56 üçgen değerleri tek bir sınır/faz/yönelim seçimine aitti. Bu sürümde aynı referansların 0,5 m değerleri sırasıyla %95,57 ve %82,865’tir. Bunun yanında seedli faz/yönelim örnekleri kendi dağılımlarını oluşturur. Referans nokta ile örneklem ortalaması farklı soruları yanıtlar.')
para(f"Bu örnekleme modelinde rc=28 m için Vogel’in ortalama etkin kapsaması %{f(S['vogel']['28']['effective_pct']['mean'])}, karenin %{f(S['square']['28']['effective_pct']['mean'])}’dir. Bu gözlem Vogel’in her koşulda üstün olduğunu göstermez. Faz dağılımı, kafes aralığı, sınır payı, sonlu yama biçimi veya sink değişirse sıralama değişebilir. Bu çalışmada anlamlılık testi veya küresel optimumluk iddiası kurulmadı.")
sub('Ortalama güven aralıkları: yalnız tanımlı seed örneklemi')
rows=[['Yöntem','Geometrik ortalama %95 aralığı','Etkin ortalama %95 aralığı']]
for m in N:
    g=S[m]['28']['geometric_pct']['mean_ci95'];e=S[m]['28']['effective_pct']['mean_ci95']
    rows.append([N[m],f"%{f(g[0])}–%{f(g[1])}",f"%{f(e[0])}–%{f(e[1])}"])
table(rows,[115,180,180])
para('Bu aralıklar seed ile üretilen örneklemlerin ortalamalarına aittir. Aynı seed’lerin kullanılması yöntem çıktılarının otomatik olarak bağımsız eşler olduğu anlamına gelmez. Karşılaştırmalı fark için eşlenmiş bir çıkarım yapılmadı. Ek deterministik taramanın ortalamasına bu güven aralıkları atanmaz.','Small')

page();title('5. Ek sabit faz / yönelim taraması')
para('Seedli örneklemden ayrı olarak yönelim açıları 0°,5°,…,85° sabit 18 değerle tarandı. Yalnız dönüş ailesinde öteleme yapılmaz. Faz/yönelim ailesinde her uygun açıda uₓ,uᵧ={0;0,25;0,5;0,75;1} olmak üzere 25 konum denenir. Köşe ve kenar fazları dahil edilir. Bu ızgara sürekli parametre uzayının tamamı değildir.')
table([['Yöntem','Yalnız dönüş: uygun açı / 18','Öteleme ile uygun açı / 18','Birleşik benzersiz durum'],*[[N[m],D['counts'][m]['rotation_accepted'],D['counts'][m]['phase_angles_accepted'],D['counts'][m]['sensitivity_unique']] for m in ['square','triangular','vogel']]],[115,125,125,110])
para('Yalnız döndürmede uygun olmayan üçgen yamalar, sınır kutusu sığıyorsa öteleme ailesinde uygun hâle gelebilir; bu iki aile birbirine karıştırılmaz. Reddedilen durumlar sıfır kapsama diye ortalamaya eklenmez. Kabul/ret kayıtları ve gerekçeleri veri/gecerlilik.csv dosyasındadır.')
figure('yonelim_faz.png',475)
para('Şekil 3. Koyu kesikli çizgi yalnız yönelim; renkli bant her açının 25 fazındaki min–maks.; renkli çizgi medyandır. Çizgi boşlukları geçersiz yönelimleri belirtir. Bant güven aralığı değildir.','Small')
rows=[['Yöntem','Yalnız dönüş min–maks. (%)','Birleşik sabit tarama min–maks. (%)']]
for m in ['square','triangular','vogel']:
    a=D['rotation_summaries'][m]['28']['geometric_pct'];b=D['summaries'][m]['28']['geometric_pct']
    rows.append([N[m],f"{f(a['min'])}–{f(a['max'])}",f"{f(b['min'])}–{f(b['max'])}"])
table(rows,[115,180,180])
para('Aynı nokta kümesi farklı parametrelerle tekrar oluşursa, sensör koordinatları sıralanıp 9 ondalık basamakta eşleştirilir. Birleşik deterministik özette ilk temsilci bir kez sayılır; ham kayıtlar silinmez. Her kabul edilen kaydın grafı kendi tam hassasiyetli koordinatlarından hesaplanır.')

page();title('6. Alan sınırının etkisini görmek')
figure('faz_haritasi.png',475)
para('Şekil 4. θ=0° iken fazın kapsama etkisi. Her hücre tam 50 sensör içerir. uₓ/uᵧ, farklı yöntemlerde aynı fiziksel metre ötelemesini ifade etmez; her yamanın izinli öteleme aralığına göre tanımlıdır.','Small')
sub('Geometrik yorum')
para('Yaklaşık kare yerleşimin yüksek referans kapsaması, sonlu kare sınırlarıyla seçilen hizalanmaya bağlıdır. Döndürme ve öteleme, disk birleşiminin kare içinde kalan bölümünü değiştirebilir. Üçgen yamanın v1 biçimi yaklaşık 93,75 m yatay ve 64,95 m düşey açıklıktadır; bu yama bütün olası üçgen yerleşimleri temsil etmez.')
para('Vogel’in merkezleri doğal bir diskte bulunur. Dönüş ve öteleme, kare köşeleriyle ilişkisini değiştirir; fakat disk temel geometrisi korunur. Bir yöntemin geometrisini alanı daha iyi doldursun diye x ve y yönlerinde ayrı germek farklı bir algoritma oluşturacağından uygulanmadı.')
sub('Sabit tarama ile seedli örneklem farklıdır')
para('Sabit faz taraması kenarlara tam yaslanan u=0 ve u=1 durumlarını içerir. Sürekli U(0,1) ile seçilen 100 seedde bu uç noktalar hemen hemen kesin olarak oluşmaz. Açılar da sabit grid ile sürekli örneklemede farklı ağırlıklandırılır. Bu nedenle iki deney ailesinin ortalamasının farklı olması beklenebilir; sonuçlar tek tabloda karıştırılıp tekrar sayısı şişirilmez.')
para('Birincil tablo her yöntem için 100 seed kullanır. Ek sabit tarama, parametrelerin nasıl etkili olduğunu görmeye yarar; rastgele bağımsız 275, 452 veya 468 gözlem varmış gibi güven aralığı üretilmez.')

page();title('7. İletişim menziline göre sink erişimi')
figure('menzil_karsilastirma.png',475)
para('Şekil 5. Her yöntemde aynı 100 seedin koordinatları, dokuz rc değerinde tekrar analiz edildi. Sol: sensör erişim oranı ortalaması. Sağ: 50/50 erişen yerleşimlerin payı. Paket teslim olasılığı ölçülmedi.','Small')
rows=[['rc (m)',*N.values()]]
for rc in P['communication_radii_m']:
    rows.append([rc,*[f"%{f(S[m][str(rc)]['reachable_pct']['mean'])}<br/>{S[m][str(rc)]['fully_connected_count']}/100 tam erişim" for m in N]])
table(rows,[50,105,105,105,110])
para('Tablo 6. Her hücre üstte ortalama erişen sensör yüzdesini, altta tamamen erişen yerleşim sayısını verir. Aynı sensörler ve algılama diskleri korunur. rc arttığında grafın kenarları yalnız eklenebilir; erişim ve etkin kapsama azalmamalıdır. Bu özellik bütün kayıtlarda test edildi.')
para('Taranan değerler arasında düzenli yerleşim örneklerinin tamamı rc=16 m ve üzerindeki değerlerde tam erişim gösterdi. Rastgele örneklerin tamamı rc=35 m’de erişti. Bu gözlemler evrensel eşik teoremi değildir; 12–16 m veya 32–35 m arasındaki kesin kritik menziller bu taramayla belirlenmez.','Small')

page();title('8. BFS: bir yol, bütün yollar değil')
para('Sink’ten başlatılan BFS, ağırlıksız grafta minimum atlama sayılarını verir. Her düğüm için bir ebeveyn seçilir; komşular artan sensör kimliğiyle ziyaret edilir. Seçilen sensörden ebeveynler izlenerek sink’e giden tek bir minimum atlamalı yol vurgulanır. Graf yönsüz olduğundan sink’ten sensöre bulunan yol tersine çevrilebilir [K2].')
para('<b>Üç ayrı kavram:</b> (1) BFS’nin seçtiği tek minimum atlamalı yol; (2) aynı minimum uzunluğa sahip bütün alternatifler; (3) daha uzun yolları da içeren bütün olası basit yollar. Mevcut arayüz yalnız (1)’i çizer. (2)’nin sayısını ayrıca hesaplar; yolların listesini oluşturmaz. (3) hesaplanmaz.')
sub('Minimum atlamalı alternatifleri sayma')
para('Sink için w(s)=1; erişilemeyen düğüm için w(v)=0. Erişilebilir v için, BFS mesafesi bir az olan komşuların sayıları toplanır:','Normal')
para('w(v) = Σ w(u), toplam koşulu: (u,v) kenarı var ve h(u)=h(v)−1.','Formula')
para('Bu dinamik sayım, tüm yolları tek tek üretmeden yalnız minimum atlamalı alternatif sayısını verir. Ebeveyn tek kaldığından vurgulanan yol yine tektir. Hop sayısı gerçek gecikme veya en düşük enerji yolunun ölçüsü değildir.')
sub('Gerçek örnek: seed 42, rastgele, rc=28 m')
c=next(c for c in D['cases'] if c['method']=='random' and c['seed']==42);state=c['states']['28']
ids=[i for i in range(50) if state['hops'][i]>=2 and state['shortest_path_counts'][i]>1][:5]
rows=[['Sensör','Minimum hop','En kısa yol sayısı','BFS’nin seçtiği yol']]
for i in ids:
    route=[i+1];v=i
    while state['parents'][v] is not None:v=state['parents'][v]-1;route.append(v+1)
    rows.append([i+1,state['hops'][i],state['shortest_path_counts'][i],' → '.join('Sink' if v==51 else str(v) for v in route)])
table(rows,[55,85,100,235])
para('Doğrulama için ayrıca iki farklı 2-atlamalı yol ve bir 3-atlamalı yol içeren küçük bir öğretici graf kullanıldı. BFS tek bir 2-atlamalı yolu seçti; alternatif minimum yol sayısı 2, bütün basit yol sayısı 3 çıktı. Bu küçük graf ana istatistiklere dahil edilmedi.')

page();title('9. Dört yöntemde seed örnekleri')
figure('seed_42_yerlesimleri.png',470)
para('Şekil 6. Her panelde seed 42, 50 sensör ve sabit sink. Rastgelede seed koordinatları, diğerlerinde açı ve fazı belirler. Bu nedenle kare, üçgen ve Vogel’deki seed 42, eski sıfır dönüşlü v1 referans koordinatlarıyla aynı değildir. Arayüzde v1 referansları ayrı seçenek olarak korunmuştur.','Small')

page();title('9.1 Seed örneklerinin sayısal karşılığı')
rows=[['Seed','Yöntem','Açı (°)','Δx / Δy (m)','Geo. / etkin (%)','Erişim']]
examples=list(csv.DictReader((ROOT/'veri/seed_ornekleri.csv').open(encoding='utf-8-sig')))
for r in examples:
    rows.append([r['seed'],N[r['method']],f(float(r['angle_deg']),3),f"{f(float(r['shift_x_m']),3)} / {f(float(r['shift_y_m']),3)}",f"{f(float(r['geometric_pct']))} / {f(float(r['effective_pct']))}",f"{r['reachable']}/50"])
table(rows,[40,90,60,105,105,75])
para('Tablo 8. Bütün örnekler rc=28 m ve 0,5 m grid ile hesaplandı. Rastgele satırındaki açı/öteleme sıfırdır; bu yöntemde koordinatlar doğrudan üretilir. Sayısal açı ve öteleme parametreleri raporda yuvarlanır, tam değerler JSON’da bulunur.')
para('Seed 0,14,42,99 için dört yöntemin ayrı 51 satırlık (50 sensör + sink) koordinat CSV’leri veri/seed_ornekleri/ klasöründedir. Tüm 100 seed ve sabit tarama koordinatları veri/tum_koordinatlar.csv dosyasındadır. Arayüzden seçili seedin CSV’si de indirilebilir.')

page();title('10. Sayısal hassasiyet ve doğrulama')
rows=[['Referans','1 m (%)','0,5 m (%)','0,1 m (%)','İntegral (%)']]
for r in D['numerical_audit']:
    label='Rastgele '+str(r['seed']) if r['method']=='random' else N[r['method']]+' v1'
    rows.append([label,*[f(r[k],4) for k in ['geometric_step_1_pct','geometric_step_0.5_pct','geometric_step_0.1_pct','geometric_integral_pct']]])
table(rows,[125,85,85,85,95])
para('Tablo 9. Çalıştırma öncesi seçilen rastgele seedler 0,14,42,99 ve üç v1 referansı kontrol edildi. Bu yedi kontrol bütün 1.610 kaydın sürekli alanının kesin doğrulandığı anlamına gelmez. İntegral de sayısal yaklaşımdır; hata kestirimi formal üst sınır değildir.')
para('Önceki kare %95,12 ve üçgen %82,56 değerleri 1 m gridde yeniden üretildi. 0,5 m sonuçlarındaki değişim aynı koordinatların daha ince örneklenmesinden gelir. Disklerin kare dışındaki bölümleri ve örtüşmeler iki kez sayılmaz. Etkin alan yalnız sink’e erişen sensörlerle hesaplanır.')
sub('Otomatik kontroller')
para(f"11 test grubu geçti. {len(D['cases']):,} kabul edilen koordinat kaydı × 9 menzil = {len(D['cases'])*9:,} graf durumu, bağımsız NetworkX graf analiziyle karşılaştırıldı. Erişim, bileşenler, ebeveyn kenarları ve minimum yol sayıları denetlendi. Tekil örneklerin kapsaması önceki coverage_mask işleviyle ayrıca karşılaştırıldı. Python statistics.mean/stdev sonuçları özetlerle eşleşti.".replace(',', '.'))
para('Koordinat sayısı, alan içinde kalma, benzersizlik, rijit dönüşte sensörler arası uzaklıkların korunması, uygun olmayan açıların reddi, seed üretim kuralı ve aynı fazların yöntemler arasında yeniden üretimi test edildi. Önceki iki örneğin iletişim sonuçları korundu. Komşuluk, karekök yuvarlamasının eşikte farklılık üretmemesi için karesel uzaklık eşitsizliğiyle denetlenir; iletişim menzilini büyüten epsilon eklenmez.')
para('Tarayıcı yalnız kaydedilmiş BFS/ölçüt verilerini okur. Harita kenarlarını aynı koordinatlardan çizer, 1 m görsel maskeyi oluşturur. Bu görsel katman, Python’daki 0,5 m ana hesabın yerine geçmez. Tarayıcıdaki 14.490 grafın kenar sayısı Python kayıtlarıyla eşleşti. Dört yöntemde seed 0,14,42,99 ve üç menzil için 48 görsel maske de Python’un 1 m referansıyla eşleşti; son kontrol kaydı dogrulama/ klasöründedir.')

page();title('11. Sonuç, sınırlar ve yeniden üretim')
para('Bu aşamada dört yerleşimin tekil sonuçlarından, tekrarlanabilir çoklu deneylere geçildi. Rastgelede 100 koordinat örneği, düzenli yöntemlerde 100 seedli faz/yönelim örneği üretildi. Ek sabit tarama, alan sınırı ve yönelimin etkisini ayrıca gösterdi. Aynı örnekler dokuz iletişim menzilinde karşılaştırıldı.')
para('rc=28 m’de rastgele örneklerin 93/100’ü, düzenli yöntemlerin seedli örneklerinin 100/100’ü tam sink erişimi sağladı. Daha düşük menzillerde sonuçlar değişti. Bulguların kapsamı bu alan, sensör bütçesi, temel yerleşim geometrileri ve örnekleme kurallarıyla sınırlıdır. En iyi seed, en iyi açı veya en iyi faz seçilip genel yöntem sonucu gibi sunulmadı.')
para('Paket kaybı, sinyal zayıflaması, enerji tüketimi ve gerçek uçtan uca gecikme bu sürüme eklenmedi. Grafik yol varlığı fiziksel veri teslim garantisi değildir. Bir sonraki aşama, danışmanla üretim/örnekleme sözleşmesini değerlendirmek ve gerekirse farklı kafes aralıklarını ayrı bir deney ailesi olarak planlamaktır.')
sub('Yeniden çalıştırma: paket kökünde PowerShell')
para('py -3.12 -m venv .venv<br/>.venv\\Scripts\\python.exe -m pip install -r requirements.txt<br/>.venv\\Scripts\\python.exe kod\\deney.py<br/>.venv\\Scripts\\python.exe kod\\gorseller.py<br/>.venv\\Scripts\\python.exe -m unittest discover -s kod -v<br/>.venv\\Scripts\\python.exe kod\\rapor.py<br/>.venv\\Scripts\\python.exe kod\\simulasyon_paketle.py','Small')
para('Hazır simülasyon için simulasyon.html dosyasını açmak yeterlidir; kurulum ve internet gerekmez. Python verisi, görseller ve uygulama kodu HTML içine gömülüdür. PDF bağlantısı için klasör yapısı korunmalıdır. Bütün parametreler protokol.json, ham tekrarlar ve koordinatlar veri/ altında saklanır.')
sub('Kaynaklar ve izlenebilirlik')
para('[K1] NIST/SEMATECH e-Handbook, Confidence Limits for the Mean.<br/><link href="https://www.itl.nist.gov/div898/handbook/eda/section3/eda352.htm" color="#176b60">www.itl.nist.gov/div898/handbook/eda/section3/eda352.htm</link>','Small')
para('[K2] NetworkX, shortest_path ve all_shortest_paths dokümantasyonu. Birden çok en kısa yol olabileceği ve tek yol çıktısının sınırı.<br/><link href="https://networkx.org/documentation/stable/reference/algorithms/generated/networkx.algorithms.shortest_paths.generic.shortest_path.html" color="#176b60">networkx.org / shortest_path</link>','Small')
para('[K3] Önceki proje teslimi: dört v1 yerleşim formülü, Python graf/BFS/kapsama kodu ve 1 m sonuçları. Çekirdek kod bu pakette korunmuştur. Huang 2014 ve Caldin kaynağına ilişkin önceki literatür değerlendirmesi değiştirilmemiştir; bu istatistiksel ek yeni bir literatür üstünlüğü iddiası içermez.','Small')
h=D['protocol_sha256'];para('Yürürlükteki protokol SHA-256:<br/>'+h[:32]+'<br/>'+h[32:],'Small')

def footer(canvas,doc):
    canvas.setStrokeColor(colors.HexColor('#d8e4df'));canvas.line(40,39,555,39)
    canvas.setFont('Arial',7);canvas.setFillColor(colors.HexColor('#526a65'));canvas.drawString(40,27,'Sensör Atlası / İstatistiksel deneyler / v2.1');canvas.drawRightString(555,27,str(doc.page))
def main():
    doc=SimpleDocTemplate(str(OUT/'istatistiksel_rapor.pdf'),pagesize=A4,rightMargin=48,leftMargin=48,topMargin=42,bottomMargin=50,title='Sensör Ağlarında İstatistiksel Yerleşim Karşılaştırması',author='Fatih Emre Yüce')
    doc.build(story,onFirstPage=footer,onLaterPages=footer)
    (OUT/'istatistiksel_rapor.md').write_text('\n\n'.join(md),encoding='utf-8')
    print('İstatistiksel PDF ve Markdown raporu oluşturuldu.')
if __name__=='__main__':main()
