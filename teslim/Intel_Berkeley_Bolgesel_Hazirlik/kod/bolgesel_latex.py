"""Bölgesel arıza hazırlık raporunun LaTeX kaynağını CSV çıktılarından üret."""
import csv
import math
from pathlib import Path

import bolgesel_hazirlik as H

OUT = Path(__file__).resolve().parent / "bolgesel"


def rows(name):
    with (OUT / name).open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def tr(value, digits=2):
    """Sayıyı Türkçe ondalık virgülle yaz; tam sayılar olduğu gibi kalır."""
    number = float(value)
    if number == int(number):
        return str(int(number))
    return f"{number:.{digits}f}".replace(".", ",")


def pct(value, digits=1):
    return tr(100*float(value), digits) + r"\,\%"  # \% ile birlikte


def measured_table():
    lines = []
    for r in rows("referans_olculmus_graf.csv"):
        hops = tr(r["mean_hops"]) if r["mean_hops"] != "" else "---"
        lines.append(" & ".join([f"{float(r['tau']):.2f}".replace(".", ","), r["arcs"], r["isolated_count"], r["weak_count"], r["strong_count"],
                                 r["largest_strong"], pct(r["reachable_share"]), hops]) + r" \\")
    return "\n".join(lines)


def disk_table():
    lines = []
    for r in rows("referans_disk_graf.csv"):
        hops = tr(r["mean_hops"]) if r["mean_hops"] != "" else "---"
        lines.append(" & ".join([r["rc_m"], r["arcs"], r["isolated_count"], r["weak_count"], r["largest_weak"],
                                 pct(r["reachable_share"]), hops]) + r" \\")
    return "\n".join(lines)


def radius_table():
    lines = []
    for r in rows("yaricap_etki_ozeti.csv"):
        share = tr(100*float(r["mean_failed"])/54, 1)
        lines.append(" & ".join([r["R_f_m"], r["min_failed"], tr(r["median_failed"]), tr(r["mean_failed"]),
                                 r["max_failed"], share + r"\,\%",
                                 f'{r["zero_failed_scenarios"]} ({tr(100*float(r["zero_failed_share"]), 1)}\\,\\%)',
                                 r["unique_sets"]]) + r" \\")
    return "\n".join(lines)


def layout_figure():
    colors = dict(zip(H.RF, ("teal", "olive", "amber", "orange", "crimson")))
    centers = rows("merkezler.csv")
    coords, _ = H.load()
    k = 0.34  # cm / m
    mid = min(centers, key=lambda m: (float(m["x_m"])-20.5)**2 + (float(m["y_m"])-16)**2)
    X = lambda x: -k*float(x)
    Y = lambda y: -k*float(y)
    s = [r"\begin{tikzpicture}[x=1cm,y=1cm]",
         r"\definecolor{teal}{HTML}{14685C}\definecolor{olive}{HTML}{5A8F29}\definecolor{amber}{HTML}{C98A00}"
         r"\definecolor{orange}{HTML}{D9622B}\definecolor{crimson}{HTML}{B3261E}\definecolor{gridgray}{HTML}{B8C5D2}"]
    s.append(r"\foreach \p in {" + ",".join(f"({X(m['x_m']):.3f},{Y(m['y_m']):.3f})" for m in centers) +
             r"} \fill[gridgray] \p circle (0.35pt);")
    for rf in H.RF:
        s.append(rf"\draw[{colors[rf]},line width=0.7pt] ({X(mid['x_m']):.3f},{Y(mid['y_m']):.3f}) circle ({rf*k:.3f});")
        s.append(rf"\node[{colors[rf]},font=\scriptsize\bfseries,anchor=west,fill=white,inner sep=1pt] at "
                 rf"({X(mid['x_m'])+rf*k*0.707:.3f},{Y(mid['y_m'])+rf*k*0.707:.3f}) {{$R_f={rf}$\,m}};")
    for i, (x, y) in sorted(coords.items()):
        s.append(rf"\fill[teal] ({X(x):.3f},{Y(y):.3f}) circle (1.6pt);")
        s.append(rf"\node[font=\fontsize{{5}}{{5}}\selectfont,above=0.4pt] at ({X(x):.3f},{Y(y):.3f}) {{{i}}};")
    s.append(rf"\fill[crimson] ({X(mid['x_m']):.3f},{Y(mid['y_m']):.3f}) circle (2pt);")
    s.append(r"\end{tikzpicture}")
    (OUT / "sekil_yerlesim.tex").write_text("\n".join(s), encoding="utf-8")


