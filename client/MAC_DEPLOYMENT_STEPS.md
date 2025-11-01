# macOS Deployment - Adım Adım Kılavuz

## 🎯 Gerekli Adımlar

### 1. Dosyaları Mac'e Transfer Et

**Windows'tan Mac'e:**

```bash
# Seçenek A: USB ile
# - client klasörünü USB'ye kopyalayın
# - Mac'te USB'den kopyalayın

# Seçenek B: Git ile
git clone <repo-url>
cd claude-stt/client

# Seçenek C: SCP ile (network üzerinden)
scp -r client/ kullanici@mac-ip:~/Desktop/
```

### 2. Mac Terminal'de Çalıştırın

```bash
# Client klasörüne gidin
cd ~/Desktop/client  # veya dosyaların olduğu yer

# Build script'e çalıştırma izni verin
chmod +x build_mac.sh
chmod +x build_mac_app.sh

# Build'i çalıştırın (Executable için)
./build_mac.sh
```

**VEYA** (.app bundle için):

```bash
./build_mac_app.sh
```

### 3. İlk Çalıştırma ve İzinler

```bash
# Executable'ı çalıştırın
./dist/STT-Client

# Eğer Gatekeeper uyarısı alırsanız:
xattr -d com.apple.quarantine dist/STT-Client

# Tekrar deneyin
./dist/STT-Client
```

**Sistem İzinleri:**
1. Mikrofon izni isteyecek → **İzin Ver**
2. Erişilebilirlik izni isteyecek → **İzin Ver**
   - Sistem Tercihleri → Güvenlik ve Gizlilik → Erişilebilirlik
   - Terminal'i listede bulup işaretleyin

### 4. Test Edin

```bash
# Varsayılan sunucu ile test
./dist/STT-Client

# Uygulamanın açıldığını doğrulayın
# SPACE+SPACE ile kayıt testi yapın
# Ctrl+C ile çıkın
```

---

## 🔧 Detaylı Build Süreci

### Otomatik Build (build_mac.sh)

```bash
#!/bin/bash
cd client

# 1. Script'i çalıştırılabilir yapın
chmod +x build_mac.sh

# 2. Build'i başlatın
./build_mac.sh

# Script şunları yapar:
# - Python sürümünü kontrol eder
# - PyInstaller'ı kurar (yoksa)
# - Bağımlılıkları yükler
# - Eski build'leri temizler
# - Yeni executable oluşturur
# - Test için hazır hale getirir
```

**Beklenen Çıktı:**
```
======================================
STT Client - macOS Build Script
======================================

Checking Python version...
Python 3.10.1

Checking PyInstaller...
PyInstaller is already installed

Installing/Checking dependencies...
...

Building STT-Client for macOS...
...

======================================
Build successful!
======================================

Executable location: dist/STT-Client
File size: 145.2M
```

### Manuel Build (PyInstaller)

Eğer script kullanmak istemezseniz:

```bash
cd client

# Bağımlılıkları yükleyin
pip3 install -r requirements.txt
pip3 install pyinstaller

# Build edin
pyinstaller --noconfirm STT-Client-mac.spec

# Veya direkt komutla:
pyinstaller --noconfirm \
    --onefile \
    --console \
    --name "STT-Client" \
    --hidden-import "numpy.core._methods" \
    --hidden-import "numpy.lib.format" \
    --hidden-import "scipy.signal" \
    --hidden-import "scipy.special._ufuncs_cxx" \
    --hidden-import "sounddevice" \
    --hidden-import "websockets" \
    --hidden-import "keyboard" \
    --hidden-import "pyautogui" \
    --hidden-import "pyperclip" \
    --exclude-module "tensorflow" \
    --exclude-module "torch" \
    client.py
```

---

## 📦 Dağıtım (Distribution)

### Executable Dağıtımı

```bash
# 1. Dağıtım klasörü oluşturun
mkdir STT-Client-macOS-v1.0

# 2. Dosyaları kopyalayın
cp dist/STT-Client STT-Client-macOS-v1.0/
cp QUICKSTART_MAC.md STT-Client-macOS-v1.0/README.md

# 3. Zip oluşturun
cd STT-Client-macOS-v1.0/..
zip -r STT-Client-macOS-v1.0.zip STT-Client-macOS-v1.0/

# 4. Paylaşın
# STT-Client-macOS-v1.0.zip dosyasını kullanıcılara gönderin
```

