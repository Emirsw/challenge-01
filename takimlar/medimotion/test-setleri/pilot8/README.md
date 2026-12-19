# Yol kusuru pilot test seti

Sekiz karede beş çukur kutusu, üç kasis kutusu ve hedef nesne içermeyen iki kare bulunur. Kutular, model tahminlerine bakılmadan görsel incelemeyle çizildi. Negatif örnekler aynı şehir videosunun farklı anlarından alınmış olup gölge, çatlak ve rögar kapağı içerir. Bu kaynaklar yeni ince ayara eğitim görüntüsü olarak eklenmedi. Pilot çıktıları geliştirme sırasında daha önce incelendiği için sonuç yeni kör test sayılmaz. Tüm eğitim arşivlerine karşı yakın kopya taraması yapılmadı. Küçük ve heterojen set, tekrarlanabilir bir pilot ölçüm sağlar. Ambulans sürüş koşullarını temsil eden daha geniş bir saha seti gerekir.

Fotoğraflar images/ altında, kutular COCO annotations.json dosyasındadır. Kutu biçimi piksel olarak [x, y, genişlik, yükseklik]. Fotoğraflar yeniden boyutlandırıldı ve EXIF verileri çıkarıldı. Görünür plaka, kimlik bilgisi veya yol dışı görüntü içeren alanlara opak maske uygulandı. Görüntüler aşağıdaki kendi lisanslarına tabidir. Bağlantılı kaynak sayfaları üretici atfını ve lisans bildirimini içerir. Yarışma kılavuzu nesne tespiti için YOLO düzenini önerir. Bu paket aynı görselleri ve COCO kutularını yerel değerlendiriciyle kullanır. [Önerilen test biçimi](https://docs.t3gemstone.org/tr/competitions/t3-gemstone-challenge/edge-ai/test-set-formats)

| Dosya | Kaynak ve atıf | Lisans |
|---|---|---|
| cukur-01.jpg | [Potholes on road](https://commons.wikimedia.org/wiki/File:Potholes_on_road.jpg) | [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) |
| cukur-02.jpg | [Pothole in an asphalt pavement](https://commons.wikimedia.org/wiki/File:Pothole_in_an_asphalt_pavement.jpg) | [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) |
| cukur-03.jpg | [Potholes on asphalt road 20171023](https://commons.wikimedia.org/wiki/File:Potholes_on_asphalt_road_20171023.jpg) | [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) |
| kasis-01.jpg | [SpeedBump](https://commons.wikimedia.org/wiki/File:SpeedBump.JPG) | [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/) |
| kasis-02.jpg | [Speed hump 1](https://commons.wikimedia.org/wiki/File:Speed_hump_1.jpg) | [CC BY-SA 2.0](https://creativecommons.org/licenses/by-sa/2.0/) |
| kasis-03.jpg | [Colourful speed hump](https://commons.wikimedia.org/wiki/File:Colourful_speed_hump_-_geograph.org.uk_-_6952246.jpg) | [CC BY-SA 2.0](https://creativecommons.org/licenses/by-sa/2.0/) |
| negatif-01.jpg, negatif-02.jpg | [Point of View Shot of a Car Driving in a City](https://www.pexels.com/video/point-of-view-shot-of-a-car-driving-in-a-city-4483547/) | [Pexels lisansı](https://www.pexels.com/license/) |
