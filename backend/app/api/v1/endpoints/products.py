"""Product endpoints - Demo mode."""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.database import get_db

router = APIRouter()


@router.get("", response_model=dict)
async def list_products(
    db: Session = Depends(get_db),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
):
    """List products - Demo mode with hardcoded data."""
    # Datos de demo hardcodeados (3 productos)
    demo_products = [
        {
            "id": "prod-001",
            "name": "Teclado Mecánico RGB Pro",
            "description": "Teclado con switches azules y iluminación RGB personalizable",
            "price": 129.99,
            "currency": "MXN",
            "commission_rate": 15.0,
            "category": "Tecnología",
            "status": "active",
            "network": "Awin",
        },
        {
            "id": "prod-002",
            "name": "Mouse Gaming Ergonómico",
            "description": "Mouse inalámbrico con alta precisión y 7 botones programables",
            "price": 69.99,
            "currency": "MXN",
            "commission_rate": 12.0,
            "category": "Tecnología",
            "status": "active",
            "network": "Amazon Afiliados",
        },
        {
            "id": "prod-003",
            "name": "Monitor 27\" 4K UltraWide",
            "description": "Monitor con panel IPS 4K, alta precisión de color y 144Hz",
            "price": 499.99,
            "currency": "MXN",
            "commission_rate": 10.0,
            "category": "Tecnología",
            "status": "active",
            "network": "Awin",
        },
    ]
    
    total = len(demo_products)
    start = (page - 1) * page_size
    end = start + page_size
    page_products = demo_products[start:end]
    
    return {
        "products": page_products,
        "total": total,
        "page": page,
        "page_size": page_size,
        "total_pages": 1,
    }