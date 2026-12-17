import base64, hashlib, hmac, os, time
from fastapi import Header, HTTPException
from backend.config import SECRET_KEY

def hash_pw(p: str, salt: str = None) -> str:
    salt = salt or os.urandom(8).hex()
    return salt + "$" + hashlib.pbkdf2_hmac("sha256", p.encode(), salt.encode(), 100_000).hex()

def verify_pw(p: str, h: str) -> bool: return hmac.compare_digest(hash_pw(p, h.split("$")[0]), h)

def make_token(uid: int) -> str:
    body = f"{uid}:{int(time.time()) + 86400}"
    return base64.urlsafe_b64encode(f"{body}:{hmac.new(SECRET_KEY.encode(), body.encode(), 'sha256').hexdigest()}".encode()).decode()

def current_user(authorization: str = Header(None)) -> int:
    try:
        body, sig = base64.urlsafe_b64decode(authorization.split()[1]).decode().rsplit(":", 1)
        uid, exp = body.split(":")
        if hmac.compare_digest(sig, hmac.new(SECRET_KEY.encode(), body.encode(), "sha256").hexdigest()) and int(exp) > time.time():
            return int(uid)
    except Exception: pass
    raise HTTPException(401, "Invalid or missing token")
