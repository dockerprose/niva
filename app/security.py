import base64, hashlib, hmac, os, secrets
from cryptography.fernet import Fernet
from .config import encryption_secret, jwt_secret

def _fernet():
    key=base64.urlsafe_b64encode(hashlib.sha256(encryption_secret().encode()).digest())
    return Fernet(key)
def encrypt_key(plain:str)->str: return _fernet().encrypt(plain.encode()).decode()
def decrypt_key(cipher:str)->str: return _fernet().decrypt(cipher.encode()).decode()
def masked_hint(plain:str)->str: return "••••"+plain[-4:] if len(plain)>=4 else "••••"

# --- password hashing: PBKDF2-HMAC-SHA256, per-user salt ---
def _iterations(): return int(os.environ.get("NIVA_PBKDF2_ITERATIONS","600000"))
def hash_password(password:str)->str:
    salt=secrets.token_bytes(16); it=_iterations()
    dk=hashlib.pbkdf2_hmac("sha256",password.encode(),salt,it)
    return f"pbkdf2_sha256${it}${base64.b64encode(salt).decode()}${base64.b64encode(dk).decode()}"
def verify_password(password:str, stored:str)->bool:
    try:
        algo,it,salt,dk=stored.split("$")
        if algo!="pbkdf2_sha256": return False
        calc=hashlib.pbkdf2_hmac("sha256",password.encode(),base64.b64decode(salt),int(it))
        return hmac.compare_digest(calc,base64.b64decode(dk))
    except Exception: return False

# --- JWT HS256, coded (no external auth service) ---
import json, time
def _b64(b:bytes)->str: return base64.urlsafe_b64encode(b).rstrip(b"=").decode()
def _unb64(s:str)->bytes: return base64.urlsafe_b64decode(s+"="*(-len(s)%4))
def make_jwt(user_id, email=None, role="user", ttl=7*24*3600):
    now=int(time.time())
    header={"alg":"HS256","typ":"JWT"}
    payload={"sub":str(user_id),"email":email,"role":role,"iat":now,"exp":now+ttl,
             "jti":secrets.token_hex(16)}
    signing=_b64(json.dumps(header,separators=(",",":")).encode())+"."+_b64(json.dumps(payload,separators=(",",":")).encode())
    sig=hmac.new(jwt_secret().encode(),signing.encode(),hashlib.sha256).digest()
    return signing+"."+_b64(sig), payload
def verify_jwt(token:str):
    try:
        head,payload_b64,sig=token.split(".")
        signing=head+"."+payload_b64
        expect=hmac.new(jwt_secret().encode(),signing.encode(),hashlib.sha256).digest()
        if not hmac.compare_digest(expect,_unb64(sig)): return None
        header=json.loads(_unb64(head))
        if header.get("alg")!="HS256": return None
        payload=json.loads(_unb64(payload_b64))
        if payload.get("exp",0)<int(time.time()): return None
        return payload
    except Exception: return None
def token_hash(token:str)->str: return hashlib.sha256(token.encode()).hexdigest()