### .app Bundle Dağıtımı

```bash
# 1. .app bundle'ı zip'leyin
cd dist
zip -r STT-Client.app.zip STT-Client.app/

# 2. Launcher script ekleyin
cp run-stt-client.sh ../
cd ..
zip STT-Client-macOS-bundle.zip \
    dist/STT-Client.app.zip \
    run-stt-client.sh \
    QUICKSTART_MAC.md

# 3. Paylaşın
# STT-Client-macOS-bundle.zip dosyasını kullanıcılara gönderin
```

---

## 🧪 Test Checklist

Deployment öncesi test edin:

- [ ] **Build başarılı:** `dist/STT-Client` oluştu
- [ ] **Boyut normal:** ~120-150 MB arası
- [ ] **Çalıştırılabilir:** `./dist/STT-Client` komutu çalışıyor
- [ ] **Sunucu bağlantısı:** Sunucuya bağlanıyor
- [ ] **Mikrofon:** Ses kaydediyor
- [ ] **Kayıt kontrolü:** SPACE+SPACE ile start/stop çalışıyor
- [ ] **Transcription:** Metin otomatik yazılıyor
- [ ] **İzinler:** Mikrofon ve erişilebilirlik izinleri verildi

---

## ⚠️ Bilinen Sorunlar ve Çözümler

### Sorun 1: "keyboard module requires root"

```bash
# Çözüm: Root olarak çalıştırın
sudo ./dist/STT-Client

# Veya: keyboard yerine pynput kullanın (kod değişikliği gerekir)
```

### Sorun 2: "No audio input devices found"

```bash
# Mikrofon cihazlarını listeleyin
python3 -c "import sounddevice as sd; print(sd.query_devices())"

# Mikrofon izinlerini kontrol edin
# Sistem Tercihleri → Güvenlik ve Gizlilik → Mikrofon
```

### Sorun 3: "Cannot connect to server"

```bash
# Sunucunun çalıştığını kontrol edin
curl -v ws://10.10.5.82:8765

# Veya ping ile network kontrolü
ping 10.10.5.82
```

### Sorun 4: Gatekeeper Uyarısı

```bash
# Quarantine flag'ini kaldırın
xattr -d com.apple.quarantine dist/STT-Client

# Veya sistem ayarlarından:
# Sistem Tercihleri → Güvenlik ve Gizlilik
# "Yine de Aç" butonuna tıklayın
```

---

## 🎓 Kullanıcı Talimatları

End user'lar için basit talimatlar:

### Kurulum

1. **STT-Client-macOS-v1.0.zip** dosyasını indirin
2. Zip dosyasını açın (çift tıklayın)
3. Terminal'i açın
4. Klasöre gidin:
   ```bash
   cd ~/Downloads/STT-Client-macOS-v1.0
   ```

### İlk Çalıştırma

```bash
# Çalıştırılabilir yapın
chmod +x STT-Client

# Gatekeeper'ı bypass edin
xattr -d com.apple.quarantine STT-Client

# Çalıştırın
./STT-Client
```

### Normal Kullanım

```bash
# Varsayılan sunucu ile
./STT-Client

# Özel sunucu ile
./STT-Client --server ws://SUNUCU_IP:8765
```

### Kayıt Yapma

1. Uygulamayı başlatın
2. **SPACE** tuşuna 2 kez hızlıca basın (çift tık)
3. Mikrofonunuza konuşun
4. Tekrar **SPACE** tuşuna 2 kez hızlıca basın
5. Metin otomatik olarak yazılacak

---

## 📞 Support

Deployment sırasında sorun yaşarsanız:

1. Build loglarını kontrol edin:
   ```bash
   cat build/STT-Client/warn-STT-Client.txt
   ```

2. Python ve bağımlılıkları kontrol edin:
   ```bash
   python3 --version
   pip3 list | grep -E "(numpy|scipy|sounddevice|websockets)"
   ```

3. Sistem loglarını kontrol edin:
   ```bash
   # macOS sistem logları
   log show --predicate 'process == "STT-Client"' --last 5m
   ```

---

**Deployment hazır! 🚀**

Mac'inizde yukarıdaki adımları takip ederek uygulamayı deploy edebilirsiniz.
