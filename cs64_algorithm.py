"""
Chaos-Shift-64 (CS-64) Kriptografik Algoritma
Tasarımcı: Ahmet Mervan Erman

64-bit blok şifre algoritması - 8 turlu Feistel yapısı
"""


# SABİTLER VE TABLOLAR


S_BOX = [
    0xE, 0x4, 0xD, 0x1, 0x2, 0xF, 0xB, 0x8,
    0x3, 0xA, 0x6, 0xC, 0x5, 0x9, 0x0, 0x7
]

P_BOX = [
    16, 7, 20, 21, 29, 12, 28, 17,
    1, 15, 23, 26, 5, 18, 31, 10,
    2, 8, 24, 14, 32, 27, 3, 9,
    19, 13, 30, 6, 22, 11, 4, 25
]

ROUNDS = 8



# YARDIMCI FONKSİYONLAR


def rotate_left_64(value: int, shift: int) -> int:
    shift = shift % 64
    return ((value << shift) | (value >> (64 - shift))) & 0xFFFFFFFFFFFFFFFF


def rotate_left_32(value: int, shift: int) -> int:
    shift = shift % 32
    return ((value << shift) | (value >> (32 - shift))) & 0xFFFFFFFF


# ANAHTAR TÜRETME (KEY DERIVATION)


def derive_key(password: str) -> int:
    """
    Kullanıcı girdisinden 64-bit anahtar üretir.
    Basit hash tabanlı anahtar türetme.
    """
    # UTF-8 byte'larına çevir
    data = password.encode('utf-8')
    
    # Basit hash hesaplama (XOR ve döngüsel kaydırma)
    hash_value = 0x0123456789ABCDEF  # Başlangıç değeri
    
    for i, byte in enumerate(data):
        # Her byte'ı farklı pozisyonda XOR'la
        shift = (i * 7) % 64
        hash_value ^= (byte << shift) & 0xFFFFFFFFFFFFFFFF
        hash_value ^= (byte << ((shift + 32) % 64)) & 0xFFFFFFFFFFFFFFFF
        
        # Karıştırma: döndür ve XOR
        hash_value = ((hash_value << 5) | (hash_value >> 59)) & 0xFFFFFFFFFFFFFFFF
        hash_value ^= (hash_value >> 17)
        hash_value = (hash_value * 0x5851F42D4C957F2D) & 0xFFFFFFFFFFFFFFFF
    
    # Son karıştırma
    hash_value ^= (hash_value >> 33)
    hash_value = (hash_value * 0xFF51AFD7ED558CCD) & 0xFFFFFFFFFFFFFFFF
    hash_value ^= (hash_value >> 33)
    
    return hash_value


# ANAHTAR GENİŞLETME (KEY SCHEDULING)


def key_schedule(key: int, round_num: int) -> int:
    shift_amount = round_num * 1
    rotated_key = rotate_left_64(key, shift_amount)
    return (rotated_key >> 32) & 0xFFFFFFFF


def generate_round_keys(key: int) -> list:
    return [key_schedule(key, i) for i in range(1, ROUNDS + 1)]



# PERMÜTASYON VE İKAME


def permute(input_32bit: int) -> int:
    output = 0
    for i in range(32):
        bit_position = P_BOX[i] - 1
        bit_value = (input_32bit >> bit_position) & 1
        output |= (bit_value << i)
    return output


def substitute(input_32bit: int) -> int:
    output = 0
    for i in range(8):
        nibble = (input_32bit >> (i * 4)) & 0xF
        substituted = S_BOX[nibble]
        output |= (substituted << (i * 4))
    return output



# TUR FONKSİYONU F(R, K)


def feistel_function(R: int, Ki: int) -> int:
    permuted = permute(R)
    xored = permuted ^ Ki
    output = substitute(xored)
    return output



# ŞİFRELEME VE DEŞİFRELEME


def encrypt_block(plaintext: int, key: int) -> int:
    L = (plaintext >> 32) & 0xFFFFFFFF
    R = plaintext & 0xFFFFFFFF
    round_keys = generate_round_keys(key)
    
    for round_num in range(ROUNDS):
        Ki = round_keys[round_num]
        new_L = R
        new_R = L ^ feistel_function(R, Ki)
        L = new_L
        R = new_R
    
    return (R << 32) | L


def decrypt_block(ciphertext: int, key: int) -> int:
    R = (ciphertext >> 32) & 0xFFFFFFFF
    L = ciphertext & 0xFFFFFFFF
    round_keys = generate_round_keys(key)
    
    for round_num in range(ROUNDS - 1, -1, -1):
        Ki = round_keys[round_num]
        new_R = L
        new_L = R ^ feistel_function(L, Ki)
        L = new_L
        R = new_R
    
    return (L << 32) | R



# METİN ŞİFRELEME


