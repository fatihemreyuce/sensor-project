# Sensör ağı duyarlılık analizi v5

Raporun PDF sürümü [rapor.pdf](rapor.pdf), TeXstudio ile açılabilir LaTeX kaynağı [rapor.tex](rapor.tex). Üretim ayarları, koordinat kuralları ve yerleşim tanımları [protokol.json](protokol.json) dosyasında.

ZIP'i tamamen çıkar ve [simulasyon.html](simulasyon.html) dosyasını doğrudan tarayıcıda aç. Kayıtlı bir seed ve arıza koşulu seçebilir, 11 iletişim yarıçapını deneyebilir, ağ ile kapsama haritasını görebilir ve küme-bootstrap eğrilerini karşılaştırabilirsin. HTML veriyi içerir ve çevrimdışı çalışır. PDF bağlantısını kullanmak için raporu HTML ile aynı klasörde bırak.

## Sonuç dosyaları

- `sonuclar/kritik_rc_ham.csv` 400 temel yerleşimin MST eşikleri ve 16, 20, 28 m tam erişim sonuçları.
- `sonuclar/kritik_rc_ozet.csv` Yöntem bazında ortalama, örneklem standart sapması, minimum, maksimum ve tam erişim sayısı.
- `sonuclar/ham_ariza.csv.gz` 352.000 değerlendirme. `case_id`, arıza türü, koşul/tekrar kimliği ve `rc_m` bir değerlendirmeyi tanımlar. `failed_ids` kayıtlı bir tabanlı sensör kimlikleridir. Boş hücreler tanımsız değerlerdir. `fully_connected_alive` 0/1, `delta_C_pp` yüzde puan, `*_pct` yüzde, `largest_component` sink dahil düğüm sayısıdır.
- `sonuclar/ariza_ozet.csv` 220 yöntem/arıza/yarıçap birleşimindeki ortalamalar, noktasal %95 küme-bootstrap aralıkları ve geçerli örneklem sayıları. Tam erişim ortalaması 0–1 aralığındadır.
- `sonuclar/kontrol_koordinatlari.csv` ve `kontrol_ozeti.csv` Mevcut ve sınırları dolduran üçgensel kafesler.
- `sonuclar/dogrulama.json` Girdi SHA-256 değerleri ve doğrulama sayıları.
- `grafikler/` Vektörel PDF eğrileri ve LaTeX tablo girdileri. Her arıza grafiği üç rastgele arıza olasılığını ve iki bölgesel arıza yarıçapını içerir.

## Yeniden üretim

Repo kökünde çalıştır. Windows'ta MiKTeX ve TeXstudio kullanılabilir. TeXstudio'da `v5/rapor.tex` dosyasını açıp PdfLaTeX ile derle.

```powershell
python -m pip install -r proje/requirements.txt
$env:OPENBLAS_NUM_THREADS = '1'
python v5/simulasyon.py
python v5/gorseller.py
python v5/web_paketle.py
Set-Location v5
pdflatex --enable-installer --interaction=nonstopmode --halt-on-error rapor.tex
pdflatex --enable-installer --interaction=nonstopmode --halt-on-error rapor.tex
```

Simülasyon, v4 raporunun sensör arızası analizi için kullandığı korunan `proje/veri/ariza_v3/` girdilerini okur. 28 m sonuçları kayıtlarla satır düzeyinde doğrulanır. v4'ün ayrı sink arızası deneyi kendi raporunda yer alır. LaTeX kaynakları, tablolar ve grafikler PDF'yi simülasyonu tekrar çalıştırmadan derlemek için yeterlidir.
