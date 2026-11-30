# Intel Lab veri sözlüğü

## Ham dosyalar

Bütün metin alanları boşluk ayrımlı ve başlıksızdır. data.txt.gz resmî gzip dosyasıdır. lab.png resmî plan çizimidir.

| Dosya | Sütun sırası ve türler | Birimler ve yorum |
|---|---|---|
| mote_locs.txt | mote_id (int), x (real), y (real) | Metre. 1–54, 54 eşsiz koordinat. Başlangıç üst sağ. Plandaki kimliklerle eşleştirilerek +x sol, +y aşağı yönünde belirlendi. |
| data.txt.gz | date (ISO tarih), time (saat ve kesirli saniye), epoch (int), mote_id (int), temperature (real), humidity (real), light (real), voltage (real) | Sırasıyla °C, bağıl nem %, lux ve V. Zaman dilimi kaynakta belirtilmiyor. Epoch sensör içi sıra numarasıdır. |
| connectivity.txt | sender_id (int), receiver_id (int), probability (real) | Tüm toplama dönemi için ortalama mesaj ulaşma olasılığı, 0–1. Kaynaktaki 0 değeri kaydedilmiş sıfırdır. 0 31 satırının olasılığı eksiktir. |

Okuma denetiminde beklenen ilk dört alanı ayrıştırılamayan satırlar ayrı sayılır. Kısa satırlarda ölçüm alanları yalnızca dosyadaki konumlarına göre sayılır. Bir boşluk ayrımlı satırda ortadan eksik bir alanın özgün konumu geri kazanılamaz. Yinelenen satır sayısı ham baytların birebir eşitliğine dayanır. Yinelenen (mote_id, epoch), ilk kayıttan sonraki her oluşumu kapsar. İç epoch boşluğu, sensörün gözlenen min–maks epoch aralığı içindeki eksik sıra numarasıdır. Tutarsız değerler ve 1–54 dışındaki kimlikler ham dosyada korunur. Graf sensör listesi koordinat dosyasından gelir.

## Türetilen dosyalar

| Dosya | İçerik |
|---|---|
| veri_denetimi.json | Kaynak özetleri, kayıt denetimi, tarih aralığı, matris eksikleri, kaydedilmiş sıfırlar ve betimsel istatistikler. |
| konumlar.csv, mekansal_yogunluk.csv | ID ve metrik koordinatlar. İkinci dosya başlangıca hizalanmış 10×10 m kutu sayımları. Kutular yarı açık ve duvar alanına göre normalize edilmemiştir. |
| olas_sayisal_matrisi.csv | 54 satır ve 54 alıcı sütunu. İlk alan göndericidir. Boş hücre olasılık kaydı yok demektir. Öz döngüler kaynakla uyumlu biçimde matriste korunur. |
| haric_dugum_baglantilari.csv, baglanti_bozuk_satirlar.csv | 1–54 dışında bir uç içeren geçerli kayıtlar ve hatalı ham satırlar. |
| yonlu_ag.graphml, yonlu_kenarlar.csv | 54 sensör, kayıtlı öz döngüsüz yönlü çiftler ve P ağırlıkları. Ağırlığı 0 olan kayıt da saklanır. Bir iletişim grafında kullanılabilir kenarlar pozitif eşikle belirlenir. |
| esik_ozeti.csv | Her tau için düğüm, kenar, zayıf ve güçlü bileşen sayıları, en büyük bileşenler, yönlü erişilebilir çiftler, karşılıklı olmayan kenarlar ve kritik düğüm kimlikleri. |
| esik_dugumleri.csv | Her düğümün giriş/çıkış derecesi, zayıf/güçlü bileşen üyeliği, giriş/çıkış yönlü erişim sayısı ve kesme göstergeleri. Bileşenler büyüklük azalan, eşitlikte en küçük ID artan sırada numaralanır. |
| yonlu_uzaklik_hop.csv | Her eşik ve sıralı, farklı düğüm çifti için en kısa yolun atlama sayısı. Boş değer eşik grafında erişilemez demektir. |
| okuma_sensor_ozeti.csv | 1–54 için ayrıştırılabilir okuma, benzersiz epoch ve iç epoch boşluğu. |
| mesafe_olasilik.csv, disk_uyusmazlik_ornekleri.csv | Ölçümü bulunan yönlü çiftler için Öklid uzaklığı ve P. Örnek tablosu %20 eşiğinde en kısa düşük olasılıklı ve en uzun eşik üstü bağlantıları sıralar. |
| disk_karsilastirma.csv | Aynı koordinatlar ve bilinen yönlü çiftlerde eşik–yarıçap ızgarasının TP/FP/FN/TN, kesinlik, duyarlılık ve Jaccard değerleri. Sıfır paydalı oranlar boş. |
| disk_topoloji.csv | Her yarıçapta simetrik geometrik grafın iki yöndeki kenar sayısı, bileşen yapısı ve sıralı çift erişimi. |
| tekrar_gruplari.csv | Ayrıştırılabilir mote–epoch tekrar anahtarları, satır ve fazla satır sayıları, farklı zaman ve ölçüm dizileri ve eksiksiz diziler arası çelişki göstergesi. Satırlar tekilleştirilmez. |
| sink_dahil_ag.graphml | 54 koordinatlı sensör ve koordinatı bilinmeyen veri toplayıcı 0. Toplayıcıya ölçülmüş giriş kenarları eklenir. |
| sink_kayit_durumu.csv | Ölçülmüş sensör→0 kayıtları ve 0→31 için boş olasılık ile unmeasured durumu. |
| sink_esik_ozeti.csv, sink_hop.csv | Eşiğe göre sink erişimi özeti ve sensör başına en kısa atlama sayısı. Boş atlama erişilemez anlamındadır. |
| sink_maximin.csv | Sensör başına en yüksek darboğaz değeri ve bir tanık yol. Sıfır, pozitif eşikte erişim olmadığını ifade eder. |