def text_to_blocks(text: str) -> list:
    data = text.encode('utf-8')
    padding_length = 8 - (len(data) % 8)
    data += bytes([padding_length] * padding_length)
    blocks = []
    for i in range(0, len(data), 8):
        block = int.from_bytes(data[i:i+8], 'big')
        blocks.append(block)
    return blocks


def blocks_to_text(blocks: list) -> str:
    data = b''
    for block in blocks:
        data += block.to_bytes(8, 'big')
    padding_length = data[-1]
    data = data[:-padding_length]
    return data.decode('utf-8')


def encrypt_text(plaintext: str, key: int) -> list:
    blocks = text_to_blocks(plaintext)
    return [encrypt_block(block, key) for block in blocks]


def decrypt_text(encrypted_blocks: list, key: int) -> str:
    decrypted_blocks = [decrypt_block(block, key) for block in encrypted_blocks]
    return blocks_to_text(decrypted_blocks)



# HEX YARDIMCI FONKSİYONLARI


def blocks_to_hex(blocks: list) -> str:
    return ''.join(format(block, '016x') for block in blocks)


def hex_to_blocks(hex_string: str) -> list:
    blocks = []
    for i in range(0, len(hex_string), 16):
        block = int(hex_string[i:i+16], 16)
        blocks.append(block)
    return blocks



# ÇIĞ ETKİSİ TESTİ


def avalanche_test(plaintext1: int, plaintext2: int, key: int):
    cipher1 = encrypt_block(plaintext1, key)
    cipher2 = encrypt_block(plaintext2, key)
    diff = cipher1 ^ cipher2
    bit_diff = bin(diff).count('1')
    
    print(f"\nDüz Metin 1   : 0x{plaintext1:016X}")
    print(f"Düz Metin 2   : 0x{plaintext2:016X}")
    print(f"Şifreli 1     : 0x{cipher1:016X}")
    print(f"Şifreli 2     : 0x{cipher2:016X}")
    print(f"Farklı Bit    : {bit_diff}/64 bit ({bit_diff/64*100:.1f}%)")
    
    if bit_diff > 20:
        print("✓ İYİ: Yeterli çığ etkisi!")
    else:
        print("⚠ UYARI: Çığ etkisi düşük!")



# İNTERAKTİF MOD


def interactive_mode():
    print("=" * 50)
    print("  CS-64 KRİPTOGRAFİK ALGORİTMA")
    print("  Tasarımcı: Ahmet Mervan Erman")
    print("=" * 50)
    
    while True:
        print("\nSeçenekler:")
        print("1. Metin Şifrele")
        print("2. Metin Çöz (Hex)")
        print("3. Tek Blok Test")
        print("4. Çığ Etkisi Testi")
        print("5. Anahtar Üret (Paroladan)")
        print("6. Çıkış")
        
        choice = input("\nSeçim (1-6): ").strip()
        
        if choice == "1":
            message = input("Metin: ")
            password = input("Parola: ")
            key = derive_key(password)
            print(f"Üretilen Anahtar: 0x{key:016X}")
            encrypted = encrypt_text(message, key)
            print(f"Şifreli: {blocks_to_hex(encrypted)}")
        
        elif choice == "2":
            hex_input = input("Şifreli (hex): ")
            password = input("Parola: ")
            try:
                key = derive_key(password)
                print(f"Üretilen Anahtar: 0x{key:016X}")
                blocks = hex_to_blocks(hex_input)
                decrypted = decrypt_text(blocks, key)
                print(f"Çözülmüş: {decrypted}")
            except Exception as e:
                print(f"Hata: {e}")
        
        elif choice == "3":
            plaintext_input = input("Düz metin (hex): ")
            password = input("Parola: ")
            try:
                plaintext = int(plaintext_input, 16)
                key = derive_key(password)
                print(f"Üretilen Anahtar: 0x{key:016X}")
                ciphertext = encrypt_block(plaintext, key)
                decrypted = decrypt_block(ciphertext, key)
                print(f"Şifreli  : 0x{ciphertext:016X}")
                print(f"Çözülmüş : 0x{decrypted:016X}")
            except ValueError:
                print("Hata: Geçersiz format!")
        
        elif choice == "4":
            print("\nÇığ Etkisi Testi")
            password = input("Parola: ")
            key = derive_key(password)
            print(f"Üretilen Anahtar: 0x{key:016X}")
            plaintext1 = 0x0000000000000000
            plaintext2 = 0x0000000000000001
            avalanche_test(plaintext1, plaintext2, key)
        
        elif choice == "5":
            password = input("Parola: ")
            key = derive_key(password)
            print(f"\nÜretilen 64-bit Anahtar: 0x{key:016X}")
        
        elif choice == "6":
            print("Çıkış...")
            break
        
        else:
            print("Geçersiz seçim!")


if __name__ == "__main__":
    interactive_mode()
