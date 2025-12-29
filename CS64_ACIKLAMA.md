# CS-64 Algoritması Açıklaması

## Genel Bilgi

| Özellik | Değer |
|---------|-------|
| **Ad** | Chaos-Shift-64 (CS-64) |
| **Tip** | Blok Şifre (Feistel) |
| **Blok** | 64 bit |
| **Anahtar** | 64 bit |
| **Tur** | 8 |

---

## Kod Yapısı

### 1. SABİTLER

```python
S_BOX = [0xE, 0x4, 0xD, ...]  # 4-bit ikame tablosu (16 eleman)
P_BOX = [16, 7, 20, ...]      # 32-bit permütasyon tablosu
ROUNDS = 8                     # Tur sayısı
```

- **S-Box**: Doğrusal olmayan ikame sağlar (karıştırma)
- **P-Box**: Bit pozisyonlarını değiştirir (yayılma)

---

### 2. YARDIMCI FONKSİYONLAR

| Fonksiyon | Görevi |
|-----------|--------|
| `rotate_left_64()` | 64-bit değeri sola döndürür |
| `rotate_left_32()` | 32-bit değeri sola döndürür |

---

### 3. ANAHTAR GENİŞLETME

```
key_schedule(key, round) → 32-bit tur anahtarı
```

- Ana anahtarı tur numarasına göre sola kaydırır
- Her tur için farklı anahtar üretir (K1, K2, ..., K8)

---

### 4. PERMÜTASYON ve İKAME

| Fonksiyon | İşlem |
|-----------|-------|
| `permute()` | P-Box ile bit yerlerini değiştirir |
| `substitute()` | S-Box ile 4-bit parçaları ikame eder |

---

### 5. TUR FONKSİYONU F(R, K)

```
F(R, Ki) = S-Box( Permute(R) XOR Ki )
```

1. R'yi permüte et
2. Tur anahtarı ile XOR'la
3. S-Box'tan geçir

---

### 6. ŞİFRELEME

```
encrypt_block(plaintext, key) → ciphertext
```

**Akış:**
1. 64-bit bloğu L (sol) ve R (sağ) olarak ikiye böl
2. 8 tur için:
   - L_yeni = R_eski
   - R_yeni = L_eski XOR F(R_eski, Ki)
3. Son olarak R || L birleştir

---

### 7. DEŞİFRELEME

```
decrypt_block(ciphertext, key) → plaintext
```

- Şifreleme ile aynı, sadece anahtarlar **ters sırada** (K8→K1)

---

### 8. METİN İŞLEME

| Fonksiyon | İşlem |
|-----------|-------|
| `text_to_blocks()` | Metni 64-bit bloklara çevirir |
| `blocks_to_text()` | Blokları metne çevirir |
| `encrypt_text()` | Tüm bloğu şifreler |
| `decrypt_text()` | Tüm bloğu çözer |

**Padding**: PKCS7 (8 byte'a tamamlama)

---

### 9. HEX FONKSİYONLARI

| Fonksiyon | İşlem |
|-----------|-------|
| `blocks_to_hex()` | Blokları hex string'e çevirir |
| `hex_to_blocks()` | Hex string'i bloklara çevirir |

---

### 10. ÇIĞ ETKİSİ TESTİ

```
avalanche_test(plain1, plain2, key)
```

- İki girişin şifreli çıktılarını karşılaştırır
- Kaç bit farklı olduğunu hesaplar
- İdeal: ~%50 farklılık (32/64 bit)

---

## Kullanım

```bash
python cs64_algorithm.py
```

**Menü:**
1. Metin Şifrele
2. Metin Çöz
3. Tek Blok Test
4. Çığ Etkisi Testi
5. Çıkış
