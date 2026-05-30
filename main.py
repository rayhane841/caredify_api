# pyright: reportMissingImports=false
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
from sms_router import router as sms_router

load_dotenv()

app = FastAPI(title="Caredify API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(sms_router)

@app.get("/")
def root():
    return {"status": "Caredify API running ✅"}