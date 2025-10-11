from fastapi import FastAPI, Query, Request
from pydantic import BaseModel
from typing import List, Dict
from uuid import uuid4
from time import time
import psycopg2
from psycopg2.extras import RealDictCursor

app = FastAPI()

LOGS: List[Dict] = []
database_url = "postgresql://appuser:apppass@localhost:5432/securelog"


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

# def addLog(ip, data):
#     LOGS.append({
#         "id": str(uuid4()),
#         "timestamp": int(time()),
#         "ip": ip,
#         "data": data,
#     })

def fetchLogs(size, offset) -> List[Dict]:
    with getConnection() as conn, conn.cursor(cursor_factory=RealDictCursor) as cur:
        cur.execute(
            "SELECT id, timestamp, ip, data FROM logs ORDER BY timestamp ASC LIMIT %s OFFSET %s;",
            (size, offset),
        )
        rows = cur.fetchall()
        # RealDictCursor returns dicts already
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

@app.get("/")
def root():
    return {"Message": "Hello World"}

@app.post("/api/v1/encrypt", response_model=EncryptResponse)
async def encrypt(request_body: EncryptRequest, request: Request):
    key = request_body.key
    data = request_body.data
    encrypted = f"{data[::-1]}_{key}"
    if request.client:
        addLog(request.client.host, f"encrypt:{data}")
    else:
        addLog("unknown", f"encrypt:{data}")
    return {"data": encrypted}

@app.post("/api/v1/decrypt", response_model=DecryptResponse)
async def decrypt(request_body: DecryptRequest, request: Request):
    key = request_body.key
    data = request_body.data
    if data.endswith(f"_{key}"):
        data = data[: -len(f"_{key}")]
    decrypted = data[::-1]
    if request.client:
        addLog(request.client.host, f"decrypt:{data}")
    else:
        addLog("unknown", f"decrypt:{data}")
    return {"data": decrypted}

@app.get("/api/v1/logs")
async def getLogs(size: int = Query(10, ge=1, le=100), offset: int = Query(0, ge=0)):
    return fetchLogs(size=size, offset=offset)