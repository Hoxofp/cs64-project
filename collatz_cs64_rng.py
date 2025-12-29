
import time
import struct
import cs64_algorithm

class CollatzCS64RNG:
    """
    Random Number Generator combining the Collatz Conjecture (3n+1)
    and CS-64 Cryptographic Algorithm.
    
    The Collatz step provides a chaotic mixing of the state,
    while the CS-64 encryption provides strong non-linearity and diffusion.
    """
    
    def __init__(self, seed: int = None):
        """
        Initializes the RNG with a seed.
        If seed is None, uses current time.
        """
        if seed is None:
            seed = int(time.time() * 1000)
        
        # Initialize key using the seed (using CS64's key derivation)
        # We convert seed to string for derive_key compatibility, or use it directly if possible.
        # derive_key takes a string password.
        self.key = cs64_algorithm.derive_key(str(seed))
        
        # Initial state is also derived from the seed
        self.state = seed & 0xFFFFFFFFFFFFFFFF
        
        # Counter to prevent short cycles (period guarantee attempt)
        self.counter = 0

    def _collatz_step(self, value: int) -> int:
        """
        Performs one step of the Collatz function:
        if n is even: n / 2
        if n is odd: 3n + 1
        
        Returns the result masked to 64 bits.
        """
        if value % 2 == 0:
            return (value // 2) & 0xFFFFFFFFFFFFFFFF
        else:
            return (3 * value + 1) & 0xFFFFFFFFFFFFFFFF

    def next_int(self) -> int:
        """
        Generates a random 64-bit integer.
        
        Algorithm:
        1. Update state using Collatz rule (mixing).
        2. Combine with a counter (to ensure state evolution).
        3. Encrypt the result using CS-64 (output whitening/strong mixing).
        4. Update internal state with the encrypted value.
        """
        # 1. Collatz mixing
        # We apply it multiple times to increase divergence if needed,
        # but one step + encryption should be sufficient for this hybrid.
        mixed_state = self._collatz_step(self.state)
        
        # 2. Add counter to ensure we don't get stuck in the 4-2-1 loop 
        # solely based on Collatz logic, although encryption prevents that too.
        self.counter = (self.counter + 1) & 0xFFFFFFFFFFFFFFFF
        input_block = mixed_state ^ self.counter
        
        # 3. Encrypt with CS-64
        output = cs64_algorithm.encrypt_block(input_block, self.key)
        
        # 4. Update state (feed output back)
        self.state = output
        
        return output

    def next_float(self) -> float:
        """
        Returns a random float in [0.0, 1.0).
        """
        # Get 53 bits for double precision (fairly standard)
        rand_int = self.next_int() >> 11
        return rand_int / (1 << 53)

    def next_bytes(self, length: int) -> bytes:
        """
        Returns a random byte string of specified length.
        """
        result = b""
        while len(result) < length:
            chunk = self.next_int()
            # Convert 64-bit int to 8 bytes
            chunk_bytes = chunk.to_bytes(8, 'big')
            result += chunk_bytes
        return result[:length]

def main():
    print("=" * 50)
    print("  Collatz-CS64 Random Number Generator")
    print("=" * 50)
    
    # Initialize RNG
    seed = int(time.time())
    print(f"Seed: {seed}")
    rng = CollatzCS64RNG(seed)
    
    print("\n[Genel Test: 10 adet 64-bit tam sayı]")
    for i in range(10):
        val = rng.next_int()
        # Collatz structure might make numbers feel related without encryption,
        # but with encryption they should look completely random.
        print(f"{i+1:2d}: 0x{val:016X} ({val})")

    print("\n[Float Test: 5 adet 0-1 arası sayı]")
    for i in range(5):
        val = rng.next_float()
        print(f"{i+1:2d}: {val:.6f}")

    print("\n[Görsel Dağılım Testi (Basit Histogram)]")
    # Generate 1000 numbers modulo 10 and show counts
    counts = [0] * 10
    total = 10000
    for _ in range(total):
        val = rng.next_int()
        counts[val % 10] += 1
    
    for i, count in enumerate(counts):
        bar = "#" * (count // 100) # her 100 için 1 karakter
        print(f"{i}: {count:4d} | {bar}")

if __name__ == "__main__":
    main()
