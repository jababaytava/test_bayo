from fastapi import FastAPI, Depends, Query
from datetime import datetime
from typing import Dict, List, Any
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import and_
from app.shared.db import get_db
from app.shared.auth import get_current_affiliate
from app.shared.models import Lead, Affiliate
from pydantic import BaseModel, Field

app = FastAPI(
    title="Core Service - Analytics",
    description="Сервіс аналітики лідів. Надає інформацію про отримані ліди з можливістю групування за датою або оффером.",
    version="1.0.0",
)


class LeadSchema(BaseModel):
    id: int = Field(..., description="Унікальний ID ліда", example=1)
    name: str = Field(..., description="Ім'я ліда", example="Іван Іванов")
    phone: str = Field(..., description="Номер телефону", example="+380991234567")
    country: str = Field(..., description="Код країни", example="UA")
    offer_id: int = Field(..., description="ID оффера", example=1)
    created_at: datetime = Field(
        ..., description="Дата та час створення", example="2024-04-27T10:00:00"
    )

    class Config:
        from_attributes = True


class GroupedLeads(BaseModel):
    count: int = Field(..., description="Кількість лідів у групі", example=1)
    leads: List[LeadSchema] = Field(..., description="Список лідів у групі")


class AnalyticsResponse(BaseModel):
    total_count: int = Field(..., description="Загальна кількість лідів", example=10)
    grouping: str = Field(
        ..., description="Тип групування (date або offer)", example="date"
    )
    data: Dict[str, GroupedLeads] = Field(
        ...,
        description="Згруповані дані. Ключ - дата (YYYY-MM-DD) або offer_id",
    )


@app.get(
    "/leads",
    response_model=AnalyticsResponse,
    summary="Отримання аналітики лідів",
    description="Повертає список лідів, згрупованих за датою або оффером, за вказаний період часу.",
    responses={
        401: {"description": "Unauthorized - Невалідний або відсутній токен"},
    },
)
async def get_leads(
    date_from: datetime = Query(
        ..., description="Початкова дата (ISO формат)", example="2024-01-01T00:00:00"
    ),
    date_to: datetime = Query(
        ..., description="Кінцева дата (ISO формат)", example="2024-12-31T23:59:59"
    ),
    group: str = Query(
        ...,
        pattern="^(date|offer)$",
        description="Поле для групування: 'date' або 'offer'",
        example="date",
    ),
    current_affiliate: Affiliate = Depends(get_current_affiliate),
    db: AsyncSession = Depends(get_db),
):
    query = select(Lead).where(
        and_(
            Lead.affiliate_id == current_affiliate.id,
            Lead.created_at >= date_from,
            Lead.created_at <= date_to,
        )
    )

    result = await db.execute(query)
    leads = result.scalars().all()

    response = {"total_count": len(leads), "grouping": group, "data": {}}

    if group == "date":
        for lead in leads:
            date_str = lead.created_at.date().isoformat()
            if date_str not in response["data"]:
                response["data"][date_str] = {"count": 0, "leads": []}
            response["data"][date_str]["count"] += 1
            response["data"][date_str]["leads"].append(LeadSchema.model_validate(lead))

    elif group == "offer":
        for lead in leads:
            offer_id = str(lead.offer_id)
            if offer_id not in response["data"]:
                response["data"][offer_id] = {"count": 0, "leads": []}
            response["data"][offer_id]["count"] += 1
            response["data"][offer_id]["leads"].append(LeadSchema.model_validate(lead))

    return response
