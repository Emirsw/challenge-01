# MediMotion

Uç yapay zekâ ve sensör füzyonuyla ambulans güzergâhlarının trafik ve sarsıntı açısından analizi.

## Problem ve kullanım senaryosu

Acil sağlık hizmetlerinde hastanın sağlık kuruluşuna zamanında ve uygun koşullarda ulaştırılması önemlidir. Çukurlar, kasisler, yoğun trafik ve tekrarlayan dur-kalk hareketleri hem yolculuk süresini hem hasta taşıma konforunu etkileyebilir. MediMotion, güzergâh değerlendirmesine yol yüzeyinin durumunu ve araç içindeki sarsıntıyı da katmayı amaçlar.

Bu ihtiyaca ilişkin saha araştırmaları da yayımlanmıştır. 2025 tarihli bir gözlemsel çalışmada yenidoğan ambulanslarının 1.487 yolculuğunda gürültü ve titreşim izlenmiş; titreşim maruziyeti yolculukların %68’inde sağlıklı yetişkinler için rahatsız edici düzeyde sınıflandırılmıştır. Aynı hastaneler arasındaki 111 yolculuğun karşılaştırması da güzergâhlar arasında titreşim maruziyetinin değişebildiğini göstermiştir. Bu bulgular ambulans taşımacılığındaki titreşim konusunun araştırıldığını gösterir; MediMotion’ın klinik yararını veya hasta sonuçlarını kanıtlamaz. [Çalışma: Using a novel smartphone app to track noise and vibration exposure during neonatal ambulance transport](https://pubmed.ncbi.nlm.nih.gov/39762002/)

Ambulansa entegre edilmesi hedeflenen sistem, yol görüntüsünde çukur, kasis ve araçları tespit eder. Araç tespitleri trafik yoğunluğu tahminine girdi sağlar. İvmeölçer ve jiroskop verileri yol kaynaklı sarsıntıları ve sürüş hareketlerini ayırt etmek için kullanılır. Görüntüdeki yol kusuru adayı ile sonradan algılanan darbenin zaman eşleşmesi, olay kaydına ve güzergâhların karşılaştırılmasına temel oluşturur. Çıkarım T3 Gemstone O1 üzerinde çevrimdışı çalışır.

Görüntü modeli fiziksel kartta fotoğraflar ve kayıtlı yol videolarıyla denendi. Dahili IMU’dan gerçek masaüstü verisi alındı ve sensör kalibre edildi. Görüntü–darbe eşleştirmesi sentetik IMU senaryosuyla denendi. Ambulans üzerinde trafik yoğunluğu, dur-kalk hareketleri ve sarsıntının birleşik güzergâh ölçümü saha doğrulaması gerektiriyor.

## Donanım düzeneği

T3 Gemstone O1 Obsidian, görüntü işlemeyi ve AM67A üzerindeki TIDL çıkarımını yürütür. Kartın dahili ICM-20948 ivmeölçer ve jiroskobu /dev/spidev0.3 üzerinden okunur. Mevcut demoda giriş karttaki kayıtlı yol videosudur. Araç üstü kamera hedef saha düzeneğinin parçasıdır. Bilgisayar USB ağı üzerinden kartın ürettiği akışı gösterir.

## Kurulum ve çalıştırma

Referans ortam T3 Gemstone OS Minimal v2026.1 (Ubuntu 22.04) ve t3-gem-o1-edgeai 11.0. Fiziksel test kartında Ubuntu 24.04 ve Edge AI 11.0 ile çıkarım doğrulandı. Kartta NumPy, OpenCV ve TI ONNX Runtime sistem ortamından gelir. Kurulumdan sonra jüri betiği yerel model ve test dosyalarıyla çevrimdışı çalışır. Yürütücüde varsayılan değerlendirme sınırı 1.800 saniye, kurulum adımı sınırı 3.600 saniyedir.

Kartta repo kökünden çalıştırın. Örnek yol videosu `takimlar/medimotion/demo/yol-girdi-pexels.mp4` içindedir. Bu Pexels videosu örnek girdidir; demo kayıt videosu değildir. Arayüz, model kutularını ve zaman eşleşmeli sentetik sarsıntı senaryosunu gösterir. Kartta Edge AI çalışma ortamı ve TIDL için yönetici yetkisi gerekir.

~~~bash
python3 -m pip install -r requirements.txt
sudo bash -c 'source /opt/t3-edgeai-env && cd takimlar/medimotion && python3 -u src/canli_yol.py --host 0.0.0.0 --port 8765 --video demo/yol-girdi-pexels.mp4'
~~~

USB ağına bağlı bilgisayarda [http://192.168.7.2:8765/](http://192.168.7.2:8765/) adresini açıp **Başlat** düğmesine tıklayın. Video üstte, çukur/kasis tespitleri ve sentetik ivme grafiği altta görünür. Darbe anı bir görüntü tespitiyle zaman bakımından eşleşirse füzyon olayı listelenir. Ekrandaki IMU verisi sentetiktir; gerçek kart sensörü ölçümü değildir. Durdurmak için kart terminalinde `Ctrl+C` kullanın.

Resmî ölçüm komutunu repo kökünden çalıştırın.

~~~bash
sudo python3 olcum/calistir.py --takim medimotion
~~~

Masaüstünde yalnız CPU ile biçim kontrolü için takım dizininde bağımlılıkları kurup aşağıdaki komutu çalıştırın. CPU sonucu TIDL INT8 ile farklı olabilir.

~~~bash
python3 -m pip install -r requirements.txt
python3 src/degerlendir_tam.py --cpu --test-seti test-seti --sonuc cpu-sonuc.json
~~~

## Model

- **Mimari ve görev:** TI YOLOX-Nano-Lite, 416 × 416 piksel, nesne tespiti. Sınıflar sırasıyla çukur, kasis ve araç.
- **Model biçimi ve dosyaları:** ONNX, en iyi PyTorch eğitim ağırlığı, TIDL yapılandırması ve AM67A INT8 çıktıları. Dosya özeti listesi aynı dizinde. [Model dosyaları](model/yolox/)
- **Başarım metriği:** Çukur ve kasis için mAP@0.5. Hem sınıfı hem kutunun etiketle örtüşmesini ölçer. Araç sınıfı trafik analizi için tasarlanmıştır. Hız ve gecikme ayrıca raporlanır.
- **Eğitim verisi:** RDD2022 D40 çukur etiketleri (Pascal VOC XML), Roboflow Speed Bump v3 kasis etiketleri (YOLOv8) ve COCO 2017 val2017 otomobil, motosiklet, otobüs ve kamyon etiketleri (COCO JSON). Birleşik COCO verisi 4.984 eğitim, 996 doğrulama ve 666 iç test görselinden oluştu. [RDD2022](https://doi.org/10.6084/m9.figshare.21431547.v1) · [Speed Bump v3](https://universe.roboflow.com/road-safety/speed-bump-tonyt/dataset/3) · [COCO 2017](https://cocodataset.org/#download) · [COCO kullanım koşulları](https://cocodataset.org/#termsofuse)
- **Jüri test verisi:** Farklı kaynaklardan 8 pilot fotoğraf ve elle çizilmiş 8 COCO kutusu. İki negatif kare gölge, çatlak ve rögar kapağı içerir. [Test seti ve kaynakları](test-seti/README.md)
- **Eğitim:** Kaggle’da Tesla T4 ile 50 epoch, 16 görüntülük batch ve karma hassasiyetle ince ayar yapıldı. En iyi doğrulama ağırlığı ONNX’e aktarıldı. [Veri hazırlama betiği](training/veri_hazirla.py)
- **Hızlandırıcıya derleme:** TI EdgeAI TIDL Tools 11_00_06_00 ile x86 Linux’ta AM67A için INT8 derleme yapıldı. [TI araçları](https://github.com/TexasInstruments/edgeai-tidl-tools)
- **TIDL ve CPU görevleri:** Kart günlüğünde 251/251 ONNX düğümü tek TIDL alt grafiğinde çalıştı. Video okuma, boyutlandırma, kutu koordinatlarının dönüşümü ve olay eşleştirme CPU’da yürütülür. Canlı video gösterimindeki parçalı mod ayrıca pencereler arası kutuları birleştirir.
- **Başlangıç modeli:** COCO ön eğitimli TI YOLOX-Nano-Lite. YOLOX uygulama kodu Apache-2.0 lisanslıdır. Başlangıç ağırlığının dosyaya özgü lisans beyanı ayrıca doğrulanmalı. [TI kodu ve lisansı](https://github.com/TexasInstruments/edgeai-yolox) · [Başlangıç ağırlığı](https://software-dl.ti.com/jacinto7/esd/modelzoo/latest/models/vision/detection/coco/edgeai-yolox/yolox_nano_ti_lite_26p1_41p8_checkpoint.pth)

## Sonuçlar

15 Aralık 2026’da fiziksel O1’de Ubuntu 24.04 ve Edge AI 11.0 ile 666 görsellik iç test seti tam kare olarak TIDL INT8 üzerinde yeniden ölçüldü. Skor eşiği 0,05, değerlendirme IoU eşiği 0,50 idi. Her görselde bir TIDL çağrısı doğrulandı. [Kartın ürettiği 666 görsellik sonuç dosyası](docs/olcumler/ic-test-666-tam-kare-sonuc.json)

| Ölçüm | Değer |
|---|---:|
| mAP@0.5 (çukur, kasis) | **0,650** |
| Çukur AP@0.5 / kasis AP@0.5 | 0,378 / 0,921 |
| FPS | 47,86 |
| Gecikme ortalama / p95 (ms) | 20,9 / 24,2 |

Repodaki sekiz farklı pilot fotoğrafta aynı tam kare yöntemle mAP@0.5 **0,135** ölçüldü; kasis AP’si **0,000** kaldı. İç test ve pilot set farklı örneklerden oluşur; iç testin eğitim ve doğrulama arşivleriyle görsel örtüşmesi henüz bağımsız olarak denetlenmedi. Önceki 15 pencereli pilot ölçümünde mAP@0.5 **0,000** idi. [Tam kare pilot sonucu](docs/olcumler/juri-pilot-tam-kare-sonuc.json) · [Eski pilot sonucu](docs/olcumler/juri-pilot-sonuc.json)

Aynı pilot setin bilgisayardaki ONNX Runtime CPU kontrolünde mAP@0.5 **0,203** ölçüldü. Bu çalışma farklı donanım ve sayısal çalışma ortamı kullandığı için O1 hız kazanımı hesaplanmadı. [Yerel CPU sonucu](docs/olcumler/juri-pilot-tam-kare-cpu-yerel.json)

Bu 666 görsellik koşu, takımın daha önce bildirdiği 48,9 FPS ve 20,5 ms ölçümünden ayrı bir yeniden ölçümdür. Yeni ölçümün ham çıktısı yukarıdadır. [Ölçüm ayrıntıları](docs/gelistirme-olcumleri.md) · [Teslim denetimi](docs/teslim-denetimi.md)

## Demo videosu

VIDEO_LINKI_BURAYA

30–90 saniyelik, kesintisiz ve kurgusuz canlı çekimde fiziksel Gemstone O1, düzenek ve modelin gerçek ortamda gerçek zamanlı çalışması görünmelidir. Kullanılan örneğin eğitim veya test verisinden model lehine avantaj sağlamadığı gösterilmelidir. Kayıtlı giriş ve sentetik IMU kullanılıyorsa ekranda açıkça belirtilmelidir. YouTube bağlantısı liste dışı veya herkese açık olmalı ve başvuru formuna eklenmelidir. [Resmî demo koşulları](https://docs.t3gemstone.org/tr/competitions/t3-gemstone-challenge/edge-ai/evaluation)

## Bu yarışmadaki katkı

Proje bu yarışma için geliştirilmiştir. Depoda YOLOX veri hazırlama kodu, çukur, kasis ve araç sınıfları için ince ayar ağırlığı, AM67A/TIDL INT8 çıktıları, kartta çalışan kayıtlı video gösterimi ve çevrimdışı COCO değerlendirmesi bulunur. IMU kaydı ve kalibrasyonu fiziksel kartta ölçüldü. Görüntü–darbe eşleştirmesi sentetik IMU senaryosuyla denendi.

## Kullanılan yapay zekâ araçları

Codex, IMU kaydı ve kalibrasyonu, veri hazırlama, modelin karta taşınması, kart testleri ve dokümantasyonda kullanıldı. Claude, görüntü parçaları üzerinde yapılan ilk çukur ve kasis testinde kullanıldı.

## Takım ve lisans

- **Takım:** MediMotion
- **Takım kaptanı:** Emirsw
- **Proje lisansı:** [MIT](LICENSE).
- **Üçüncü taraflar:** [TI edgeai-yolox · Apache-2.0](https://github.com/TexasInstruments/edgeai-yolox) · [ONNX Runtime · MIT](https://github.com/microsoft/onnxruntime/blob/main/LICENSE) · [OpenCV lisansı](https://opencv.org/license/) · [NumPy lisansı](https://numpy.org/doc/stable/license.html) · [pycocotools lisansı](https://github.com/ppwwyyxx/cocoapi/blob/master/license.txt). RDD2022 ve Speed Bump v3, CC BY 4.0 koşullarıyla kullanıldı. COCO veri kümesi etiketleri CC BY 4.0 kapsamındadır. Görüntüler kaynaklarındaki ayrı lisans koşullarına tabidir. [COCO kullanım koşulları](https://cocodataset.org/#termsofuse) · [Pilot görsellerin lisansları ve atıfları](test-seti/README.md)
