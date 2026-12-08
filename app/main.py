from fastapi import FastAPI
from pydantic import BaseModel, Field

app = FastAPI(
    title="Mini Árkalkulátor API",
    version="1.0.1",
    description="Példa üzleti alkalmazás CI/CD pipeline demonstrálásához.",
)


class PriceRequest(BaseModel):
    unit_price: float = Field(..., gt=0, description="Nettó egységár (Ft)")
    quantity: int = Field(..., ge=1, description="Mennyiség (db)")
    vat_rate: float = Field(27.0, ge=0, le=100, description="ÁFA kulcs (%)")
    discount_percent: float = Field(0.0, ge=0, le=100, description="Kedvezmény (%)")


class PriceResponse(BaseModel):
    net_total: float
    discount_amount: float
    vat_amount: float
    gross_total: float


@app.get("/", tags=["General"])
def root():
    """Főoldal alapinformációkkal és a fontosabb végpontokkal."""
    return {
        "message": "Mini Árkalkulátor API működik",
        "version": "1.0.1",
        "docs": "/docs",
        "health": "/health",
    }


@app.get("/health", tags=["Operations"])
def health_check():
    """Üzemeltetési végpont a sandbox környezet és a smoke test számára."""
    return {"status": "ok", "service": "price-calculator", "version": "1.0.1"}


@app.post("/calculate", response_model=PriceResponse, tags=["Business Logic"])
def calculate_price(payload: PriceRequest):
    """Kiszámítja a kedvezménnyel csökkentett nettó, ÁFA és bruttó végösszeget."""
    subtotal = payload.unit_price * payload.quantity
    discount_amount = round(subtotal * (payload.discount_percent / 100), 2)
    net_total = round(subtotal - discount_amount, 2)
    vat_amount = round(net_total * (payload.vat_rate / 100), 2)
    gross_total = round(net_total + vat_amount, 2)

    return PriceResponse(
        net_total=net_total,
        discount_amount=discount_amount,
        vat_amount=vat_amount,
        gross_total=gross_total,
    )