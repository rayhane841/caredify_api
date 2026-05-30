# pyright: reportMissingImports=false
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
import httpx
import os

router = APIRouter()

class SmsRequest(BaseModel):
    to: str
    message: str

@router.post("/send-sms")
async def send_sms(req: SmsRequest):
    api_key  = os.getenv("ae6e5abae1cee232dc28c7f3a4e345a8-11f6bade-2078-440f-8b93-4acbdc92ad0b")
    base_url = os.getenv("4k9m96.api.infobip.com")

    if not api_key or not base_url:
        raise HTTPException(
            status_code=500,
            detail="Infobip non configuré"
        )

    if not req.to.startswith('+'):
        raise HTTPException(
            status_code=400,
            detail="Format numéro invalide. Requis: +21612345678"
        )

    url = f"https://{base_url}/sms/2/text/advanced"

    payload = {
        "messages": [
            {
                "destinations": [{"to": req.to}],
                "from": "CAREDIFY",
                "text": req.message
            }
        ]
    }

    headers = {
        "Authorization": f"App {api_key}",
        "Content-Type": "application/json",
        "Accept": "application/json"
    }

    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(
                url,
                json=payload,
                headers=headers,
                timeout=10.0
            )
            if response.status_code == 200:
                data = response.json()
                return {
                    "status": "sent",
                    "to": req.to,
                    "message_id": data.get(
                        "messages", [{}]
                    )[0].get("messageId", "")
                }
            else:
                raise HTTPException(
                    status_code=response.status_code,
                    detail=response.text
                )
    except httpx.TimeoutException:
        raise HTTPException(
            status_code=408,
            detail="Timeout — Infobip ne répond pas"
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))