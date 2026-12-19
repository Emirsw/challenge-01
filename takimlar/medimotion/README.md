# MediMotion

T3 Gemstone O1 üzerinde yol kusuru tespiti ve açıkça etiketlenmiş sentetik IMU eşleştirme prototipi.

## Problem ve kullanım senaryosu

Acil sağlık hizmetlerinde hastanın sağlık kuruluşuna zamanında ve uygun koşullarda ulaştırılması önemlidir. Çukurlar, kasisler, yoğun trafik ve tekrarlayan dur-kalk hareketleri hem yolculuk süresini hem hasta taşıma konforunu etkileyebilir. MediMotion, güzergâh değerlendirmesine yol yüzeyinin durumunu ve araç içindeki sarsıntıyı da katmayı amaçlar.

Bu ihtiyaca ilişkin saha araştırmaları da yayımlanmıştır. 2025 tarihli bir gözlemsel çalışmada yenidoğan ambulanslarının 1.487 yolculuğunda gürültü ve titreşim izlenmiş; titreşim maruziyeti yolculukların %68’inde sağlıklı yetişkinler için rahatsız edici düzeyde sınıflandırılmıştır. Aynı hastaneler arasındaki 111 yolculuğun karşılaştırması da güzergâhlar arasında titreşim maruziyetinin değişebildiğini göstermiştir. [Çalışma: Using a novel smartphone app to track noise and vibration exposure during neonatal ambulance transport](https://pubmed.ncbi.nlm.nih.gov/39762002/)

Ambulansa entegre edilmesi hedeflenen sistem, yol görüntüsünde çukur, kasis ve araçları tespit eder. Araç tespitleri trafik yoğunluğu tahminine girdi sağlar. İvmeölçer ve jiroskop verileri yol kaynaklı sarsıntıları ve sürüş hareketlerini ayırt etmek için kullanılır. Görüntüdeki yol kusuru adayı ile sonradan algılanan darbenin zaman eşleşmesi, olay kaydına ve güzergâhların karşılaştırılmasına temel oluşturur. Çıkarım T3 Gemstone O1 üzerinde çevrimdışı çalışır.

Örneğin yenidoğan nakli yapacak bir ambulans ekibi yola çıkmadan önce iki güzergâhı değerlendirebilir. Sistem, yol görüntülerindeki çukur ve kasisleri, araç yoğunluğu tahminini ve yolculuk sırasında IMU’dan gelen sarsıntı olaylarını güzergâh kaydında birleştirir. Ekip, tahmini yolculuk süresini ve kaydedilen sarsıntı düzeyini birlikte inceleyerek uygun rotayı seçebilir.

## Donanım düzeneği

T3 Gemstone O1 Obsidian / TI AM67A, YOLOX ağı için TIDL INT8 kullanır. Bu teslimdeki demo girdisi karttaki kayıtlı yol videosudur; bilgisayar kartın çıktısını görüntüler. Arayüzdeki IMU eğrisi ve bu eğriyle kurulan eşleşmeler **sentetik senaryoya** aittir.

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

Varsayılan `test-seti/` artık **493 görüntü ve 1.030 kutu** içerir: 361 çukur görüntüsünde 655 kutu, 52 kasis görüntüsünde 57 kutu ve 80 araç görüntüsünde 318 kutu. Ana metrik çukur/kasis AP50 ortalamasıdır; mevcut takım betiği araç AP50 üretmez. Bu set önceden sürüm seçiminde kullanılmıştır; bağımsız nihai test değildir. [Veri kapsamı, kaynaklar ve denetim](test-seti/README.md). Önceki [sekiz görüntülük pilot](test-setleri/pilot8/README.md) değiştirilmeden korunur; varsayılan teste katılmaz. 493 görüntülük setin resmî kart koşusu aşağıdaki Sonuçlar bölümünde verilmiştir.

Canlı arayüzü mevcut kart ortamında açmak için, repo kökünden:

~~~bash
sudo bash -c 'source /opt/t3-edgeai-env && cd takimlar/medimotion && python3 -u src/canli_yol.py --host 0.0.0.0 --port 8765 --video demo/yol-girdi-pexels.mp4'
~~~

USB ağındaki tarayıcıdan [kart arayüzünü](http://192.168.7.2:8765/) açın ve tam kare modunu seçin. Varsayılan parçalı mod farklı bir çıkarım yoludur; bu belgedeki tam kare FPS'si parçalı moda veya tarayıcı akışına ait değildir. Ekrandaki **SENTETİK IMU** etiketi demo veri kaynağını belirtir. Terminalde `Ctrl+C` ile durdurulur.

## Model

- **Mimari/görev:** TI YOLOX-Nano-Lite, 416×416 BGR float32, ham 0–255 giriş; 0 çukur, 1 kasis, 2 araç.
- **Seçilen dosyalar:** [ONNX, checkpoint ve AM67A TIDL çıktıları](model/yolox/). ONNX/artifacts aynı paket olarak kullanılmalı; [SHA256 listesi](model/yolox/SHA256SUMS) korunmalı.
- **Çıkarım:** Geniş karelerde letterbox ve kareye ölçeklenmiş görünümler özgün koordinatlarda sınıf bazlı NMS ile birleştirilir. Kare görüntülerde bir çağrı vardır. Ağ TIDL'de; yeniden boyutlandırma, koordinat dönüşümü, NMS ve olay mantığı CPU'dadır. Her çağrıda gerçek TI alt grafik süreleri doğrulanır.
- **Eğitim:** İlk model 50 epoch, yeni ince ayar 12 epoch; yeni denemeler içinden geliştirme COCO AP'siyle 4. epoch seçildi. [Eğitim kaydı](model/yolox/training-record.json), [betikler ve ortam](training/README.md).
- **Veri:** RDD2022 D40, Speed Bump v3 ve COCO val2017 araç etiketleri. İlk notebook 4.984/996/666 görüntü oluşturuyordu. Yeniden ince ayar 4.991 eğitim ve 884 geliştirme görüntüsü kullandı. [Veri köken denetimi](docs/teslim-kanitlari/veri-koken-denetimi.json).
- **Metrik:** Ana metrik çukur ve kasis COCO AP50 değerlerinin eşit ortalamasıdır. Sınıf ve IoU≥0,50 kutu eşleşmesini ölçer. Değerlendirme skor tabanı 0,05; demo gösterim eşiği 0,30'dur. Araç AP50 ek tanıdır.
- **Derleme:** TI EdgeAI TIDL Tools 11_00_06_00, AM67A INT8; yalnız yeni eğitimden 40 görüntünün 62 görünümü ve 10 kalibrasyon turu. [Kalibrasyon kaydı](model/yolox/calibration-manifest.json). 251 ağ düğümü tek TIDL alt grafiğine derlendi.
- **Başlangıç/kaynaklar:** [TI YOLOX kodu](https://github.com/TexasInstruments/edgeai-yolox), [ilk ağırlık](https://software-dl.ti.com/jacinto7/esd/modelzoo/latest/models/vision/detection/coco/edgeai-yolox/yolox_nano_ti_lite_26p1_41p8_checkpoint.pth), [RDD2022](https://doi.org/10.6084/m9.figshare.21431547.v1), [Speed Bump v3](https://universe.roboflow.com/road-safety/speed-bump-tonyt/dataset/3), [COCO](https://cocodataset.org/#download).

## Sonuçlar

Kullanıcının paylaştığı resmî yürütücü çıktısına göre, 19 Aralık 2026 tarihli koşu `ea6996561edbcec34139654a2acee8747f6ab7a5` commit'ini, commit dışı değişiklik olmadan **493 görüntü** üzerinde başarıyla değerlendirdi. `sudo python3 olcum/calistir.py --takim medimotion` yürütücüsü kurulum aşamasını tamamladı; değerlendirme internetsiz, root yetkisiyle ve TIDL kullanılarak çalıştı. Ortam Ubuntu 24.04 LTS, Python 3.12.3 ve EdgeAI 11.0'dır.

- **Çukur/kasis mAP50:** 0,6323
- **Çukur AP50:** 0,4017
- **Kasis AP50:** 0,8629
- **İşlem FPS:** 25,93
- **Ortalama işlem gecikmesi:** 38,57 ms
- **p95 işlem gecikmesi:** 67,32 ms
- **TIDL çağrısı:** 597

FPS, `1000 / ortalama işlem süresi (ms)` olarak hesaplanır; önişleme, ağ çağrıları ve son işlemeyi kapsar. Görüntü dosyası okuma ve tarayıcı gösterimi bu süreye dahil değildir. Bu koşu tek bir kart ölçümüdür; 493 setinin daha önce sürüm seçiminde kullanılmış olması nedeniyle bağımsız nihai test sayılmaz. [Veri kapsamı ve sınırlamalar](test-seti/README.md), [önceki ayrıntılı karşılaştırma](docs/teslim-karari.md).

## Demo videosu

[Mevcut MediMotion tanıtım videosu](https://youtu.be/3Cb6dlD65SA)

## Bu yarışmadaki katkı

Proje bu yarışma için geliştirilmiştir. Teslimde üç sınıflı YOLOX ince ayarı, AM67A/TIDL INT8 dosyaları, en-boy oranına duyarlı ortak çıkarım, çözünürlüğe uyarlanan pencere yolu, kaynak etiketi görünür sentetik IMU demosu ve tekrarlanabilir ölçüm kayıtları bulunur. Bu incelemede yeni model eğitilmedi veya derlenmedi; mevcut iki sürüm karşılaştırıldı, belgeler ve teslim kopyası hazırlandı.

## Kullanılan yapay zekâ araçları

Codex, önceki veri hazırlama, IMU/kalibrasyon geliştirmesi, model aktarımı ve testlerde; bu teslim incelemesinde karşılaştırma, veri köken denetimi ve dokümantasyonda kullanıldı. Claude, ilk görüntü parçaları denemesinde kullanıldı. AI çıktıları doğrulanmış ölçümlerin yerine geçirilmedi.

## Takım ve lisans

- **Takım:** MediMotion; **takım kaptanı:** Emirsw. Üye/forum üyeliği, varsa lise danışmanı ve onay koşulları ekip tarafından teyit edilmelidir; bu incelemede doğrulanmadı.
- **Proje lisansı:** [MIT](LICENSE). Veri ve hazır model hakları bu lisansla otomatik değişmez.
- **Kod/kütüphaneler:** [TI edgeai-yolox Apache-2.0](https://github.com/TexasInstruments/edgeai-yolox), [ONNX Runtime MIT](https://github.com/microsoft/onnxruntime/blob/main/LICENSE), [OpenCV](https://opencv.org/license/), [NumPy](https://numpy.org/doc/stable/license.html), [pycocotools](https://github.com/ppwwyyxx/cocoapi/blob/master/license.txt).
- **Veri:** RDD2022 ve Speed Bump v3 CC BY 4.0; [COCO etiketleri/görüntü koşulları](https://cocodataset.org/#termsofuse), [493 setinin kaynak ve lisans denetimi](test-seti/README.md), [pilot atıfları ve ayrı lisansları](test-setleri/pilot8/README.md). COCO görsellerinde NC/ND koşulları bulunur; dosya bazlı atıf ve yeniden dağıtım denetimi tamamlanmadan yayın yapılmamalıdır.
- İlk TI checkpoint dosyasına özgü yeniden dağıtım lisansı, tüm görsel hakları ve demo kişisel veri kontrolleri bu incelemede kesinleştirilmedi; [teslim denetimindeki](docs/teslim-denetimi.md) açık maddeler yayımdan önce tamamlanmalıdır.
