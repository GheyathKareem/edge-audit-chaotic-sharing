# src/utils.py
"""
Utility functions:
 - AES-CBC encrypt/decrypt with PKCS7 padding
 - HMAC-SHA256
 - helper for printing timestamps (log)
"""

import os
import hmac
import hashlib
from Crypto.Cipher import AES
from Crypto.Random import get_random_bytes
import time

# AES block size
BS = 16

def pkcs7_pad(b: bytes) -> bytes:
    pad_len = BS - (len(b) % BS)
    return b + bytes([pad_len]) * pad_len

def pkcs7_unpad(b: bytes) -> bytes:
    pad_len = b[-1]
    return b[:-pad_len]

def aes_encrypt(key: bytes, plaintext: bytes) -> bytes:
    """Encrypt data using AES-CBC"""
    iv = get_random_bytes(BS)
    cipher = AES.new(key, AES.MODE_CBC, iv)
    ct = cipher.encrypt(pkcs7_pad(plaintext))
    return iv + ct  # we return iv + ciphertext

def aes_decrypt(key: bytes, ciphertext: bytes) -> bytes:
    """Decrypt AES-CBC data"""
    iv = ciphertext[:BS]
    ct = ciphertext[BS:]
    cipher = AES.new(key, AES.MODE_CBC, iv)
    pt = cipher.decrypt(ct)
    return pkcs7_unpad(pt)

def hmac_sha256(key: bytes, data: bytes) -> bytes:
    """Generate HMAC-SHA256"""
    return hmac.new(key, data, hashlib.sha256).digest()

def log(message: str):
    """Simple log with timestamp"""
    print(f"[{time.strftime('%H:%M:%S')}] {message}")
def now_ms() -> int:
    """Return current time in milliseconds."""
    return int(time.time() * 1000)
