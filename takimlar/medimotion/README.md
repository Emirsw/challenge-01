# MediMotion

Uç yapay zekâ ve sensör füzyonuyla ambulans güzergâhlarının trafik ve sarsıntı açısından analizi.

## Problem ve kullanım senaryosu

Acil sağlık hizmetlerinde hastanın sağlık kuruluşuna zamanında ve uygun koşullarda ulaştırılması önemlidir. Çukurlar, kasisler, yoğun trafik ve tekrarlayan dur-kalk hareketleri hem yolculuk süresini hem hasta taşıma konforunu etkileyebilir. MediMotion, güzergâh değerlendirmesine yol yüzeyinin durumunu ve araç içindeki sarsıntıyı da katmayı amaçlar.

Ambulansa entegre edilmesi hedeflenen sistem, yol görüntüsünde çukur, kasis ve araçları tespit eder. Araç tespitleri trafik yoğunluğu tahminine girdi sağlar. İvmeölçer ve jiroskop verileri yol kaynaklı sarsıntıları ve sürüş hareketlerini ayırt etmek için kullanılır. Görüntüdeki yol kusuru adayı ile sonradan algılanan darbenin zaman eşleşmesi, olay kaydına ve güzergâhların karşılaştırılmasına temel oluşturur. Çıkarım T3 Gemstone O1 üzerinde çevrimdışı çalışır.

Görüntü modeli fiziksel kartta fotoğraflar ve kayıtlı yol videolarıyla denendi. Dahili IMU’dan gerçek masaüstü verisi alındı ve sensör kalibre edildi. Görüntü–darbe eşleştirmesi sentetik IMU senaryosuyla denendi. Ambulans üzerinde trafik yoğunluğu, dur-kalk hareketleri ve sarsıntının birleşik güzergâh ölçümü saha doğrulaması gerektiriyor.

## Donanım düzeneği

T3 Gemstone O1 Obsidian, görüntü işlemeyi ve AM67A üzerindeki TIDL çıkarımını yürütür. Kartın dahili ICM-20948 ivmeölçer ve jiroskobu /dev/spidev0.3 üzerinden okunur. Mevcut demoda giriş karttaki kayıtlı yol videosudur. Araç üstü kamera hedef saha düzeneğinin parçasıdır. Bilgisayar USB ağı üzerinden kartın ürettiği akışı gösterir.

## Kurulum ve çalıştırma

Referans ortam T3 Gemstone OS Minimal v2026.1 (Ubuntu 22.04) ve t3-gem-o1-edgeai 11.0. Fiziksel test kartında Ubuntu 24.04 ve Edge AI 11.0 ile çıkarım doğrulandı.

Kartta takimlar/medimotion dizininden çalıştırın. Video yolunu kendi dosyanızla değiştirin.

~~~bash
python3 -m pip install -r requirements.txt
sudo bash -c 'source /opt/t3-edgeai-env && python3 -u src/canli_yol.py --host 192.168.7.2 --video /tam/yol/yol-videosu.mp4'
~~~

USB ağına bağlı bilgisayarda http://192.168.7.2:8765/ adresini açıp **Başlat** düğmesine tıklayın. Ekranda kayıtlı video, TIDL çıkarımının ürettiği nesne sınırlayıcı kutuları ve sentetik IMU göstergesi görünür.

Resmî ölçüm komutunu repo kökünden çalıştırın.

~~~bash
sudo python3 olcum/calistir.py --takim medimotion
~~~

## Model

