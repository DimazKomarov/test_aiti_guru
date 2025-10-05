from typing import Any

from fastapi import HTTPException
from sqlalchemy.orm import Session

from src.repositories.order import OrderRepository
from src.repositories.product import ProductRepository


class OrderService:
    def __init__(self, session: Session):
        self.products = ProductRepository(session)
        self.orders = OrderRepository(session)
        self.session = session

    def add_order_item(
        self, order_id: int, product_id: int, quantity: int
    ) -> dict[str, Any]:
        order = self.orders.get_by_id(order_id)
        if not order:
            raise HTTPException(status_code=404, detail="Order not found")

        product = self.products.get_by_id(product_id)
        if not product:
            raise HTTPException(status_code=404, detail="Product not found")

        if product.quantity < quantity:
            raise HTTPException(status_code=400, detail="Not enough product in stock")

        item = self.orders.get_item(order_id, product_id)
        if item:
            item.quantity += quantity
        else:
            self.orders.add_item(order_id, product_id, quantity, product.price)

        self.products.update_quantity(product, -quantity)

        self.session.commit()

        return {"message": "Item added successfully"}
