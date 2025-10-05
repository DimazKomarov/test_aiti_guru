from src.models.orders import ProductModel
from src.repositories.base import BaseRepository


class ProductRepository(BaseRepository[ProductModel]):
    model = ProductModel

    def update_quantity(self, product: ProductModel, delta: int) -> None:
        product.quantity += delta
        self.session.add(product)
