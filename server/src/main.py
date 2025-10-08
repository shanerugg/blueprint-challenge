from fastapi import FastAPI, Query, Request
from pydantic import BaseModel
from typing import List, Dict
from uuid import uuid4
from time import time

app = FastAPI()

LOGS: List[Dict] = []

def addLog(ip, data):
    LOGS.append({
        "id": str(uuid4()),
        "timestamp": int(time()),
        "ip": ip,
        "data": data,
    })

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
async def getLogs(size: int = Query(10,ge=1,le=100), offset: int = Query(0,ge=0)):
    return LOGS[offset:offset+size]