def effect_figure():
    colors = dict(zip(H.RF, ("teal", "olive", "amber", "orange", "crimson")))
    k = 0.42  # cm / sensör
    s = [r"\begin{tikzpicture}[x=1cm,y=1cm]",
         r"\definecolor{teal}{HTML}{14685C}\definecolor{olive}{HTML}{5A8F29}\definecolor{amber}{HTML}{C98A00}"
         r"\definecolor{orange}{HTML}{D9622B}\definecolor{crimson}{HTML}{B3261E}"]
    for v in range(0, 29, 4):
        s.append(rf"\draw[black!12] ({v*k:.2f},-0.2) -- ({v*k:.2f},5.2);")
        s.append(rf"\node[font=\scriptsize,below] at ({v*k:.2f},-0.2) {{{v}}};")
    s.append(rf"\draw[crimson,dashed] ({27*k:.2f},-0.2) -- ({27*k:.2f},5.2);")
    s.append(rf"\node[crimson,font=\scriptsize,above left] at ({27*k:.2f},5.15) {{sensörlerin yarısı (27)}};")
    for n, r in enumerate(rows("yaricap_etki_ozeti.csv")):
        y = 4.4 - n*1.0
        rf = int(r["R_f_m"])
        lo, med, mean, hi = (float(r[c]) for c in ("min_failed", "median_failed", "mean_failed", "max_failed"))
        s.append(rf"\node[font=\small\bfseries,anchor=east] at (-0.2,{y}) {{$R_f={rf}$\,m}};")
        s.append(rf"\draw[{colors[rf]},line width=4pt,opacity=0.55,line cap=round] ({lo*k:.2f},{y}) -- ({hi*k:.2f},{y});")
        s.append(rf"\fill[black!80] ({med*k-0.07:.2f},{y-0.15}) rectangle ({med*k+0.07:.2f},{y+0.15});")
        s.append(rf"\draw[black!80,fill=white,line width=0.8pt] ({mean*k:.2f},{y}) circle (2.6pt);")
        s.append(rf"\node[font=\scriptsize,anchor=west] at ({hi*k+0.2:.2f},{y}) {{{int(lo)}--{int(hi)}}};")
    s.append(rf"\node[font=\small] at ({14*k:.2f},-0.9) {{Arıza bölgesinde kalan sensör sayısı}};")
    s.append(r"\end{tikzpicture}")
    (OUT / "sekil_etki.tex").write_text("\n".join(s), encoding="utf-8")


