STT-Client Executable - Kullanım Kılavuzu
==========================================

Bu executable, Speech-to-Text (STT) istemci uygulamasıdır.
Mikrofon ile ses kaydedip WebSocket sunucusuna gönderir ve
transcription sonuçlarını otomatik olarak yazar.

KURULUM
--------
Herhangi bir kurulum gerekmez! STT-Client.exe dosyası tek başına çalışır.
Tüm gerekli kütüphaneler executable içinde paketlenmiştir.

KULLANIM
--------
1. Komut satırından (CMD veya PowerShell) çalıştırın:

   STT-Client.exe

   veya sunucu adresi belirterek:

   STT-Client.exe --server ws://SUNUCU_IP:8765

2. Varsayılan ayarlar:
   - Sunucu: ws://10.10.5.82:8765
   - Chunk süresi: 10 saniye

3. Ek parametreler:

   STT-Client.exe --server ws://192.168.1.100:8765 --chunk-duration 5

NASIL KULLANILIR
-----------------
1. Uygulamayı başlatın
2. SPACE tuşuna çift tıklayın (300ms içinde 2 kez)
   → Kayıt başlar
3. Mikrofonunuza konuşun
4. Tekrar SPACE tuşuna çift tıklayın
   → Kayıt durur ve transcription başlar
5. Transkript edilen metin otomatik olarak aktif pencereye yazılır
6. Uygulamayı kapatmak için Ctrl+C

ÖNEMLİ NOTLAR
-------------
- Uygulama çalışırken SPACE çift tıklama dinler
- İlk çalıştırmada mikrofon seçimi otomatik yapılır
- RDP üzerinden çalışıyorsanız Remote Audio desteklenir
- Türkçe karakterler desteklenmektedir

SORUN GİDERME
-------------
1. "No audio input devices found" hatası:
   → Mikrofonunuzun bağlı ve çalıştığından emin olun
   → Windows ses ayarlarından mikrofon izinlerini kontrol edin

2. Bağlantı hatası:
   → Sunucunun çalıştığından emin olun
   → Sunucu adresini kontrol edin (Varsayılan: 10.10.5.82:8765)

3. Metin yazılmıyor:
   → Yazmak istediğiniz pencerenin aktif olduğundan emin olun
   → pyperclip için clipboard izinlerini kontrol edin

TEKNIK BİLGİLER
---------------
Dosya: STT-Client.exe
Boyut: ~150 MB
Platform: Windows 10/11 (64-bit)
Python Sürümü: 3.10
PyInstaller ile oluşturulmuştur

İçerdiği ana kütüphaneler:
- sounddevice (ses kaydı)
- websockets (sunucu iletişimi)
- numpy & scipy (ses işleme)
- pyautogui (otomasyon)
- keyboard (tuş dinleme)
- pyperclip (clipboard)

VARSAYILAN SUNUCU
-----------------
Bu build, varsayılan olarak ws://10.10.5.82:8765 adresine bağlanır.
Farklı bir sunucu kullanmak için --server parametresi kullanın.

© 2025 - Tüm hakları saklıdır
