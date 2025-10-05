from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from src.database import get_session
from src.schemas.orders import OrderItemSchema
from src.services.order_service import OrderService

router = APIRouter()


@router.post("/orders/{order_id}/items")
def add_order_item(
    order_id: int,
    order_item: OrderItemSchema,
    session: Annotated[Session, Depends(get_session)],
) -> dict[str, str]:
    service = OrderService(session)
    return service.add_order_item(order_id, order_item.product_id, order_item.quantity)