- **Mimari ve görev:** TI YOLOX-Nano-Lite, 416 × 416 piksel, nesne tespiti. Sınıflar sırasıyla çukur, kasis ve araç.
- **Model biçimi ve dosyaları:** ONNX, en iyi PyTorch eğitim ağırlığı, TIDL yapılandırması ve AM67A INT8 çıktıları. Dosya özeti listesi aynı dizinde. [Model dosyaları](model/yolox/)
- **Başarım metriği:** Çukur ve kasis için mAP@0.5. Hem sınıfı hem kutunun etiketle örtüşmesini ölçer. Araç sınıfı trafik analizi için tasarlanmıştır. Hız ve gecikme ayrıca raporlanır.
- **Eğitim verisi:** RDD2022 D40 çukur etiketleri (Pascal VOC XML), Roboflow Speed Bump v3 kasis etiketleri (YOLOv8) ve COCO 2017 val2017 otomobil, motosiklet, otobüs ve kamyon etiketleri (COCO JSON). Birleşik COCO verisi 4.984 eğitim, 996 doğrulama ve 666 iç test görselinden oluştu. [RDD2022](https://doi.org/10.6084/m9.figshare.21431547.v1) · [Speed Bump v3](https://universe.roboflow.com/road-safety/speed-bump-tonyt/dataset/3) · [COCO 2017](https://cocodataset.org/#download) · [COCO kullanım koşulları](https://cocodataset.org/#termsofuse)
- **Jüri test verisi:** Farklı kaynaklardan 8 pilot fotoğraf ve elle çizilmiş 8 COCO kutusu. İki negatif kare gölge, çatlak ve rögar kapağı içerir. [Test seti ve kaynakları](test-seti/README.md)
- **Eğitim:** Kaggle’da Tesla T4 ile 50 epoch, 16 görüntülük batch ve karma hassasiyetle ince ayar yapıldı. En iyi doğrulama ağırlığı ONNX’e aktarıldı. [Veri hazırlama betiği](training/veri_hazirla.py)
- **Hızlandırıcıya derleme:** TI EdgeAI TIDL Tools 11_00_06_00 ile x86 Linux’ta AM67A için INT8 derleme yapıldı. [TI araçları](https://github.com/TexasInstruments/edgeai-tidl-tools)
- **TIDL ve CPU görevleri:** Kart günlüğünde 251/251 ONNX düğümü tek TIDL alt grafiğinde çalıştı. Video okuma, pencere hazırlama, pencereler arası kutu birleştirme ve olay eşleştirme CPU’da yürütülür.
- **Başlangıç modeli:** COCO ön eğitimli TI YOLOX-Nano-Lite. [TI kodu ve lisansı](https://github.com/TexasInstruments/edgeai-yolox) · [Başlangıç ağırlığı](https://software-dl.ti.com/jacinto7/esd/modelzoo/latest/models/vision/detection/coco/edgeai-yolox/yolox_nano_ti_lite_26p1_41p8_checkpoint.pth)

## Sonuçlar

Tam kare TIDL hız ölçümü fiziksel Gemstone O1 üzerinde Ubuntu 24.04 ve Edge AI 11.0 ile gerçekleştirildi. [Ölçüm kaydı](docs/olcumler/yolox-hiz-profili.json)

| Ölçüm | Değer |
|---|---:|
| FPS | **49,2** |
| Gecikme ortalama (ms) | 20,3 |

## Demo videosu

## Bu yarışmadaki katkı

Proje bu yarışma için geliştirilmiştir.

## Kullanılan yapay zekâ araçları

Codex, IMU kaydı ve kalibrasyonu, veri hazırlama, modelin karta taşınması, kart testleri ve dokümantasyonda kullanıldı. Claude, görüntü parçaları üzerinde yapılan ilk çukur ve kasis testinde kullanıldı.

## Takım ve lisans

- **Takım:** MediMotion
- **GitHub:** Emirsw
- **Takım kaptanı:** Mustafa Emir Çebi
- **Proje lisansı:** [MIT](LICENSE).
- **Üçüncü taraflar:** [TI edgeai-yolox · Apache-2.0](https://github.com/TexasInstruments/edgeai-yolox) · [ONNX Runtime · MIT](https://github.com/microsoft/onnxruntime/blob/main/LICENSE) · [OpenCV lisansı](https://opencv.org/license/) · [NumPy lisansı](https://numpy.org/doc/stable/license.html) · [pycocotools lisansı](https://github.com/ppwwyyxx/cocoapi/blob/master/license.txt). RDD2022 ve Speed Bump v3, CC BY 4.0 koşullarıyla kullanıldı. COCO etiketleri ve görüntüleri için Model bölümündeki kullanım koşullarına bakın.
