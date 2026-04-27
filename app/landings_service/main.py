from fastapi import FastAPI, Depends, HTTPException, status
from app.shared.auth import get_current_affiliate
from app.shared.models import Affiliate
from app.landings_service.schemas import LeadCreate, LeadResponse
from app.shared.redis_client import push_lead_to_queue
import json

app = FastAPI(
    title="Landings Service",
    description="Сервіс для прийому лідів від партнерів. Забезпечує валідацію та чергування лідів для подальшої обробки.",
    version="1.0.0",
)


@app.post(
    "/lead",
    response_model=LeadResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Прийом нового ліда",
    description="Приймає дані ліда, перевіряє відповідність affiliate_id та відправляє в чергу Redis.",
    responses={
        403: {
            "description": "Affiliate ID mismatch - ID в тілі запиту не збігається з токеном"
        },
        401: {"description": "Unauthorized - Невалідний або відсутній токен"},
    },
)
async def create_lead(
    lead: LeadCreate, current_affiliate: Affiliate = Depends(get_current_affiliate)
):
    if lead.affiliate_id != current_affiliate.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=f"Affiliate ID mismatch: token ID is {current_affiliate.id}, but request body has {lead.affiliate_id}",
        )

    lead_dict = lead.model_dump()
    await push_lead_to_queue(json.dumps(lead_dict))

    return {"status": "success", "message": "Lead received"}
