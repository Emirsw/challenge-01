# Teslim denetimi

| Gereklilik | Durum | Kanıt veya kalan iş |
|---|---|---|
| Referans reponun çatalı ve takım klasörü | Doğrulandı | Emirsw çatalı ve takimlar/medimotion. Şablon başlıkları aynı sırada. |
| Çalıştırma kodu, model ve bağımlılıklar | Doğrulandı | Yerel model ve TIDL dosyaları, sabitlenmiş requirements.txt, çalıştırılabilir degerlendir.sh. |
| O1 üzerinde çıkarım ve sensör kullanımı | Doğrulandı | Fiziksel kartta TIDL çıkarımı ve dahili IMU kaydı var. Sarsıntı eşleştirmesi sentetik senaryoyla denendi. |
| Çevrimdışı ve süre sınırı içinde değerlendirme | Doğrulandı | Ubuntu 24.04 ve Edge AI 11.0 üzerinde varsayılan ağ yalıtımıyla başarılı. 15 Aralık 2026 tarihli tam kare değerlendirme yürütücünün süre sınırı içinde tamamlandı. Referans Ubuntu 22.04 kartında ayrıca doğrulama gerekiyor. |
| Başarım metriği ve sonuç biçimi | Doğrulandı | Çukur ve kasis için mAP@0.5 gerekçesi README’de. Kart ve yerel CPU sonuçları ayrı dosyalarda tutuluyor. |
| Test verisi | Mevcut | Sekiz fotoğraf ve COCO kutuları. Önerilen YOLO düzeni yerine değerlendiricinin okuduğu COCO biçimi belgelendi. Eğitim arşivlerinin tamamına karşı yakın kopya taraması bekliyor. |
| Türkçe dokümantasyon, yapay zekâ beyanı, takım kimliği | Doğrulandı | Şablon başlıkları, kullanılan araçlar ve GitHub kullanıcı adı README’de. Takım ve danışman koşulları başvuru sırasında teyit edilmeli. |
| Proje lisansı ve üçüncü taraf atıfları | Kısmen doğrulandı | Referans MIT metni ve kaynak bağlantıları mevcut. Ayrıntılar aşağıda. |
| Canlı demo ve form | Bekliyor | YouTube yer tutucusu, takım düzeneğiyle canlı çekim ve başvuru formu. |

[Görev tanımı](https://docs.t3gemstone.org/tr/competitions/t3-gemstone-challenge/edge-ai/task) · [Değerlendirme ve teslim](https://docs.t3gemstone.org/tr/competitions/t3-gemstone-challenge/edge-ai/evaluation) · [Test seti biçimleri](https://docs.t3gemstone.org/tr/competitions/t3-gemstone-challenge/edge-ai/test-set-formats) · [Katılım koşulları](https://docs.t3gemstone.org/tr/competitions/t3-gemstone-challenge/edge-ai/participation) · [Etik ve kişisel veriler](https://docs.t3gemstone.org/tr/competitions/t3-gemstone-challenge/edge-ai/ethics)

## Lisans ve veri atıfları

TI edgeai-yolox kodu Apache-2.0. İndirilen başlangıç ağırlığının dosyaya özgü yeniden dağıtım beyanı doğrulanamadı. RDD2022 ve Roboflow Speed Bump v3 kaynakları CC BY 4.0. COCO etiketleri ve görüntüleri için ayrı kaynak koşulları README’de belirtildi. Pilot görsellerin CC BY-SA ve Pexels koşulları proje MIT lisansından ayrı tutuluyor. Kaynak sayfaları atıf bilgilerini içerir. CC BY-SA atfı ve türev koşulları ile Pexels kaynaklı karelerin açık repoda kullanımı yayımdan önce kaynak koşullarına göre tekrar teyit edilmeli. Pilot görseller ve model dosyaları değiştirilmedi. [Model ve eğitim kaynakları](../README.md#model) · [Pilot set kaynakları](../test-seti/README.md)

Önceki yayımlanmış commit’te takım kaptanının tam adı bulunuyor. Güncel README yalnız GitHub kullanıcı adını kullanıyor. Herkese açık Git geçmişinin kişisel veri açısından nasıl ele alınacağı ekip tarafından ayrıca kararlaştırılmalı.

## Depo hijyeni

- En büyük dosyalar PyTorch ağırlığı (18,2 MB), ONNX (10,2 MB) ve TIDL ağ ikilisi (4,0 MB). Bunların her biri bir teslim veya yeniden üretim işlevine sahip. Statik denetim büyük dosya uyarısı vermedi.
- Ham IMU CSV ve eski ölçüm JSON’ları geliştirme kanıtı. İleride teslimin okunabilirliği için ikincil sonuçlar tek bir dizinde tutulabilir.
- canli_izle.py ve yolox_test.py önceki Model Zoo tabanlı araçlardır. parcali_test.py ve degerlendir.py parçalı pilotu yeniden üretmeye yarar. Sentetik model, ilgili betikler ve indir.txt.ornek de mevcut teslim çıkarımının dışındadır. Kullanım yerleri ayrıştırılmadan silinmemeli.
- 666 görsellik iç test 15 Aralık 2026’da fiziksel kartta yeniden ölçüldü; ham sonuç ve kullanılan model ile etiket dosyasının özetleri kaydedildi. Önceki pencereli %0,6 değerinin ham çıktısı ve tarihi hâlâ doğrulanamadı. Jüri pilotunun ham çıktısı ayrı tutuluyor.

## Elle yapılacaklar

- Ubuntu 22.04 referans O1 ortamında temiz klonla çevrimdışı resmî komutu yeniden çalıştırın. Çıktı, sürümler ve günlükler saklanmalı.
- Kaggle eğitim kaydını, 666 görsellik iç test ile eğitim/doğrulama arşivleri arasındaki olası görsel örtüşmeyi ve başlangıç ağırlığının lisans beyanını teyit edin.
- Takım düzeneğiyle çekilmiş demoyu inceleyin ve YouTube bağlantısını README’ye ekleyin. Görünür kişisel verileri ve üçüncü taraf kullanım haklarını kontrol edin.
- Forum profili, gerekiyorsa danışman ve veli onayı bilgilerini doğrulayın. Repo ve video bağlantılarını 20 Aralık 2026 saat 23.59 TSİ’ye kadar başvuru formunda birlikte iletin.
