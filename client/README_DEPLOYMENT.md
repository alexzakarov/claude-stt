# STT Client - Complete Deployment Guide

## 📋 Overview

Bu proje, Windows ve macOS platformlarında çalışan bir Speech-to-Text client uygulamasıdır. Mikrofondan ses kaydedip WebSocket sunucusuna gönderir ve transkript edilen metni otomatik olarak yazar.

---

## 🗂️ Proje Yapısı

```
client/
│
├── 📄 client.py                    # Ana kaynak kod
├── 📄 requirements.txt             # Python bağımlılıkları
│
├── 🪟 WINDOWS DEPLOYMENT
│   ├── STT-Client.spec             # PyInstaller spec
│   ├── build_exe.bat               # Build script
│   └── dist/
│       ├── STT-Client.exe          # Windows executable (~150 MB)
│       └── README.txt              # Kullanım kılavuzu
│
├── 🍎 MACOS DEPLOYMENT
│   ├── STT-Client-mac.spec         # PyInstaller spec
│   ├── build_mac.sh                # Build script (executable)
│   ├── build_mac_app.sh            # Build script (.app bundle)
│   ├── deploy_mac.sh               # Master deployment script
│   ├── prepare_mac_package.sh      # Package creator
│   ├── README_MAC.md               # Detaylı kılavuz
│   ├── QUICKSTART_MAC.md           # Hızlı başlangıç
│   └── MAC_DEPLOYMENT_STEPS.md     # Adım adım talimatlar
│
└── 📚 DOCUMENTATION
    ├── DEPLOYMENT_SUMMARY.md       # Platform karşılaştırması
    └── README_DEPLOYMENT.md        # Bu dosya
```

---

## 🚀 Quick Start

### Windows (Hazır - Build Edildi ✅)

```bash
# Çalıştır
cd client\dist
STT-Client.exe

# Veya özel sunucu ile
STT-Client.exe --server ws://10.10.5.82:8765
```

**Durum:** ✅ Build edildi ve kullanıma hazır
**Konum:** `client\dist\STT-Client.exe`
**Boyut:** ~150 MB

### macOS (Build Gerekiyor - Mac'te Çalıştırılacak)

Mac bilgisayarınızda:

```bash
# Client klasörüne gidin
cd client

# Tek komutla tüm deployment
chmod +x deploy_mac.sh
./deploy_mac.sh

# Veya sadece build
chmod +x build_mac.sh
./build_mac.sh
```

**Durum:** 🔨 Build scriptleri hazır, Mac'te çalıştırılacak
**Çıktı:** `dist/STT-Client` veya `dist/STT-Client.app`

---

## 📦 Deployment Senaryoları

### Senaryo 1: Windows'ta Deploy (Tamamlandı ✅)

**Mevcut Durum:**
- ✅ Executable oluşturuldu: `dist\STT-Client.exe`
- ✅ README hazırlandı: `dist\README.txt`
- ✅ Varsayılan sunucu: `ws://10.10.5.82:8765`

**Dağıtım:**
```bash
# Windows kullanıcılarına gönderin:
client\dist\STT-Client.exe
client\dist\README.txt
```

**Kullanıcı Talimatları:**
1. `STT-Client.exe` dosyasını çalıştırın
2. SPACE+SPACE ile kayda başlayın
3. Konuşun
4. SPACE+SPACE ile kaydı durdurun

### Senaryo 2: macOS'ta Deploy (Scriptler Hazır 🔨)

**Mac'te Çalıştırılacak Komutlar:**

#### Yöntem A: Otomatik (Önerilen)
```bash
cd client
chmod +x deploy_mac.sh
./deploy_mac.sh
```

Bu script:
1. ✅ Bağımlılıkları kontrol eder/yükler
2. ✅ Executable'ı build eder
3. ✅ Dağıtım paketini hazırlar
4. ✅ `STT-Client-macOS.zip` oluşturur

#### Yöntem B: Manuel
```bash
cd client

# 1. Build
chmod +x build_mac.sh
./build_mac.sh

# 2. Package
chmod +x prepare_mac_package.sh
./prepare_mac_package.sh
```

**Çıktılar:**
- `dist/STT-Client` - Executable
- `STT-Client-macOS/` - Dağıtım paketi
- `STT-Client-macOS.zip` - Kullanıcılara gönderilecek

---

## 🔧 Platform-Specific Notlar

### Windows

**Avantajlar:**
- ✅ Tek dosya, basit dağıtım
- ✅ Çift tıklama ile çalışır
- ✅ Ek izin gerekmez

**Limitasyonlar:**
- ⚠️ İlk çalıştırma Windows Defender taramasına takılabilir
- ⚠️ Büyük dosya boyutu (~150 MB)

### macOS

**Avantajlar:**
- ✅ Native macOS desteği
- ✅ .app bundle seçeneği
- ✅ Terminal ve GUI kullanım

