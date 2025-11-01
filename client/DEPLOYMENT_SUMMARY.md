# STT Client - Deployment Summary

Bu dokümantasyon, STT Client uygulamasının farklı platformlar için deployment sürecini açıklar.

## 📁 Dosya Yapısı

```
client/
├── client.py                  # Ana kaynak kod
├── requirements.txt           # Python bağımlılıkları
│
├── Windows Deployment
│   ├── STT-Client.spec       # PyInstaller spec (Windows)
│   ├── build_exe.bat         # Windows build script
│   └── dist/
│       ├── STT-Client.exe    # Windows executable (~150 MB)
│       └── README.txt        # Windows kullanım kılavuzu
│
└── macOS Deployment
    ├── STT-Client-mac.spec   # PyInstaller spec (macOS)
    ├── build_mac.sh          # macOS build script (executable)
    ├── build_mac_app.sh      # macOS build script (.app bundle)
    ├── README_MAC.md         # macOS detaylı kılavuz
    └── QUICKSTART_MAC.md     # macOS hızlı başlangıç
```

---

## 🪟 Windows Deployment

### Build Komutu
```bash
cd client
pyinstaller --noconfirm STT-Client.spec
```

### Çıktı
- **Dosya:** `dist/STT-Client.exe`
- **Boyut:** ~150 MB
- **Platform:** Windows 10/11 (64-bit)
- **Gereksinim:** Yok (standalone)

### Kullanım
```cmd
STT-Client.exe
STT-Client.exe --server ws://10.10.5.82:8765
```

### Dağıtım
- `dist/STT-Client.exe` dosyasını kopyalayın
- `dist/README.txt` ile birlikte paylaşın
- Python veya ek paket kurulumu gerekmez

---

## 🍎 macOS Deployment

### Build Seçenekleri

#### Seçenek 1: Tek Executable (Önerilen)
```bash
cd client
chmod +x build_mac.sh
./build_mac.sh
```

**Çıktı:**
- **Dosya:** `dist/STT-Client`
- **Boyut:** ~120-150 MB
- **Kullanım:** `./dist/STT-Client`

#### Seçenek 2: .app Bundle
```bash
cd client
chmod +x build_mac_app.sh
./build_mac_app.sh
```

**Çıktı:**
- **Bundle:** `dist/STT-Client.app`
- **Boyut:** ~120-150 MB
- **Kullanım:** `open dist/STT-Client.app`

### Gereksinimler (Build için)
- macOS 10.13+
- Python 3.8+
- Xcode Command Line Tools

### Kullanım
```bash
# Executable
./dist/STT-Client --server ws://10.10.5.82:8765

# .app bundle
./dist/run-stt-client.sh --server ws://10.10.5.82:8765
```

### Güvenlik İzinleri
1. **Mikrofon:** Sistem Tercihleri → Güvenlik → Mikrofon
2. **Erişilebilirlik:** Sistem Tercihleri → Güvenlik → Erişilebilirlik
3. **Gatekeeper:**
   ```bash
   xattr -d com.apple.quarantine dist/STT-Client
   ```

### Dağıtım
```bash
# Executable dağıtımı
cp dist/STT-Client /destination/

# .app bundle dağıtımı
zip -r STT-Client.zip dist/STT-Client.app
```

---

## 🔧 Ortak Özellikler

### Varsayılan Ayarlar
- **Sunucu:** `ws://10.10.5.82:8765`
- **Chunk Süresi:** 10 saniye
- **Kayıt Kontrolü:** SPACE çift tıklama

### Komut Satırı Parametreleri
```bash
--server ws://IP:PORT          # Sunucu adresi
--chunk-duration SECONDS        # Chunk süresi (saniye)
```

### Kullanım Akışı
1. Uygulamayı başlat
2. **SPACE + SPACE** → Kayıt başlar 🔴
3. Konuş 🎤
4. **SPACE + SPACE** → Kayıt durur ⏹️
5. Metin otomatik yazılır ⌨️
6. **Ctrl+C** → Çıkış

---

## 📦 Build Süreci Karşılaştırması

| Platform | Build Komutu | Süre | Çıktı Boyutu | Ek Gereksinim |
|----------|--------------|------|--------------|---------------|
| Windows  | `pyinstaller STT-Client.spec` | ~1-2 dk | ~150 MB | ❌ |
| macOS (exe) | `./build_mac.sh` | ~1-2 dk | ~120-150 MB | ❌ |
| macOS (.app) | `./build_mac_app.sh` | ~1-2 dk | ~120-150 MB | ❌ |

---

## 🚀 Hızlı Başlangıç

### Windows
```bash
# Build
cd client
pyinstaller --noconfirm STT-Client.spec

# Çalıştır
dist\STT-Client.exe
```

### macOS
```bash
# Build
cd client
chmod +x build_mac.sh && ./build_mac.sh

# Çalıştır
./dist/STT-Client
```

---

## 📚 Dokümantasyon

- **Windows:** `dist/README.txt`
- **macOS Detaylı:** `README_MAC.md`
- **macOS Hızlı:** `QUICKSTART_MAC.md`
- **Bu Dosya:** `DEPLOYMENT_SUMMARY.md`

---

## ⚠️ Bilinen Sorunlar

### macOS
- `keyboard` modülü root yetkisi gerektirebilir
- Gatekeeper uyarıları için `xattr` komutu kullanın
- Apple Silicon vs Intel: Platform-specific binary

### Windows
- İlk çalıştırma Windows Defender taramasına takılabilir
- Büyük dosya boyutu (excluded modüller ile azaltılabilir)

### Ortak
- TensorFlow/Torch gibi büyük kütüphaneler exclude edilmiştir
- Mikrofon izinleri sistem ayarlarından verilmelidir

---

## 🔄 Güncelleme

### Kod Değişikliği Sonrası
1. Kaynak kodu güncelleyin (`client.py`)
2. Build scriptini çalıştırın
3. Yeni executable'ı test edin
4. Dağıtım için paketleyin

### Sunucu IP Değişikliği
`client.py` içinde:
```python
default='ws://YENİ_IP:8765'
```

---

## 📞 Destek

Build sorunları için:
- Windows: `build/STT-Client/warn-STT-Client.txt`
- macOS: `build/STT-Client/warn-STT-Client.txt`

---

**Son Güncelleme:** 2025-10-30
**Versiyon:** 1.0.0
