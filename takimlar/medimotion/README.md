# MediMotion

T3 Gemstone O1 üzerinde yol kusuru tespiti ve açıkça etiketlenmiş sentetik IMU eşleştirme prototipi.

## Problem ve kullanım senaryosu

Hedef, ambulans güzergâhlarını yol yüzeyi ve sarsıntı açısından incelemeye yardımcı olmaktır. Bu teslimde ölçülen görev yol görüntülerinden **çukur ve kasis kutularını tespit etmektir**. Araç tespit başlığı da ek karşılaştırmada ölçüldü. Gerçek ambulans sürüşü, hasta konforu, rota optimizasyonu, trafik yoğunluğu doğruluğu ve gerçek sürüşte sensör füzyonu başarımı ölçülmedi.

**Teslim seçimi: yeni kasis sürümü.** Kaynak örtüşmesi azaltılmış tanı alt kümesinde iki yol sınıfının AP50'si yükseldi; pilot kazancı tekrarlandı. Toplam 666 testindeki kasis gerilemesi ve işlem hızı kaybı korunarak raporlandı. [Karar, karşılaştırma ve sınırlamalar](docs/teslim-karari.md).

**493 ve 666 iç verileri bu teslim sürümünün seçiminde kullanıldı.** Bu sonuçlar seçim sonrası bağımsız nihai doğrulama değildir. Sekiz görüntülük pilot da daha önce incelendi; yeni kör test olarak sunulmuyor. Seçimden sonra bağımsız bir saha/nihai test yapılmadı.

## Donanım düzeneği

T3 Gemstone O1 Obsidian / TI AM67A, YOLOX ağı için TIDL INT8 kullanır. Bu teslimdeki demo girdisi karttaki kayıtlı yol videosudur; bilgisayar kartın çıktısını görüntüler. Arayüzdeki IMU eğrisi ve bu eğriyle kurulan eşleşmeler **sentetik senaryoya** aittir. Daha önceki gerçek ICM-20948 kayıtları ayrı geliştirme belgelerindedir; bunlar güncel demodaki eğrinin canlı sensör kaydı olduğu anlamına gelmez.

## Kurulum ve çalıştırma

Jürinin referansı Ubuntu 22.04 Minimal v2026.1 + `t3-gem-o1-edgeai 11.0`'dır. Bu teslim adayı **Ubuntu 24.04 / Python 3.12 / EdgeAI 11.0** kartında ölçüldü; Ubuntu 22.04'te temiz kurulum henüz doğrulanmadı. Bu inceleme sırasında paket, sürücü veya işletim sistemi kurulmadı.

Tam yarışma reposunun kökünde, hazır referans ortam için resmî komut:

~~~bash
sudo python3 olcum/calistir.py --takim medimotion
~~~

Bu resmî yürütücü takım bağımlılıklarını kendi ortamına hazırlar ve değerlendirmeyi varsayılan olarak internetsiz çalıştırır. Model/TIDL dosyaları yereldir; çalışma anında indirme gerekmez. `requirements.txt` kartın TI ONNX Runtime paketini genel CPU paketiyle değiştirmez.

Mevcut bağımlılıkları hazır kartta kurulum yapmadan aynı takım değerlendirmesini çalıştırmak için, repo kökünden:

~~~bash
sudo bash -c 'source /opt/t3-edgeai-env && unshare --net -- python3 takimlar/medimotion/src/degerlendir_tam.py --test-seti takimlar/medimotion/test-seti --sonuc /tmp/medimotion-sonuc.json'
~~~

Bu ikinci komut yalnız takımın değerlendirme kodunu ağ yalıtımıyla çalıştırır; resmî yürütücünün kurulum, sanal ortam ve commit kaydı adımlarını çalıştırmaz. ABBA karşılaştırması da mevcut paketlerle ayrı test betiğinde yapıldı.

Canlı arayüzü mevcut kart ortamında açmak için, repo kökünden:

~~~bash
sudo bash -c 'source /opt/t3-edgeai-env && cd takimlar/medimotion && python3 -u src/canli_yol.py --host 0.0.0.0 --port 8765 --video demo/yol-girdi-pexels.mp4'
~~~

