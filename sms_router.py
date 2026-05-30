# pyright: reportMissingImports=false
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
import httpx

router = APIRouter()

# ✅ Clés directement dans le code (pour PFE académique)
INFOBIP_API_KEY  = "ae6e5abae1cee232dc28c7f3a4e345a8-11f6bade-2078-440f-8b93-4acbdc92ad0b"
INFOBIP_BASE_URL = "4k9m96.api.infobip.com"

class SmsRequest(BaseModel):
    to: str
    message: str

@router.post("/send-sms")
async def send_sms(req: SmsRequest):

    if not req.to.startswith('+'):
        raise HTTPException(
            status_code=400,
            detail="Format: +21612345678"
        )

    url = f"https://{INFOBIP_BASE_URL}/sms/2/text/single"

    payload = {
        "from": "CAREDIFY",
        "to":   req.to,
        "text": req.message
    }

    headers = {
        "Authorization": f"App {INFOBIP_API_KEY}",
        "Content-Type":  "application/json",
        "Accept":        "application/json"
    }

    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(
                url,
                json=payload,
                headers=headers,
                timeout=10.0
            )
            data = response.json()

            if response.status_code == 200:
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
                    detail=str(data)
                )

    except httpx.TimeoutException:
        raise HTTPException(status_code=408, detail="Timeout")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))