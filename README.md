# 🚀 FFmpeg & YOLO Tabanlı Canlı RTSP Kişi Sayım Sistemi

Bu proje; IP kameralardan gelen yüksek çözünürlüklü RTSP video akışlarını **FFmpeg** ile optimize ederek yükünü hafifleten, **Ultralytics YOLO** yapay zeka modeli ile belirli bir alandan geçen insanları anlık (real-time) sayan ve verileri **günlük CSV dosyalarında** depolayan kararlı bir bilgisayarlı görü (Computer Vision) sistemidir.

## 📌 Öne Çıkan Özellikler
* **Sıfır Gecikme (Zero-Latency):** FFmpeg entegrasyonu ve `threading` yapısı sayesinde canlı yayında birikme ve donma yaşanmaz.
* **Akıllı Kare Atlama (Frame Skipping):** İşlemci (CPU/GPU) yükünü azaltarak düşük donanımlarda bile akıcı çalışma sağlar.
* **Otomatik Günlük Raporlama:** Her gün gece yarısından sonra otomatik olarak `sayim_YYYY-MM-DD.csv` adında yeni dosya açar.
* **Veri Tasarrufu:** Dosyayı sürekli şişirmez, sadece çizgiden yeni bir geçiş olduğunda kayıt atar.

---

## 🏗️ Sistem Mimarisi ve Veri Akışı

Sistem, donanım kaynaklarını en verimli şekilde kullanmak amacıyla 3 katmanlı bir mimariyle çalışır:

```mermaid
graph TD
    A[IP Kamera / RTSP Stream] -->|H.265 / Yüksek Bitrate| B(FFmpeg Kod Dönüştürücü)
    B -->|1280x720 / 15 FPS / H.264| C(MediaMTX / RTSP Proxy)
    C -->|Düşük Gecikmeli Akış| D(Python RTSPAkimYakalayici Thread)
    D -->|Kare Atlama Filtresi| E(YOLOv11 Object Counter Engine)
    E -->|Çizgi/Alan İhlali Kontrolü| F{Sayı Değişti mi?}
    F -->|Evet| G[Günlük CSV Dosyasına Kaydet]
    F -->|Hayır| H[Sadece Ekranda Göster]
```

---

## 🛠️ Kurulum ve Gereksinimler

### 1. Gerekli Yazılımlar
* Bilgisayarınızda **FFmpeg** kurulu ve Çevresel Değişkenlere (PATH) eklenmiş olmalıdır.
* RTSP proxy akışı için **MediaMTX** (eski adıyla rtsp-simple-server) çalışıyor olmalıdır.

### 2. Python Kütüphanelerinin Kurulumu
Proje dizininde bir sanal ortam (venv) açtıktan sonra aşağıdaki kütüphaneleri yükleyin:

```bash
pip install ultralytics opencv-python shapely
```

---

## 🚀 Kullanım Adımları

### Adım 1: FFmpeg Akışını Başlatın
Kameranızdan gelen ağır akışı optimize edip yerel sunucuya basmak için terminalden şu komutu çalıştırın:

```bash
ffmpeg.exe -rtsp_transport tcp -thread_queue_size 2048 -vcodec hevc -i rtsp://YOUR_CAMERA_USER:YOUR_PASSWORD@YOUR_CAMERA_IP:554/live -vf "scale=1280:720:flags=fast_bilinear,format=yuv420p" -c:v libx264 -preset ultrafast -tune zerolatency -pix_fmt yuv420p -b:v 2M -maxrate 3M -bufsize 6M -g 15 -r 15 -an -f rtsp rtsp://127.0.0.1:8554/canli_mozaik
```

### Adım 2: Kişi Sayma Yazılımını Çalıştırın
FFmpeg yayına başladıktan sonra Python kodunuzu tetikleyin:

```bash
python kisi_sayar.py
```
*Görüntü penceresini kapatmak ve programı güvenli bir şekilde sonlandırmak için pencere odağındayken **`q`** tuşuna basmanız yeterlidir.*

---

## 📊 Veri Çıktı Formatı

Program, çalıştığı dizinde o günün tarihiyle (Örn: `sayim_2026-06-03.csv`) bir dosya üretir. Dosya içeriği şu şekilde kronolojik olarak güncellenir:

```csv
Zaman,Giris,Cikis
14:22:05,1,0
14:23:12,1,1
14:25:40,2,1
```

---

## ⚙️ Parametre İnce Ayarları (Optimizasyon)

Kod içerisindeki `solutions.ObjectCounter` fonksiyonunda ihtiyacınıza göre şu değişiklikleri yapabilirsiniz:
* **`conf=0.22`**: Yapay zekanın insan bulma hassasiyetidir. İnsanları kaçırıyorsa `0.20` seviyesine çekin, çok fazla yanlış algılama (örneğin nesneleri insan sanma) yapıyorsa `0.30` yapın.
* **`ATLAMA_ARALIGI = 2`**: Bilgisayarınız kasılıyorsa bu değeri `3` veya `4` yaparak işlemcinin daha fazla kareyi analiz etmeden atlamasını sağlayabilirsiniz.
* **`bolge_noktalari`**: Kameranızın açısına göre sayım yapılacak çokgen (polygon) koordinatlarını (X, Y) piksel cinsinden bu diziden güncelleyebilirsiniz.
