from sqlalchemy import select

from src.models.orders import OrderItemModel, OrderModel
from src.repositories.base import BaseRepository


class OrderRepository(BaseRepository[OrderModel]):
    model = OrderModel

    def get_item(self, order_id: int, product_id: int) -> OrderItemModel | None:
        stmt = select(OrderItemModel).where(
            OrderItemModel.order_id == order_id, OrderItemModel.product_id == product_id
        )
        result = self.session.execute(stmt)
        return result.scalars().one_or_none()

    def add_item(
        self, order_id: int, product_id: int, quantity: int, price: float
    ) -> OrderItemModel:
        item = OrderItemModel(
            order_id=order_id, product_id=product_id, quantity=quantity, price=price
        )
        self.session.add(item)
        return item
