import wave
import os
import random
import base64
from datetime import datetime
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives import hashes
from cryptography.fernet import Fernet

def get_time():
    return datetime.now().strftime("%H:%M:%S")

def encode_audio(audio_path, text_message, output_path, password):
    print(f"\n[{get_time()}] [INFO] Target   : {audio_path}")
    print(f"[{get_time()}] [INFO] Cipher   : AES-256 (PBKDF2-HMAC-SHA256)")
    print(f"[{get_time()}] [INFO] Strategy : PRNG Spread Spectrum LSB")
    print(f"[{get_time()}] [INFO] Status   : Injecting payload...")
    
    with wave.open(audio_path, mode='rb') as song:
        frame_bytes = bytearray(list(song.readframes(song.getnframes())))
        params = song.getparams()
    
    salt = os.urandom(16)
    kdf = PBKDF2HMAC(algorithm=hashes.SHA256(), length=32, salt=salt, iterations=100000)
    key = base64.urlsafe_b64encode(kdf.derive(password.encode('utf-8')))
    f = Fernet(key)
    
    ciphertext = f.encrypt(text_message.encode('utf-8'))
    payload = salt + ciphertext 
    
    bits = []
    for byte in payload:
        for i in range(7, -1, -1):
            bits.append((byte >> i) & 1)
            
    num_bits = len(bits)
    OFFSET = 2000 
    available_space = len(frame_bytes) - OFFSET - 32 
    
    if num_bits > available_space:
        raise ValueError(f"[{get_time()}] [CRIT] Payload vượt quá khả năng lưu trữ của Carrier file.")

    length_bits = [(num_bits >> i) & 1 for i in range(31, -1, -1)]
    for i in range(32):
        idx = OFFSET + i
        frame_bytes[idx] = (frame_bytes[idx] & 254) | length_bits[i]

    pool_indices = list(range(OFFSET + 32, len(frame_bytes)))
    random.seed(password) 
    target_indices = random.sample(pool_indices, num_bits)
    
    for bit, idx in zip(bits, target_indices):
        frame_bytes[idx] = (frame_bytes[idx] & 254) | bit
        
    with wave.open(output_path, 'wb') as fd:
        fd.setparams(params)
        fd.writeframes(bytes(frame_bytes))
        
    print(f"[{get_time()}] [ OK ] Payload committed to '{output_path}'.\n")

if __name__ == "__main__":
    os.system('cls' if os.name == 'nt' else 'clear')
    print("┌───────────────────────────────────────────────┐")
    print("│   [ STEGO-AES LSB INJECTION UTILITY v1.0 ]    │")
    print("└───────────────────────────────────────────────┘")
    
    while True:
        input_file = input(" [>] Target audio file (Enter: 'goc.wav') : ").strip()
        if not input_file: input_file = "goc.wav"
        if os.path.exists(input_file): break
        print(f"     [!] File not found: {input_file}")
            
    output_file = input(" [>] Output stego file (Enter: 'da_giau.wav'): ").strip()
    if not output_file: output_file = "da_giau.wav"
        
    secret_message = input(" [>] Secret payload (Text)                 : ")
    password = input(" [>] Encryption passphrase                 : ").strip()
    print("─────────────────────────────────────────────────")
    
    try:
        encode_audio(input_file, secret_message, output_file, password)
    except Exception as e:
        print(f"[{get_time()}] [FAIL] Fatal error: {e}")