# STT Client - macOS Deployment Guide

## Ön Gereksinimler

macOS üzerinde STT Client'ı derlemek için:

1. **Python 3.8+** kurulu olmalı
2. **Homebrew** kurulu olmalı (önerilir)
3. **Xcode Command Line Tools** kurulu olmalı

### Kurulum Adımları

```bash
# Homebrew kurulumu (eğer yoksa)
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"

# Python kurulumu
brew install python3

# Xcode Command Line Tools
xcode-select --install
```

## Build Süreci

### Yöntem 1: Otomatik Build Script

```bash
# Client klasörüne gidin
cd client

# Build scriptine çalıştırma izni verin
chmod +x build_mac.sh

# Build işlemini başlatın
./build_mac.sh
```

### Yöntem 2: Manuel Build

```bash
# Client klasörüne gidin
cd client

# Bağımlılıkları yükleyin
pip3 install -r requirements.txt
pip3 install pyinstaller

# PyInstaller ile derleyin
pyinstaller --noconfirm STT-Client-mac.spec

# Veya spec dosyası olmadan:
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
    client.py
```

## Çalıştırma

Build işlemi tamamlandıktan sonra:

```bash
# Varsayılan sunucu (10.10.5.82:8765) ile
./dist/STT-Client

# Özel sunucu ile
./dist/STT-Client --server ws://192.168.1.100:8765

# Chunk süresi ayarlı
./dist/STT-Client --chunk-duration 5
```

## macOS Güvenlik İzinleri

macOS'te uygulamayı ilk çalıştırdığınızda aşağıdaki izinleri vermeniz gerekebilir:

### 1. Mikrofon İzni
- Sistem Tercihleri → Güvenlik ve Gizlilik → Gizlilik → Mikrofon
- Terminal veya STT-Client'a izin verin

### 2. Erişilebilirlik İzni (Keyboard/Mouse kontrolü için)
- Sistem Tercihleri → Güvenlik ve Gizlilik → Gizlilik → Erişilebilirlik
- Terminal veya STT-Client'a izin verin

### 3. Gatekeeper Uyarısı
Eğer "unidentified developer" uyarısı alırsanız:

```bash
# Gatekeeper'ı geçici olarak devre dışı bırakın
sudo spctl --master-disable

# Veya sadece bu uygulama için:
xattr -d com.apple.quarantine dist/STT-Client
```

## Kullanım

### Temel Kullanım

1. Uygulamayı başlatın
2. **SPACE** tuşuna çift tıklayın (300ms içinde 2 kez) → Kayıt başlar
3. Mikrofonunuza konuşun
4. Tekrar **SPACE** tuşuna çift tıklayın → Kayıt durur
5. Transkript edilen metin otomatik olarak aktif pencereye yazılır
6. Çıkmak için **Ctrl+C**

### Komut Satırı Parametreleri

```bash
# Sunucu adresi
--server ws://IP:PORT

# Chunk süresi (saniye)
--chunk-duration SECONDS

# Örnek:
./dist/STT-Client --server ws://10.10.5.82:8765 --chunk-duration 10
```

## Sorun Giderme

### "No audio input devices found" Hatası

```bash
# Ses cihazlarını listeleyin
python3 -c "import sounddevice as sd; print(sd.query_devices())"

# Mikrofon izinlerini kontrol edin
# Sistem Tercihleri → Güvenlik ve Gizlilik → Mikrofon
```

### "keyboard module error" Hatası

macOS'te `keyboard` modülü root yetkisi gerektirebilir:

```bash
# Root olarak çalıştırın
sudo ./dist/STT-Client
```

**Alternatif:** `keyboard` yerine `pynput` kullanımı için kod güncellemesi yapılabilir.

### "pyautogui/pyperclip" Hatası

Erişilebilirlik izinlerini kontrol edin:
- Sistem Tercihleri → Güvenlik ve Gizlilik → Erişilebilirlik

## Dağıtım

Build edilen executable'ı başka Mac'lere dağıtmak için:

```bash
# Executable'ı kopyalayın
cp dist/STT-Client /path/to/destination/

# README dosyasını da ekleyin
cp README_MAC.md /path/to/destination/
```

## Önemli Notlar

1. **Apple Silicon (M1/M2/M3) vs Intel:**
   - Build edilen executable, derlendiği mimaride çalışır
   - Universal binary için ek yapılandırma gerekir

2. **Bağımlılıklar:**
   - Executable tüm Python bağımlılıklarını içerir
   - Hedef sistemde Python kurulu olması gerekmez

3. **Boyut:**
   - macOS executable ~120-150 MB olabilir
   - UPX ile sıkıştırma uygulanmıştır

4. **Varsayılan Sunucu:**
   - Bu build `ws://10.10.5.82:8765` adresine varsayılan olarak bağlanır
   - `--server` parametresi ile değiştirilebilir

## Teknik Detaylar

- **Platform:** macOS 10.13+
- **Python:** 3.10
- **Build Tool:** PyInstaller 6.16.0
- **Mimari:** x86_64 veya arm64 (build sisteme göre)

## Destek

Sorunlar için lütfen build loglarını kontrol edin:
```bash
cat build/STT-Client/warn-STT-Client.txt
```

---
© 2025 - STT Client
