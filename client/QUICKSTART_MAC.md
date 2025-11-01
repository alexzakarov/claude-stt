# STT Client - macOS Hızlı Başlangıç

## 🚀 Hızlı Kurulum (3 Adım)

### 1. Bağımlılıkları Kurun

```bash
# Python 3 kurulu değilse
brew install python3

# Client klasörüne gidin
cd client

# Gerekli paketleri yükleyin
pip3 install -r requirements.txt
pip3 install pyinstaller
```

### 2. Build Edin

**Seçenek A: Tek executable (önerilen)**
```bash
chmod +x build_mac.sh
./build_mac.sh
```

**Seçenek B: .app bundle**
```bash
chmod +x build_mac_app.sh
./build_mac_app.sh
```

### 3. Çalıştırın

**Tek executable:**
```bash
./dist/STT-Client
```

**.app bundle:**
```bash
open dist/STT-Client.app
# veya
./dist/run-stt-client.sh
```

---

## ⚙️ İlk Çalıştırma Ayarları

### Güvenlik İzinleri

macOS güvenlik uyarısı alırsanız:

```bash
# Quarantine flag'ini kaldırın
xattr -d com.apple.quarantine dist/STT-Client
```

### Sistem İzinleri

Uygulama çalıştırıldığında aşağıdaki izinleri verin:

1. **Mikrofon İzni** ✅
   - Sistem Tercihleri → Güvenlik ve Gizlilik → Mikrofon

2. **Erişilebilirlik İzni** ✅ (Klavye kontrolü için)
   - Sistem Tercihleri → Güvenlik ve Gizlilik → Erişilebilirlik

---

## 📝 Kullanım

### Basit Kullanım
```bash
./dist/STT-Client
# Varsayılan: ws://10.10.5.82:8765
```

### Özel Sunucu
```bash
./dist/STT-Client --server ws://192.168.1.100:8765
```

### Chunk Süresi Ayarlı
```bash
./dist/STT-Client --chunk-duration 5
```

### Kayıt Kontrolü
1. **SPACE + SPACE** (çift tık) → Kayıt başlar 🔴
2. Konuşun 🎤
3. **SPACE + SPACE** (çift tık) → Kayıt durur ⏹️
4. Metin otomatik yazılır ⌨️

---

## 🔧 Sorun Giderme

### Mikrofon Bulunamıyor
```bash
# Cihazları listele
python3 -c "import sounddevice as sd; print(sd.query_devices())"

# Mikrofon izinlerini kontrol et
# Sistem Tercihleri → Güvenlik ve Gizlilik → Mikrofon
```

### Keyboard Modül Hatası
```bash
# Root olarak çalıştır
sudo ./dist/STT-Client
```

### Bağlantı Hatası
```bash
# Sunucu çalışıyor mu kontrol et
curl -v ws://10.10.5.82:8765
```

---

## 📦 Dağıtım

### Başka Mac'lere Kopyalama

**Executable dağıtımı:**
```bash
# Dosyaları kopyala
cp dist/STT-Client ~/Desktop/
cp README_MAC.md ~/Desktop/
```

**.app bundle dağıtımı:**
```bash
# .app bundle'ı zip'le
cd dist
zip -r STT-Client.zip STT-Client.app

# Paylaş
# Diğer Mac'te unzip edip çalıştır
```

### Gereksinimler (Hedef Sistem)
- macOS 10.13 veya üzeri
- ❌ Python kurulu olması gerekmez
- ❌ Ek paket kurulumu gerekmez

---

## 💡 İpuçları

### Apple Silicon (M1/M2/M3)
- Intel Mac'te build edilirse Intel executable oluşur
- Apple Silicon Mac'te build edilirse ARM executable oluşur
- Universal binary için özel yapılandırma gerekir

### Performans
- İlk başlatma 3-5 saniye sürebilir
- Sonraki başlatmalar daha hızlıdır
- Mikrofon tespiti otomatiktir

### Güvenlik
- Sunucu bağlantısı şifrelenmemiş WebSocket (ws://)
- Güvenli bağlantı için wss:// kullanın (sunucu desteği gerekir)

---

## 📊 Teknik Bilgiler

| Özellik | Değer |
|---------|-------|
| Boyut | ~120-150 MB |
| Python | 3.10 |
| PyInstaller | 6.16.0 |
| Varsayılan Server | ws://10.10.5.82:8765 |
| Chunk Süresi | 10 saniye |

---

## 🆘 Yardım

Detaylı bilgi için:
```bash
./dist/STT-Client --help
```

Tam dokümantasyon:
```bash
cat README_MAC.md
```

---

**Hazır! 🎉**

Artık STT Client macOS'te çalışıyor.
