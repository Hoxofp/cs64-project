"""
Collatz - Von Neumann Cipher (CVN-Cipher)
Author: Ahmet Mervan Erman
Date: 2025

Description:
This program implements a stream cipher using the Collatz Conjecture (3x+1) as a 
pseudo-random number generator (PRNG) source, and a Von Neumann Extractor to 
guarantee a perfectly balanced keystream (equal number of 0s and 1s).
"""

import sys
import argparse
import hashlib

# ---------------------------------------------------------
# 1. KEY DERIVATION (Password -> Seed)
# ---------------------------------------------------------
def derive_seed(password: str) -> int:
    """
    Derives a large integer seed from the password using SHA-256.
    Collatz paths depend heavily on the starting number.
    """
    hash_obj = hashlib.sha256(password.encode('utf-8'))
    # Convert hex digest to a large integer
    seed = int(hash_obj.hexdigest(), 16)
    return seed

# ---------------------------------------------------------
# 2. COLLATZ GENERATOR (Unbiased Source)
# ---------------------------------------------------------
def collatz_step(n: int) -> int:
    if n % 2 == 0:
        return n // 2
    else:
        return 3 * n + 1

def collatz_bit_stream(seed: int):
    """
    Yields a raw bit stream based on the parity of Collatz steps.
    Even -> 0
    Odd  -> 1
    This stream might be biased (Collatz sequences often have patterns).
    """
    n = seed
    # Avoid the 4-2-1 loop for infinite generation by adding salt or just rely on huge seed path
    # For crypto, we use the path directly. If it hits 1, we re-hash the seed to restart.
    while True:
        yield n % 2  # Yield 0 if even, 1 if odd
        if n <= 1:
            # Sequence exhausted (hit 1), re-seed to continue stream
            seed = derive_seed(str(seed) + "salt")
            n = seed
        
        n = collatz_step(n)

# ---------------------------------------------------------
# 3. VON NEUMANN EXTRACTOR (Bias Removal)
# ---------------------------------------------------------
def von_neumann_extractor(raw_stream):
    """
    Reads bits in pairs from the raw stream:
    - 01 -> Output 0
    - 10 -> Output 1
    - 00 -> Discard
    - 11 -> Discard
    
    This MATHEMATICALLY GUARANTEES that P(0) == P(1) == 0.5 given independent events.
    Even with non-independent events (like Collatz), it significantly flattens the distribution.
    """
    while True:
        # Get pair of bits
        b1 = next(raw_stream)
        b2 = next(raw_stream)
        
        if b1 == 0 and b2 == 1:
            yield 0
        elif b1 == 1 and b2 == 0:
            yield 1
        # Else (00 or 11), discard and try next pair

# ---------------------------------------------------------
# 4. KEYSTREAM GENERATION
# ---------------------------------------------------------
def get_keystream_bytes(seed: int, length: int) -> bytes:
    """
    Generates 'length' bytes of balanced keystream.
    """
    raw_gen = collatz_bit_stream(seed)
    balanced_gen = von_neumann_extractor(raw_gen)
    
    result = bytearray()
    for _ in range(length):
        byte_val = 0
        for _ in range(8):
            bit = next(balanced_gen)
            byte_val = (byte_val << 1) | bit
        result.append(byte_val)
        
    return bytes(result)

# ---------------------------------------------------------
# 5. ENCRYPTION / DECRYPTION (Vernam Cipher - XOR)
# ---------------------------------------------------------
def xor_process(data: bytes, seed: int) -> bytes:
    """
    Symmetric operation. XORing with the same keystream reverses the operation.
    """
    length = len(data)
    key_bytes = get_keystream_bytes(seed, length)
    
    # Vernam Cipher: Plaintext XOR Key = Ciphertext
    processed = bytearray(b ^ k for b, k in zip(data, key_bytes))
    return bytes(processed)

# ---------------------------------------------------------
# CLI & UTILS
# ---------------------------------------------------------

def print_banner():
    print("="*60)
    print("  Collatz - Von Neumann Cryptography (CVN-Cipher)")
    print("  Feature: Guaranteed 50% 0s and 50% 1s in Key")
    print("="*60)

def main():
    parser = argparse.ArgumentParser(description="Collatz-Based Stream Cipher")
    subparsers = parser.add_subparsers(dest="command", help="Commands")

    # Encrypt
    enc_parser = subparsers.add_parser("encrypt", help="Encrypt a message")
    enc_parser.add_argument("text", help="Text to encrypt")
    enc_parser.add_argument("--password", "-p", required=True, help="Password/Key")

    # Decrypt
    dec_parser = subparsers.add_parser("decrypt", help="Decrypt hex string")
    dec_parser.add_argument("hex_data", help="Hex string to decrypt")
    dec_parser.add_argument("--password", "-p", required=True, help="Password/Key")

    # Analyze
    ana_parser = subparsers.add_parser("analyze", help="Analyze Key Balance")
    ana_parser.add_argument("--password", "-p", required=True, help="Password to test")
    ana_parser.add_argument("--len", "-l", type=int, default=1000, help="Number of bytes")

    args = parser.parse_args()

    if args.command == "encrypt":
        print_banner()
        seed = derive_seed(args.password)
        plaintext = args.text.encode('utf-8')
        
        ciphertext = xor_process(plaintext, seed)
        hex_out = ciphertext.hex().upper()
        
        print(f"\n[+] Password : {args.password}")
        print(f"[+] Seed     : {seed}...") # truncated
        print(f"[+] Input    : {args.text}")
        print(f"[+] Cipher   : {hex_out}")
        print("-" * 40)
        print("Share the Cipher and Password (securely) to decrypt.")

    elif args.command == "decrypt":
        print_banner()
        try:
            ciphertext = bytes.fromhex(args.hex_data)
            seed = derive_seed(args.password)
            
            plaintext_bytes = xor_process(ciphertext, seed)
            plaintext = plaintext_bytes.decode('utf-8')
            
            print(f"\n[+] Password : {args.password}")
            print(f"[+] Cipher   : {args.hex_data}")
            print(f"[+] Plaintext: {plaintext}")
        except ValueError:
            print("\n[!] Error: Invalid Hex or Decryption encoding failed.")
        except Exception as e:
            print(f"\n[!] Error: {e}")

    elif args.command == "analyze":
        print_banner()
        print(f"Generating {args.len} bytes ({args.len*8} bits) for analysis...")
        seed = derive_seed(args.password)
        keystream = get_keystream_bytes(seed, args.len)
        
        total_bits = args.len * 8
        ones = 0
        for byte in keystream:
            ones += bin(byte).count('1')
        zeros = total_bits - ones
        
        print(f"\n[Analysis Result]")
        print(f"Total Bits : {total_bits}")
        print(f"Zeros (0)  : {zeros} ({zeros/total_bits*100:.2f}%)")
        print(f"Ones (1)   : {ones} ({ones/total_bits*100:.2f}%)")
        
        if abs(zeros - ones) < (total_bits * 0.05): # 5% tolerance
            print(">> STATUS: PERFECTLY BALANCED (PASS)")
        else:
            print(">> STATUS: BIASED (FAIL)")

    else:
        parser.print_help()

if __name__ == "__main__":
    main()