TEMPLATE = r"""% !TeX program = pdflatex
\documentclass[11pt,a4paper]{article}
\usepackage[T1]{fontenc}
\usepackage[utf8]{inputenc}
\usepackage{lmodern,amsmath,booktabs,graphicx,tikz}
\usepackage[a4paper,margin=23mm]{geometry}
\usepackage{microtype}
\usepackage[hidelinks]{hyperref}
\input{glyphtounicode}
\pdfgentounicode=1
\renewcommand{\figurename}{Şekil}
\renewcommand{\tablename}{Tablo}
\setlength{\parindent}{0pt}
\setlength{\parskip}{6pt}
\setlength{\emergencystretch}{2em}
\renewcommand{\topfraction}{.90}
\renewcommand{\bottomfraction}{.85}
\renewcommand{\textfraction}{.06}
\newcommand{\dosya}[1]{\texttt{\detokenize{#1}}}
\title{Intel Berkeley sensör ağı\\\large Bölgesel arıza çalışması: hazırlık aşaması}
\author{Fatih Emre Yüce}
\date{Aralık 2026}
\begin{document}
\maketitle

\section{Kapsam}
Bu rapor, bölgesel arızalar altında ağ dayanıklılığını incelemeden önce istenen üç hazırlık adımını özetler: iki başlangıç ağının kurulması ve arıza öncesi ölçütlerinin kaydı, arıza yarıçaplarının incelenmesi ve arıza merkezi ızgarası ile senaryoların üretilmesi. Arıza sonrası simülasyon bu aşamada çalıştırılmadı. Hesaplamalar tam aritmetikle yapıldı. Eşik karşılaştırmaları \texttt{Decimal}, geometrik karşılaştırmalar \texttt{Fraction} ile gerçekleştirildi. Referans ölçütler ilk aşama çıktılarıyla satır satır eşleşti.

\section{Başlangıç ağları}
İki modelde de aynı 54 sensör kullanıldı. \textbf{Ölçülmüş graf}, ölçülmüş yönlü iletişim olasılıklarından \(P_{ij}\ge\tau\) kuralıyla kurulur. \textbf{Birim disk grafı}, aynı sensörlerin gerçek koordinatlarında \(d(i,j)\le r_c\) kuralıyla kurulur ve simetriktir. Eşikler ve yarıçaplar ilk aşamadakilerle aynıdır.

\begin{table}[htbp]\centering\small
\caption{Ölçülmüş yönlü graf, arıza öncesi ölçütler. Erişim, yönlü yolu bulunan sıralı sensör çiftlerinin payıdır.}
\begin{tabular}{rrrrrrrr}
\toprule
\(\tau\) & Yay & İzole & \shortstack{Zayıf\\bileşen} & \shortstack{Güçlü\\bileşen} & \shortstack{En büyük\\güçlü} & Erişim & \shortstack{Ort.\\hop}\\
\midrule
%%MEASURED%%
\bottomrule
\end{tabular}
\end{table}

\begin{table}[htbp]\centering\small
\caption{Birim disk grafı, arıza öncesi ölçütler. Yay sayısı iki yönü ayrı sayar.}
\begin{tabular}{rrrrrrr}
\toprule
\(r_c\) (m) & Yay & İzole & Bileşen & \shortstack{En büyük\\bileşen} & Erişim & \shortstack{Ort.\\hop}\\
\midrule
%%DISK%%
\bottomrule
\end{tabular}
\end{table}

Dikkat çeken noktalar:
\begin{itemize}
\item \(\tau=0{,}90\) ve \(1{,}00\) grafında hiç kenar yoktur. Arıza öncesinde zaten tamamen dağınık olduğu için bu iki eşikte arıza karşılaştırması bilgi taşımaz.
\item \(\tau=0{,}70\) grafı arıza öncesinde de çok parçalıdır (24 zayıf bileşen). Disk tarafında \(r_c=2\) m (kenarsız) ve \(r_c=4\) m (29 bileşen) için de aynısı geçerlidir.
\item Düşük eşiklerde 5 numaralı sensör hiçbir sensöre bağlı değildir. Bu yüzden ölçülmüş graf \(\tau\le0{,}30\) için bile iki zayıf bileşenlidir.
\item Disk grafı \(r_c\ge6\) m'de bağlantılıdır. Ölçülmüş graf, 5 numaralı sensör hariç, \(\tau\le0{,}30\) eşiğine kadar bağlantılıdır.
\end{itemize}

\section{Arıza yarıçapları}
Arıza bölgesi, merkezi \((x_f,y_f)\) ve yarıçapı \(R_f\) olan bir daire olarak tanımlandı:
\[
F(x_f,y_f,R_f)=\Bigl\{\,i:\sqrt{(x_i-x_f)^2+(y_i-y_f)^2}\le R_f\Bigr\}.
\]
Arıza yarıçapı \(R_f\) ile iletişim yarıçapı \(r_c\) birbirinden bağımsız parametrelerdir. \(R_f\in\{3,6,9,12,15\}\) m için etkilenen sensör sayısı, aşağıda tanımlanan 588 merkez üzerinden incelendi.

\begin{table}[htbp]\centering\small
\caption{Arıza bölgesinde kalan sensör sayısı (54 sensör, 588 merkez).}
\begin{tabular}{rrrrrrrr}
\toprule
\(R_f\) (m) & En az & Ortanca & Ortalama & En çok & \shortstack{Ort. etkilenen\\oran} & \shortstack{0 sensör etkilenen\\senaryo} & \shortstack{Farklı\\küme}\\
\midrule
%%RADIUS%%
\bottomrule
\end{tabular}
\end{table}

\begin{figure}[htbp]\centering
\input{sekil_etki.tex}
\caption{Yarıçapa göre etkilenen sensör sayısı. Çizgi en az--en çok aralığını, dolu kutu ortancayı, halka ortalamayı gösterir.}
\end{figure}

Gerekçe:
\begin{itemize}
\item \(R_f=3\) m çok hafiftir. Merkezlerin \%23,5'inde hiçbir sensör etkilenmez ve en kötü durumda bile yalnızca 3 sensör düşer. Tek sensör arızasına yakın bir alt sınır olarak tutulması makuldür.
\item \(R_f=15\) m ağın en fazla yarısını (27 sensör, 3 senaryo) etkiler. Neredeyse bütün sensörleri etkileyen bir yarıçap yoktur. Laboratuvar yaklaşık \(40\times30\) m olduğu için 15 m yarıçap (30 m çap) alanın büyük bölümünü kapsayabilecek en büyük değerdir.
\item \(R_f=6\), 9 ve 12 m ara düzeyleri etkiyi düzgün biçimde artırır.
\end{itemize}

\section{Merkez ızgarası ve senaryolar}
Sensör koordinatlarının kapsadığı dikdörtgen \(x\in[0{,}5;\,40{,}5]\) m, \(y\in[1;\,31]\) m aralığındadır. Izgara aralığı, en küçük arıza yarıçapının yarısını (\(3/2=1{,}5\) m) aşmayacak şekilde belirlendi. Dikdörtgenin kenarları ve köşeleri dahil olacak biçimde \(x\) ekseninde 27 aralık (yaklaşık 1,4815 m, 28 nokta), \(y\) ekseninde 20 aralık (1,5 m, 21 nokta) kullanıldı.

\begin{itemize}
\item \textbf{588 merkez} (\(28\times21\)), dört kenar ve köşeler dahil. Merkezler laboratuvarın ortasıyla sınırlı değildir.
\item \textbf{5 yarıçap \(\times\) 588 merkez = 2940 senaryo.}
\item Her senaryo için merkez, yarıçap, etkilenen sensör listesi, etkilenen sensör sayısı ve çalışır sensör sayısı (\(54-\)etkilenen) ayrı satırda kayıtlıdır (\dosya{senaryolar.csv}).
\end{itemize}

\begin{figure}[htbp]\centering
\input{sekil_yerlesim.tex}
\caption{Sensör yerleşimi, 588 merkez (gri noktalar) ve bir örnek merkez (kırmızı) çevresinde beş arıza yarıçapı. Koordinat başlangıcı sağ üsttedir, \(x\) sola, \(y\) aşağı artar.}
\end{figure}

\textbf{Hesaplama verimliliği.} 2940 senaryo yalnızca \textbf{1375 farklı arızalı sensör kümesi} üretir (\%46,8). Yarıçap bazında farklı küme sayıları \(R_f=3,6,9,12,15\) m için sırasıyla 123, 255, 326, 390 ve 404'tür. Simülasyonda her küme bir kez hesaplanıp sonuç aynı kümeyi veren tüm senaryolara dağıtılabilir. Senaryo ve merkez bilgisi korunur: \dosya{senaryolar.csv} içindeki \dosya{set_id}, \dosya{benzersiz_kumeler.csv} ile eşleşir. Boş küme de bir küme sayılır.

\section{Netleştirilmesi gereken noktalar}
\begin{enumerate}
\item \(\tau=0{,}90\), \(\tau=1{,}00\) ve \(r_c=2\) m ağları arıza öncesinde kenarsızdır. Simülasyonda dışarıda mı bırakılsın, yoksa referans olarak tutulup yalnızca raporlansın mı?
\item Merkezler yalnızca sensör dikdörtgeninin içinde seçildi. Dikdörtgenin dışında kalan ve yarıçapı kısmen içeri giren merkezler (ızgaranın \(R_f\) kadar genişletilmesi) istenirse eklenebilir.
\item Bu aşamada yalnızca 54 sensör vardır. Veri toplayıcının (sink) arıza modeline girip girmeyeceği simülasyon aşamasında netleştirilmelidir.
\end{enumerate}

\section{Dosyalar}
\dosya{csv/}: \dosya{referans_olculmus_graf.csv}, \dosya{referans_disk_graf.csv}, \dosya{merkezler.csv}, \dosya{senaryolar.csv}, \dosya{benzersiz_kumeler.csv}, \dosya{yaricap_etki_ozeti.csv}, \dosya{sensor_maruziyet.csv}, \dosya{protokol.json}. Rapor, \dosya{bolgesel_paketle.py} ile bu tablolardan yeniden üretilir.
\end{document}
"""


def write_report():
    layout_figure()
    effect_figure()
    text = (TEMPLATE.replace("%%MEASURED%%", measured_table()).replace("%%DISK%%", disk_table())
            .replace("%%RADIUS%%", radius_table()))
    (OUT / "rapor_hazirlik.tex").write_text(text, encoding="utf-8")
