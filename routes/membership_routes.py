import requests
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from config.settings import PLAYFAB_TITLE_ID, PLAYFAB_SECRET_KEY
from services.stripe_service import grant_free_membership_cash


router = APIRouter()


class FreeCashRequest(BaseModel):
    session_ticket: str


@router.post("/membership/free-cash")
async def free_membership_cash(body: FreeCashRequest):
    # PlayFab ID client se nahi, session ticket se lete hain
    response = requests.post(
        f"https://{PLAYFAB_TITLE_ID}.playfabapi.com/Server/AuthenticateSessionTicket",
        headers={"X-SecretKey": PLAYFAB_SECRET_KEY},
        json={"SessionTicket": body.session_ticket},
        timeout=10,
    )
    if not response.ok:
        raise HTTPException(status_code=401, detail="Invalid session ticket")

    playfab_id = response.json()["data"]["UserInfo"]["PlayFabId"]
    await grant_free_membership_cash(playfab_id)
    return {"ok": True}
