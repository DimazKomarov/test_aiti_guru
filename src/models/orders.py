from sqlalchemy import ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.database import Base


class OrderModel(Base):
    __tablename__ = "orders"

    order_items_replied: Mapped[list["OrderItemModel"]] = relationship(
        back_populates="order_replied"
    )


class OrderItemModel(Base):
    __tablename__ = "order_items"

    order_id: Mapped[int] = mapped_column(ForeignKey("orders.id", ondelete="CASCADE"))
    product_id: Mapped[int] = mapped_column(
        ForeignKey("products.id", ondelete="CASCADE")
    )
    quantity: Mapped[int]
    price: Mapped[float]

    order_replied: Mapped["OrderModel"] = relationship(
        back_populates="order_items_replied"
    )
    product_replied: Mapped["ProductModel"] = relationship(
        back_populates="order_items_replied"
    )


class ProductModel(Base):
    __tablename__ = "products"

    name: Mapped[str]
    quantity: Mapped[int]
    price: Mapped[float]

    order_items_replied: Mapped[list["OrderItemModel"]] = relationship(
        back_populates="product_replied"
    )
