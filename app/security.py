import base64, hashlib, os
from cryptography.fernet import Fernet
def _fernet():
    secret=os.environ.get("NIVA_KEY_ENCRYPTION_SECRET","dev-secret-change-me")
    key=base64.urlsafe_b64encode(hashlib.sha256(secret.encode()).digest())
    return Fernet(key)
def encrypt_key(plain:str)->str: return _fernet().encrypt(plain.encode()).decode()
def decrypt_key(cipher:str)->str: return _fernet().decrypt(cipher.encode()).decode()
