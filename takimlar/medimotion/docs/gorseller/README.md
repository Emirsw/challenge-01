# Isı kaplamalı çukur örnekleri

Görseller fiziksel O1 kartında mevcut TIDL INT8 modeliyle üretildi. Web demosundaki `Model`, `detect_full_frame` ve `paint_detection_heat` kodları kullanıldı; gösterim eşiği 0,30'dur. Modelin ürettiği kutular, etiketler ve skorlar korunmuştur. Renkli kaplama kutu/skor görselleştirmesidir; nesnenin piksel maskesini veya modelin dikkat haritasını göstermez.

| Görsel | Özgün girdi | Kaynak |
|---|---|---|
| `cukur-isi-01.jpg` | `Japan_012740.jpg` / `test_000370_5bbb2795.jpg` | RDD2022 D40 |
| `cukur-isi-02.jpg` | `India_000781.jpg` / `test_000138_e576e57c.jpg` | RDD2022 D40 |
| `videodan-cukur-isi.jpg` | `yol-girdi-30fps.mp4`, sıfır tabanlı kare 69, 2,3 saniye | Karttaki kayıtlı yol videosu |

Fotoğraf kaynağı: Arya ve diğerleri, [RDD2022](https://doi.org/10.6084/m9.figshare.21431547.v1), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Bu türevlerde tespit kutusu, skor etiketi ve saydam renk kaplaması eklenmiştir; fotoğrafların boyutu değiştirilmemiştir.

Video karesi, mevcut web izleyicisinin bağlantısını kesmemek için aynı dosyadan ayrıca okunup aynı kart modeli/çizim koduyla işlendi. Kasis örneği kullanılmadı; seçilen karede modelin çukur sınıfı çıktıları bulunur. [Video kökeni](../../demo/yol-girdi-30fps.json) ve [video açıklaması](../../demo/README.md).

Bunlar seçilmiş görsel örneklerdir; 493 seti ve video için yeni bağımsız doğruluk kanıtı değildir. Video karesinde bağımsız kutu etiketleri bulunmadığından tespitin doğru olduğu bu örnekle doğrulanmış sayılmaz. Kaynak/çıktı SHA256 özetleri, gerçek kutular ve skorlar [üretim kaydındadır](kaynaklar.json).