**Gerekli İzinler:**
- 🎤 Mikrofon erişimi
- ⌨️ Erişilebilirlik (keyboard kontrolü)
- 🔓 Gatekeeper bypass

**Limitasyonlar:**
- ⚠️ Platform-specific build (Intel vs Apple Silicon)
- ⚠️ Sistem izinleri gerektirir
- ⚠️ `keyboard` modülü root yetkisi isteyebilir

---

## 📝 Kullanım

### Ortak Özellikler (Her İki Platform)

**Varsayılan Sunucu:** `ws://10.10.5.82:8765`
**Chunk Süresi:** 10 saniye
**Kayıt Kontrolü:** SPACE çift tıklama

**Komut Satırı:**
```bash
# Varsayılan
./STT-Client

# Özel sunucu
./STT-Client --server ws://IP:8765

# Chunk süresi
./STT-Client --chunk-duration 5
```

**Kayıt Akışı:**
1. 🔴 SPACE+SPACE → Kayıt başlar
2. 🎤 Konuş
3. ⏹️ SPACE+SPACE → Kayıt durur
4. ⌨️ Metin otomatik yazılır
5. ❌ Ctrl+C → Çıkış

---

## 🎯 Mac'te Deployment (Yapılacaklar)

### Adım 1: Dosyaları Mac'e Transfer Et

**Seçenek A: USB**
```bash
# Windows'ta: client klasörünü USB'ye kopyala
# Mac'te: USB'den Desktop'a kopyala
```

**Seçenek B: Git**
```bash
# Mac'te
git clone <repo-url>
cd claude-stt/client
```

**Seçenek C: Network**
```bash
# Windows'ta dosya paylaşımı aç
# Mac'te network üzerinden kopyala
```

### Adım 2: Mac'te Build Et

```bash
# Terminal'i aç
cd ~/Desktop/client  # veya dosyaların olduğu yer

# Master script'i çalıştır
chmod +x deploy_mac.sh
./deploy_mac.sh
```

### Adım 3: Test Et

```bash
# Executable'ı test et
./dist/STT-Client

# İlk çalıştırma izinleri
# - Mikrofon izni ver
# - Erişilebilirlik izni ver
# - Gatekeeper'ı bypass et
```

### Adım 4: Dağıt

```bash
# Zip dosyası oluşturuldu:
# STT-Client-macOS.zip

# Bu dosyayı Mac kullanıcılarına gönderin
```

---

## 📊 Platform Karşılaştırması

| Özellik | Windows | macOS |
|---------|---------|-------|
| **Build Durumu** | ✅ Tamamlandı | 🔨 Scriptler hazır |
| **Build Yeri** | Windows PC | Mac gerekli |
| **Çıktı** | .exe | executable/.app |
| **Boyut** | ~150 MB | ~120-150 MB |
| **İzinler** | Minimal | Sistem izinleri |
| **Dağıtım** | Tek dosya | Zip paketi |
| **Kurulum** | Yok | chmod + xattr |

---

## 🔍 Troubleshooting

### Windows

**Sorun:** Windows Defender uyarısı
```
Çözüm: "Daha fazla bilgi" → "Yine de çalıştır"
```

**Sorun:** "VCRUNTIME140.dll eksik"
```
Çözüm: Visual C++ Redistributable yükle
```

### macOS

**Sorun:** "keyboard requires root"
```bash
# Çözüm
sudo ./dist/STT-Client
```

**Sorun:** "No audio input devices"
```bash
# Mikrofon izinlerini kontrol et
# Sistem Tercihleri → Güvenlik → Mikrofon
```

**Sorun:** Gatekeeper uyarısı
```bash
xattr -d com.apple.quarantine dist/STT-Client
```

---

## 📞 Support & Documentation

### Windows Kullanıcıları
- `dist/README.txt` - Kullanım kılavuzu

### macOS Kullanıcıları
- `QUICKSTART_MAC.md` - Hızlı başlangıç
- `README_MAC.md` - Detaylı kılavuz
- `MAC_DEPLOYMENT_STEPS.md` - Adım adım

### Geliştiriciler
- `DEPLOYMENT_SUMMARY.md` - Platform özeti
- `README_DEPLOYMENT.md` - Bu dosya

---

## 🎉 Özet

### Tamamlanan İşler ✅

1. ✅ Windows executable oluşturuldu
2. ✅ Windows README hazırlandı
3. ✅ macOS build scriptleri oluşturuldu
4. ✅ macOS deployment kılavuzları yazıldı
5. ✅ Master deployment script hazırlandı
6. ✅ Varsayılan sunucu 10.10.5.82 olarak ayarlandı

### Yapılacaklar 🔨

1. 🔨 Client klasörünü Mac'e transfer et
2. 🔨 Mac'te `./deploy_mac.sh` çalıştır
3. 🔨 macOS executable'ı test et
4. 🔨 macOS paketi kullanıcılara dağıt

---

**Windows:** Ready to use! ✅
**macOS:** Scripts ready, build on Mac! 🔨

---

© 2025 - STT Client Project
