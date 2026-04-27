from pydantic import BaseModel, Field


class LeadCreate(BaseModel):
    name: str = Field(..., description="Ім'я ліда", example="Іван Іванов")
    phone: str = Field(..., description="Номер телефону ліда", example="+380991234567")
    country: str = Field(
        ...,
        min_length=2,
        max_length=2,
        pattern="^[A-Z]{2}$",
        description="Код країни (ISO 3166-1 alpha-2)",
        example="UA",
    )
    offer_id: int = Field(..., description="ID оффера", example=1)
    affiliate_id: int = Field(
        ..., description="ID партнера (має збігатися з ID в токені)", example=1
    )


class LeadResponse(BaseModel):
    status: str = Field(..., example="success")
    message: str = Field(..., example="Lead received")
