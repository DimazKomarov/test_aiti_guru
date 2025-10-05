from pydantic import BaseModel


class OrderItemSchema(BaseModel):
    product_id: int
    quantity: int