USB ağındaki tarayıcıdan [kart arayüzünü](http://192.168.7.2:8765/) açın ve tam kare modunu seçin. Varsayılan parçalı mod farklı bir çıkarım yoludur; bu belgedeki tam kare FPS'si parçalı moda veya tarayıcı akışına ait değildir. Ekrandaki **SENTETİK IMU** etiketi demo veri kaynağını belirtir. Terminalde `Ctrl+C` ile durdurulur.

## Model

- **Mimari/görev:** TI YOLOX-Nano-Lite, 416×416 BGR float32, ham 0–255 giriş; 0 çukur, 1 kasis, 2 araç.
- **Seçilen dosyalar:** [ONNX, checkpoint ve AM67A TIDL çıktıları](model/yolox/). ONNX/artifacts aynı paket olarak kullanılmalı; [SHA256 listesi](model/yolox/SHA256SUMS) korunmalı.
- **Çıkarım:** Geniş karelerde letterbox ve kareye ölçeklenmiş görünümler özgün koordinatlarda sınıf bazlı NMS ile birleştirilir. Kare görüntülerde bir çağrı vardır. Ağ TIDL'de; yeniden boyutlandırma, koordinat dönüşümü, NMS ve olay mantığı CPU'dadır. Her çağrıda gerçek TI alt grafik süreleri doğrulanır.
- **Eğitim:** İlk model 50 epoch, yeni ince ayar 12 epoch; yeni denemeler içinden geliştirme COCO AP'siyle 4. epoch seçildi. Seçilen modelin tüm sınıfları kapsayan geliştirme COCO AP'sinin başlangıçtan daha yüksek olduğu iddia edilmiyor. [Eğitim kaydı](model/yolox/training-record.json), [betikler ve ortam](training/README.md).
- **Veri:** RDD2022 D40, Speed Bump v3 ve COCO val2017 araç etiketleri. İlk notebook 4.984/996/666 görüntü oluşturuyordu. Yeniden ince ayar 4.991 eğitim ve 884 geliştirme görüntüsü kullandı. **İlk eğitim/test ayrımında kopya ve kaynak varyantı örtüşmesi bulundu**; 666 sonucu bağımsız saha doğruluğu değildir. [Veri köken denetimi](docs/teslim-kanitlari/veri-koken-denetimi.json).
- **Metrik:** Ana metrik çukur ve kasis COCO AP50 değerlerinin eşit ortalamasıdır. Sınıf ve IoU≥0,50 kutu eşleşmesini ölçer. Değerlendirme skor tabanı 0,05; demo gösterim eşiği 0,30'dur. Araç AP50 ek tanıdır; ana jüri metriğine eklenmedi.
- **Derleme:** TI EdgeAI TIDL Tools 11_00_06_00, AM67A INT8; yalnız yeni eğitimden 40 görüntünün 62 görünümü ve 10 kalibrasyon turu. [Kalibrasyon kaydı](model/yolox/calibration-manifest.json). 251 ağ düğümü tek TIDL alt grafiğine derlendi.
- **Başlangıç/kaynaklar:** [TI YOLOX kodu](https://github.com/TexasInstruments/edgeai-yolox), [ilk ağırlık](https://software-dl.ti.com/jacinto7/esd/modelzoo/latest/models/vision/detection/coco/edgeai-yolox/yolox_nano_ti_lite_26p1_41p8_checkpoint.pth), [RDD2022](https://doi.org/10.6084/m9.figshare.21431547.v1), [Speed Bump v3](https://universe.roboflow.com/road-safety/speed-bump-tonyt/dataset/3), [COCO](https://cocodataset.org/#download).

## Sonuçlar

**Sabit sekiz görüntülük pilot:** eski resmî yürütücü koşusunda yeni sürüm mAP50 **0,4409**, çukur AP50 **0,4059**, kasis AP50 **0,4760**, **15,15 FPS**, ortalama **66,01 ms**, p95 **75,22 ms** verdi. Ham sonuç [burada](docs/olcumler/kasis-v2-juri-sonra.json). Bu önceki koşu ile aşağıdaki ortak karşılaştırma düzeneğinin FPS değerleri farklı protokollerdir.

19 Aralık 2026'da aynı fiziksel kart, mevcut paketler, internetsiz çalışma, üç ısınma karesi ve **ana–kasis–kasis–ana** sırasıyla yapılan iki tekrar:

| Veri / ana metrik | Ana sürüm | Seçilen kasis sürümü |
|---|---:|---:|
| 666 iç test, yol mAP50 | 0,6496 | 0,6502 |
| 493 örtüşmesi azaltılmış tanı alt kümesi, yol mAP50 | 0,6139 | 0,6323 |
| 8 görüntülük pilot, yol mAP50 | 0,1353 | 0,4409 |
| 666 iç test, işlem FPS ortalaması | 51,30 | 27,51 |
| Pilot, işlem FPS ortalaması | 47,17 | 15,81 |
| Etiketsiz örnek video, işlem FPS ortalaması | 41,41 | 14,86 |

666 setinde kasis AP50 **0,9209 → 0,8993 geriledi**; toplam mAP neredeyse aynı kaldı. 493 alt kümede kasis **0,8491 → 0,8629**, çukur **0,3787 → 0,4017** oldu. 493 alt küme sonradan yalnız kaynak/kopya ölçütüyle çıkarılmış bir tanıdır; yeni bağımsız saha testi veya istatistiksel üstünlük kanıtı değildir. Pilot da yalnız üç kasis kutusu içerir.

İşlem FPS'si önişleme + bütün ağ çağrıları + son işlemeyi kapsar; dosya/video okuma, tarayıcı yayını ve IMU işlemesi hariçtir. Mevcut örnek klip **1280×720, 38 kare, 3 FPS**'tir. Akış kaynak hızına göre zamanlandığından **tam kare modunda da bu kaynağın gösterimi en fazla 3 FPS'tir**; işlem FPS'si gösterim akıcılığı değildir. Yüksek FPS kaynakta uçtan uca akış hızı ölçülmedi. Videoda kutu etiketleri olmadığından doğruluk verilmedi; 30 FPS canlı kamera, kamera–olay uçtan uca gecikmesi veya bağımsız füzyon başarımı iddia edilmiyor. [Sınıf tablosu, tekrar aralıkları ve yöntem](docs/teslim-karari.md).

## Demo videosu

[Mevcut MediMotion tanıtım videosu](https://youtu.be/3Cb6dlD65SA). Bu incelemede videonun tamamı, 30–90 saniye koşulu ve seçilen sürümle eşleşmesi doğrulanmadı; güncel teslim kanıtı olarak otomatik onaylanmıyor. `demo/yol-girdi-pexels.mp4` yalnız örnek girdidir. Seçilen sürümle kesintisiz demo kaydı ve kontrol sırası [teslim planında](docs/yayin-plani.md) verilmiştir.

## Bu yarışmadaki katkı

Proje bu yarışma için geliştirilmiştir. Teslimde üç sınıflı YOLOX ince ayarı, AM67A/TIDL INT8 dosyaları, en-boy oranına duyarlı ortak çıkarım, çözünürlüğe uyarlanan pencere yolu, kaynak etiketi görünür sentetik IMU demosu ve tekrarlanabilir ölçüm kayıtları bulunur. Bu incelemede yeni model eğitilmedi veya derlenmedi; mevcut iki sürüm karşılaştırıldı, belgeler ve teslim kopyası hazırlandı.

## Kullanılan yapay zekâ araçları

Codex, önceki veri hazırlama, IMU/kalibrasyon geliştirmesi, model aktarımı ve testlerde; bu teslim incelemesinde karşılaştırma, veri köken denetimi ve dokümantasyonda kullanıldı. Claude, ilk görüntü parçaları denemesinde kullanıldı. AI çıktıları doğrulanmış ölçümlerin yerine geçirilmedi.

## Takım ve lisans

- **Takım:** MediMotion; **takım kaptanı:** Emirsw. Üye/forum üyeliği, varsa lise danışmanı ve onay koşulları ekip tarafından teyit edilmelidir; bu incelemede doğrulanmadı.
- **Proje lisansı:** [MIT](LICENSE). Veri ve hazır model hakları bu lisansla otomatik değişmez.
- **Kod/kütüphaneler:** [TI edgeai-yolox Apache-2.0](https://github.com/TexasInstruments/edgeai-yolox), [ONNX Runtime MIT](https://github.com/microsoft/onnxruntime/blob/main/LICENSE), [OpenCV](https://opencv.org/license/), [NumPy](https://numpy.org/doc/stable/license.html), [pycocotools](https://github.com/ppwwyyxx/cocoapi/blob/master/license.txt).
- **Veri:** RDD2022 ve Speed Bump v3 CC BY 4.0; [COCO etiketleri/görüntü koşulları](https://cocodataset.org/#termsofuse), [pilot atıfları ve ayrı lisansları](test-seti/README.md).
- İlk TI checkpoint dosyasına özgü yeniden dağıtım lisansı, tüm görsel hakları ve demo kişisel veri kontrolleri bu incelemede kesinleştirilmedi; [teslim denetimindeki](docs/teslim-denetimi.md) açık maddeler yayımdan önce tamamlanmalıdır.
