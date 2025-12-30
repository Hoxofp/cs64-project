# Collatz-Von Neumann Cryptography Algorithm

Bu proje, ünlü **Collatz Sanısı (3x+1 Problem)** ve **Von Neumann Düzelticisi (Extractor)** yöntemlerini birleştirerek güvenli ve istatistiksel olarak dengeli (%50 sıfır, %50 bir) anahtarlar üreten bir şifreleme algoritmasıdır.

## 📁 Dosyalar
- `collatz_crypto.py`: Algoritmanın Python uygulaması (CLI arayüzü ile).
- `cs64_algorithm.py`: (Referans) Önceki blok şifreleme çalışması.

## 🚀 Algoritma Tasarımı

Algoritma üç ana aşamadan oluşur:
1. **Collatz Üreteci (Kaos Kaynağı):** Girilen paroladan (Seed) türetilen sayılar üzerinde Collatz adımları uygulanır. Tek sayılar '1', çift sayılar '0' olarak kabul edilir.
2. **Von Neumann Düzelticisi (Dengeleyici):** Collatz çıktısı her zaman dengeli değildir. Von Neumann algoritması bitleri ikili gruplar halinde okuyarak çıktıyı kusursuz hale getirir.
   - `01` -> `0` (Kabul)
   - `10` -> `1` (Kabul)
   - `00` -> At
   - `11` -> At
3. **Vernam Şifreleme (XOR):** Elde edilen dengeli anahtar akışı (Keystream), açık metin ile XOR işlemine sokulur.

### Akış Şeması (Flowchart)

```mermaid
graph TD
    A([Başlat: Parola Gir]) --> B[SHA-256 Hash ile Seed Türet]
    B --> C{Döngü: Anahtar Lazım mı?}
    C -- Hayır --> H([Bitti / Çıktı])
    C -- Evet --> D[Collatz Adımı: 3x+1 veya x/2]
    D --> E[Parity Kontrolü: Tek=1, Çift=0]
    E --> F[Von Neumann Filtresi]
    F -- 00 veya 11 --> D
    F -- 01 --> G[Çıktı Bit: 0]
    F -- 10 --> I[Çıktı Bit: 1]
    G --> J[Keystream Buffer'a Ekle]
    I --> J
    J --> C
```

### Sözde Kod (Pseudocode)

```text
ALGORITHM CollatzCipher
    INPUT: password, plaintext
    OUTPUT: ciphertext

    // 1. Anahtar Türetme
    seed = SHA256(password).to_integer()
    
    // 2. Keystream Üretme (Von Neumann ile)
    keystream = []
    WHILE length(keystream) < length(plaintext):
        // İki bit üret
        bit1 = CollatzStep(seed) % 2
        bit2 = CollatzStep(seed) % 2
        
        IF bit1 == 0 AND bit2 == 1:
            APPEND 0 TO keystream
        ELSE IF bit1 == 1 AND bit2 == 0:
            APPEND 1 TO keystream
        // Else: Discard (00 or 11) -> Döngü devam eder

    // 3. Şifreleme (XOR)
    ciphertext = plaintext XOR keystream
    RETURN ciphertext
```

## 💻 Kullanım (CLI)

Program komut satırı üzerinden çalışır.

### 1. Şifreleme (Encrypt)
```bash
python collatz_crypto.py encrypt "Gizli Mesaj" -p "parolam123"
```
*Çıktı (Örnek):* `4A7F2B...`

### 2. Şifre Çözme (Decrypt)
```bash
python collatz_crypto.py decrypt "4A7F2B..." -p "parolam123"
```

### 3. Analiz (Denge Testi)
Sıfır ve Birlerin eşitliğini test etmek için:
```bash
python collatz_crypto.py analyze -p "deneme" --len 5000
```

## Örnek Çıktılar

**Girdi:** `Merhaba Dunya`
**Parola:** `gizli`
**Şifreli (Hex):** `18E29F...`

*Analiz Sonucu:*
- Total Bits: 8000
- Zeros: 4003 (%50.04)
- Ones: 3997 (%49.96)
- **STATUS: PERFECTLY BALANCED**
