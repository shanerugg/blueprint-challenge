from fastapi import FastAPI, Query, Request, HTTPException
from pydantic import BaseModel
from typing import List, Dict, Optional
from uuid import uuid4
from time import time
import psycopg2
from psycopg2.extras import RealDictCursor
import base64
from cryptography.hazmat.primitives import serialization, hashes
from cryptography.hazmat.primitives.asymmetric import rsa, padding
from cryptography.hazmat.backends import default_backend

app = FastAPI()
database_url = "postgresql://appuser:apppass@localhost:5432/securelog"
# Enter your postgres database url here  ^ ^ (not sure if this is the same for everyone)

def getConnection():
    return psycopg2.connect(database_url)

def init_db():
    with getConnection() as conn, conn.cursor() as cur:
        cur.execute("""
            CREATE TABLE IF NOT EXISTS logs (
                id UUID PRIMARY KEY,
                timestamp BIGINT NOT NULL,
                ip TEXT NOT NULL,
                data TEXT NOT NULL
            );
        """)
        conn.commit()


@app.on_event("startup")
def on_startup():
    init_db()

def addLog(ip: str, data: str):
    with getConnection() as conn, conn.cursor() as cur:
        cur.execute(
            "INSERT INTO logs (id, timestamp, ip, data) VALUES (%s, %s, %s, %s);",
            (str(uuid4()), int(time()), ip, data),
        )
        conn.commit()

def fetchLogs(size, offset) -> List[Dict]:
    with getConnection() as conn, conn.cursor(cursor_factory=RealDictCursor) as cur:
        cur.execute(
            "SELECT id, timestamp, ip, data FROM logs ORDER BY timestamp DESC LIMIT %s OFFSET %s;",
            (size, offset),
        )
        rows = cur.fetchall()
        return rows

class EncryptRequest(BaseModel):
    key: str
    data: str

class EncryptResponse(BaseModel):
    data: str

class DecryptRequest(BaseModel):
    key: str
    data: str

class DecryptResponse(BaseModel):
    data: str

class GenerateKeysResponse(BaseModel):
    public_key: str
    private_key: str

@app.get("/")
def root():
    return {"message": "hello world"}

@app.post("/api/v1/generate-keys", response_model=GenerateKeysResponse)
async def generate_keys():
    """Generate a new RSA key pair"""
    try:
        private_key = rsa.generate_private_key(
            public_exponent=65537,
            key_size=1024,
            backend=default_backend()
        )
        
        public_key = private_key.public_key()
        
        private_pem = private_key.private_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PrivateFormat.PKCS8,
            encryption_algorithm=serialization.NoEncryption()
        )

        public_pem = public_key.public_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PublicFormat.SubjectPublicKeyInfo
        )
        
        return {
            "public_key": public_pem.decode('utf-8'),
            "private_key": private_pem.decode('utf-8')
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Key generation failed: {str(e)}")

@app.post("/api/v1/encrypt", response_model=EncryptResponse)
async def encrypt(request_body: EncryptRequest, request: Request):
    public_key = serialization.load_pem_public_key(
        request_body.key.encode('utf-8'),
        backend=default_backend()
    )
    
    encrypted_bytes = public_key.encrypt(
        request_body.data.encode('utf-8'),
        padding.OAEP(
            mgf=padding.MGF1(algorithm=hashes.SHA256()),
            algorithm=hashes.SHA256(),
            label=None
        )
    )
    
    encrypted_b64 = base64.b64encode(encrypted_bytes).decode('utf-8')
    
    client_ip = request.client.host if request.client else "unknown"
    addLog(client_ip, f"encrypt:{request_body.data[:50]}...")
    
    return {"data": encrypted_b64}

@app.post("/api/v1/decrypt", response_model=DecryptResponse)
async def decrypt(request_body: DecryptRequest, request: Request):
    private_key = serialization.load_pem_private_key(
        request_body.key.encode('utf-8'),
        password=None,
        backend=default_backend()
    )
    
    encrypted_bytes = base64.b64decode(request_body.data)
    
    decrypted_bytes = private_key.decrypt(
        encrypted_bytes,
        padding.OAEP(
            mgf=padding.MGF1(algorithm=hashes.SHA256()),
            algorithm=hashes.SHA256(),
            label=None
        )
    )
    
    decrypted_text = decrypted_bytes.decode('utf-8')
    
    client_ip = request.client.host if request.client else "unknown"
    addLog(client_ip, f"decrypt:success")
    
    return {"data": decrypted_text}


@app.get("/api/v1/logs")
async def getLogs(size: int = Query(100, ge=1, le=100), offset: int = Query(0, ge=0)):
    return fetchLogs(size=size, offset=offset)