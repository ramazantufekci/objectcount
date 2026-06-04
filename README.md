# 🚀 Dinamik Kural Motorlu ve Mail Bildirimli YOLO Nesne Sayıcı

Bu proje, Ultralytics YOLO mimarisini kullanarak gerçek zamanlı video veya kamera akışları üzerinde nesne sayımı (giriş/çıkış) gerçekleştiren, verileri günlük olarak raporlayan ve dinamik olarak belirlenen kurallara göre arka planda e-posta uyarısı gönderen gelişmiş bir yapay zeka otomasyon sistemidir.

## ✨ Özellikler

*   **📅 Günlük Otomatik Sıfırlama:** Sistem her gece yarısı (00:00) sayaçları ve YOLO takip geçmişini (`track_history`) otomatik olarak sıfırlar ve yeni güne ait temiz bir CSV dosyası oluşturur.
*   **🛠️ Canlı Değiştirilebilir Ayar Dosyası (`ayarlar.json`):** Kontrol periyotları, kişi limitleri ve SMTP e-posta bilgileri kod değiştirilmeden dinamik olarak güncellenebilir.
*   **⏱️ Dinamik Zaman Penceresi Kontrolü:** "Son 5 dakika içinde 10 kişi çıktı" gibi kuralları sabit saat aralıklarına sıkışmadan, kayan zaman penceresi (Sliding Time Window) algoritmasıyla anlık kontrol eder.
*   **📧 Kesintisiz Threading Destekli Mail Uyarıları:** Limit aşımlarında e-posta gönderilirken ana video akışında donma veya kasma yaşanmaması için `threading` (arka plan iş parçacığı) mimarisi kullanılmıştır.
*   **🛡️ Spam Engelleme (Cool-down):** Belirlenen limit aşıldığında üst üste yüzlerce mail gitmesini engellemek için uyarılar arasına akıllı bekleme süreleri eklenmiştir.
*   **📊 Veri Optimizasyonu:** CSV dosyasına veri yazma işlemi her karede (FPS hızında) değil, sadece yeni bir giriş/çıkış hareketi tespit edildiğinde tetiklenerek disk performansı korunur.

## 🛠️ Kurulum ve Gereksinimler

Projeyi yerel bilgisayarınızda çalıştırmak için aşağıdaki adımları izleyin:

1. Bu depoyu klonlayın:
   ```bash
   git clone https://github.com
   cd yolo-object-counter
   ```

2. Gerekli kütüphaneleri yükleyin:
   ```bash
   pip install ultralytics opencv-python
   ```

## ⚙️ Yapılandırma (`ayarlar.json`)

Projeyi çalıştırmadan önce kök dizinde bulunan `ayarlar.json` dosyasını kendi ihtiyaçlarınıza göre düzenleyin:

```json
{
    "kontrol_periyodu_saniye": 300,
    "maks_giris_siniri": 15,
    "maks_cikis_siniri": 10,
    "uyari_mesaji_giris": "DIKKAT: 5 dakika icinde cok fazla GIRIS yapildi!",
    "uyari_mesaji_cikis": "DIKKAT: 5 dakika icinde cok fazla CIKIS yapildi!",
    
    "mail_gonderilsin_mi": true,
    "mail_cooldown_saniye": 300,
    "smtp_server": "://gmail.com",
    "smtp_port": 587,
    "gonderen_mail": "gonderici_adresiniz@gmail.com",
    "gonderen_sifre": "16_haneli_uygulama_sifresi",
    "alici_mail": "alici_adresiniz@gmail.com"
}
```

> ⚠️ **Önemli Not (Gmail Kullanıcıları):** `gonderen_sifre` alanına Gmail hesap şifrenizi değil, Google Hesabınızın Güvenlik ayarlarından alacağınız **16 haneli "Uygulama Şifresi" (App Password)** değerini yazmalısınız.

## 🚀 Kullanım

Projeyi başlatmak için ana betiği çalıştırın:

```bash
python main.py
```

## 📊 Çıktılar

Sistem çalışırken iki tür çıktı üretir:
1.  **CSV Raporları:** Her gün için otomatik olarak `sayim_YYYY-MM-DD.csv` adında bir dosya oluşturulur. İçeriği şu formattadır:
    ```text
    Zaman,Giris,Cikis
    17:20:05,1,0
    17:21:12,1,1
    ```
2.  **E-Posta Bildirimleri:** Limit aşıldığında alıcı adresine kural detaylarını, ihlal zamanını ve o andaki güncel sayıları içeren bir uyarı maili düşer.

## 🤝 Katkıda Bulunma

1. Bu projeyi Fork edin.
2. Yeni bir özellik dalı (Feature Branch) oluşturun (`git checkout -b yeniOzellik`).
3. Değişikliklerinizi Commit edin (`git commit -m 'Yeni özellik eklendi'`).
4. Dalınızı Push edin (`git push origin yeniOzellik`).
5. Bir Çekme İsteği (Pull Request) açın.
