import logging

from sqlalchemy import text

from src.database import session_factory
from src.models.orders import OrderModel, ProductModel

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def create_products(session):
    products = [
        ProductModel(name="Ноутбук Lenovo", quantity=10, price=80000),
        ProductModel(name="Мышь Logitech", quantity=50, price=2500),
        ProductModel(name="Клавиатура Keychron", quantity=30, price=9000),
        ProductModel(name='Монитор LG 27"', quantity=20, price=30000),
    ]
    session.add_all(products)
    logger.info("Товары созданы")


def create_order(session):
    order = OrderModel()
    session.add(order)
    session.flush()
    logger.info(f"Создан заказ с id={order.id}")


def seed_data():
    with session_factory() as session:
        logger.info("Начинаем загрузку тестовых данных...")
        session.execute(
            text("TRUNCATE TABLE products, orders RESTART IDENTITY CASCADE;")
        )
        create_products(session)
        create_order(session)
        session.commit()
        logger.info("Тестовые данные успешно добавлены!")


def remove_seed_data():
    with session_factory() as session:
        session.query(OrderModel).delete()
        session.query(ProductModel).delete()
        session.commit()
        logger.info("Тестовые данные удалены!")
