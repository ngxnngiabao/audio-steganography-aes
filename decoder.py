import wave
import os
import random
import base64
from datetime import datetime
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives import hashes
from cryptography.fernet import Fernet, InvalidToken

def get_time():
    return datetime.now().strftime("%H:%M:%S")

def decode_audio(audio_path, password):
    print(f"\n[{get_time()}] [INFO] Target   : {audio_path}")
    print(f"[{get_time()}] [INFO] Status   : Scanning LSB metadata...")
    
    try:
        with wave.open(audio_path, mode='rb') as song:
            frame_bytes = bytearray(list(song.readframes(song.getnframes())))
    except Exception as e:
        print(f"[{get_time()}] [FAIL] Read error: {e}")
        return

    OFFSET = 2000 
    
    num_bits = 0
    for i in range(32):
        idx = OFFSET + i
        bit = frame_bytes[idx] & 1
        num_bits = (num_bits << 1) | bit
        
    max_possible_bits = len(frame_bytes) - OFFSET - 32
    if num_bits <= 0 or num_bits > max_possible_bits:
        print(f"[{get_time()}] [WARN] No valid steganography signature found.")
        return

    print(f"[{get_time()}] [INFO] Match    : Carrier signature detected ({num_bits} bits)")
    print(f"[{get_time()}] [INFO] Status   : Extracting and decrypting payload...")

    pool_indices = list(range(OFFSET + 32, len(frame_bytes)))
    random.seed(password)
    target_indices = random.sample(pool_indices, num_bits)
    
    extracted_bits = [frame_bytes[idx] & 1 for idx in target_indices]
    
    payload = bytearray()
    for i in range(0, num_bits, 8):
        byte = 0
        for j in range(8):
            byte = (byte << 1) | extracted_bits[i+j]
        payload.append(byte)
        
    salt = bytes(payload[:16])       
    ciphertext = bytes(payload[16:]) 
    
    try:
        kdf = PBKDF2HMAC(algorithm=hashes.SHA256(), length=32, salt=salt, iterations=100000)
        key = base64.urlsafe_b64encode(kdf.derive(password.encode('utf-8')))
        f = Fernet(key)
        
        decrypted_message = f.decrypt(ciphertext).decode('utf-8')
        
        print(f"[{get_time()}] [ OK ] Payload decrypted successfully.")
        print("\n" + "═" * 60)
        print(" [ SECURE PAYLOAD ]")
        print(f" > {decrypted_message}")
        print("═" * 60 + "\n")
            
    except InvalidToken:
        print(f"[{get_time()}] [FAIL] Access Denied. Invalid passphrase or corrupted LSB matrix.")
    except Exception as e:
        print(f"[{get_time()}] [FAIL] System error: {type(e).__name__} - {str(e)}")

if __name__ == "__main__":
    os.system('cls' if os.name == 'nt' else 'clear')
    print("┌───────────────────────────────────────────────┐")
    print("│   [ STEGO-AES PAYLOAD EXTRACTOR v1.0 ]        │")
    print("└───────────────────────────────────────────────┘")
    
    while True:
        encoded_file = input(" [>] Suspected audio file (Enter: 'da_giau.wav'): ").strip()
        if not encoded_file: encoded_file = "da_giau.wav"
        if os.path.exists(encoded_file): break
        print(f"     [!] File not found: {encoded_file}")
            
    password = input(" [>] Decryption passphrase                    : ").strip()
    print("─────────────────────────────────────────────────")
    
    decode_audio(encoded_file, password)