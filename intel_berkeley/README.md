# Intel Berkeley · gerçek ağ, ilk aşama

[PDF raporu](rapor.pdf) · [TeXstudio kaynağı](rapor.tex) · [Veri sözlüğü](veri_sozlugu.md)

[Simülasyon](simulasyon.html) dosyasını arşivden çıkarıp doğrudan tarayıcıda aç. İnternet gerekmez. Eşiği, yarıçapı ve sensör çiftini değiştirerek iki grafın kenarlarını ve en kısa yollarını yan yana inceleyebilirsin.

Arşivden çıkarılan klasörde Python 3.12 ve PdfLaTeX ile aşağıdaki komutları çalıştır. Kurulumdan sonraki tek komut ham dosya sağlama kontrolünü, analizi, testleri, ikinci koşu karşılaştırmasını, HTML ve PDF üretimini ve ZIP paketlemesini yapar.

~~~powershell
python -m pip install -r requirements.txt
python uret.py --tekrar
~~~

TeXstudio'da rapor.tex'i açıp PdfLaTeX ile de derleyebilirsin. Üretim komutu eksik ham dosyaları MIT sunucusundan indirir. --tekrar olmadan tek analiz koşusu yapılır. CSV, JSON ve GraphML çıktıları iki koşuda SHA-256 ile karşılaştırılır. PDF zaman damgaları bu doğrulamanın kapsamında değildir.

Ham dosyalar ham/ altında, sabit SHA-256 özetleri ve kaynak adresleri ham_kaynaklar.json dosyasındadır. Resmî sayfa veri kullanımına ve çoğaltılmasına izin verir ve yayımlanan çalışmada veri toplayıcılarına teşekkür edilmesini ister. Veri toplayıcıları Peter Bodik, Wei Hong, Carlos Guestrin, Sam Madden, Mark Paskin ve Romain Thibaux'ya teşekkür ederiz. [Resmî veri sayfası ve kullanım izni](https://db.csail.mit.edu/labdata/labdata.html)

Bu klasör, son makale paketinde ayrı bir gerçek veri çalışması olarak yer alacak. Sentetik kısım iki ayrı deneyden oluşur: v4 sink arızası ve v5 düşük iletişim yarıçapı ile üçgensel kafes kontrolü. v5 kaynak, rapor ve çıktıları v5/ klasöründe; v4'ün ayrı teslim arşivi ve raporu teslim/ klasöründe korunur. Gerçek olasılıklar Intel Lab'deki sabit sensör çiftlerine aittir. Vogel sentetik çalışmanın bir bileşenidir.
