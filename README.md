# Ответы на теоретические вопросы

## Схема БД

### Таблица категорий

```sql
CREATE TABLE categories (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    parent_id INT NULL,
    CONSTRAINT fk_parent FOREIGN KEY (parent_id) REFERENCES categories (id) ON DELETE CASCADE
);
```

### Таблица номенклатуры

```sql
CREATE TABLE products (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    quantity INT NOT NULL DEFAULT 0,
    price DECIMAL(10,2) NOT NULL,
    category_id INT NOT NULL,
    CONSTRAINT fk_category FOREIGN KEY (category_id) REFERENCES categories (id) ON DELETE RESTRICT
);
```

### Таблица клиентов

```sql
CREATE TABLE customers (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    address TEXT
);
```

### Таблица заказов

```sql
CREATE TABLE orders (
    id SERIAL PRIMARY KEY,
    customer_id INT NOT NULL,
    order_date TIMESTAMP DEFAULT NOW(),
    CONSTRAINT fk_customer FOREIGN KEY (customer_id) REFERENCES customers (id) ON DELETE CASCADE
);
```

### Таблица товаров в заказе

```sql
CREATE TABLE order_items (
    order_id INT NOT NULL,
    product_id INT NOT NULL,
    quantity INT NOT NULL,
    price DECIMAL(10,2) NOT NULL, -- фиксируем цену на момент заказа
    PRIMARY KEY (order_id, product_id),
    CONSTRAINT fk_order FOREIGN KEY (order_id) REFERENCES orders (id) ON DELETE CASCADE,
    CONSTRAINT fk_product FOREIGN KEY (product_id) REFERENCES products (id) ON DELETE RESTRICT
);
```


## SQL запросы

### Получение информации о сумме товаров, заказанных под каждого клиента

```sql
SELECT c.name AS customer_name,
       SUM(oi.quantity * oi.price) AS total_amount
FROM customers c
JOIN orders o ON o.customer_id = c.id
JOIN order_items oi ON oi.order_id = o.id
GROUP BY c.id, c.name;
```

### Найти количество дочерних элементов первого уровня вложенности для категорий номенклатуры

```sql
SELECT parent.id AS category_id,
       parent.name AS category_name,
       COUNT(child.id) AS child_count
FROM categories parent
LEFT JOIN categories child ON child.parent_id = parent.id
GROUP BY parent.id, parent.name;
```

### View «Топ-5 самых покупаемых товаров за последний месяц»

```sql
CREATE OR REPLACE VIEW top5_products_last_month AS
SELECT p.name AS product_name,
       (SELECT c1.name
        FROM categories c1
        WHERE c1.id = (
            WITH RECURSIVE cat_path AS (
                SELECT c.id, c.parent_id, c.name
                FROM categories c
                WHERE c.id = p.category_id
                UNION ALL
                SELECT c2.id, c2.parent_id, c2.name
                FROM categories c2
                JOIN cat_path cp ON cp.parent_id = c2.id
            )
            SELECT id FROM cat_path WHERE parent_id IS NULL
        )
       ) AS root_category,
       SUM(oi.quantity) AS total_sold
FROM order_items oi
JOIN orders o ON o.id = oi.order_id
JOIN products p ON p.id = oi.product_id
WHERE o.order_date >= date_trunc('month', CURRENT_DATE)
GROUP BY p.id, p.name, p.category_id
ORDER BY total_sold DESC
LIMIT 5;
```

### Анализ и оптимизация

#### Потенциальные проблемы:

1. Рекурсивный CTE для получения категории верхнего уровня будет очень дорогим на больших объемах данных.

2. JOIN order_items + orders + products на сотнях тысяч строк в день → нагрузка на диски/CPU.

3. LIMIT 5 после сортировки → всё равно будет происходить сортировка по всей выборке.

#### Варианты оптимизации

##### Денормализация категорий

Добавить поле root_category_id в таблицу products (вычисляется при вставке/обновлении). Тогда запрос станет гораздо проще, без рекурсивного CTE.

##### Индексы

orders(order_date) для выборки по месяцу;

order_items(product_id) и order_items(order_id) для джойнов;

products(category_id).

##### Материализованный view / агрегированная таблица продаж

Хранить предагрегированные продажи (product_id, date, total_qty). Тогда запрос топ-5 за месяц будет выполняться очень быстро.

##### Шардинг/партиционирование orders и order_items по дате

Например, order_items_2025_10, order_items_2025_11. Это позволит уменьшить объем данных при выборке за последний месяц.

## Описание проекта

REST API для управления заказами и товарами.
Реализован сервис «Добавление товара в заказ», который:

* принимает order_id, product_id и quantity;

* увеличивает количество, если товар уже есть в заказе;

*  проверяет остаток на складе;

*  при нехватке товара возвращает ошибку 400 Bad Request.

Проект построен на FastAPI, с использованием SQLAlchemy ORM, Alembic для миграций и PostgreSQL как основной базой данных.

Контейнеризация выполнена через Docker и docker-compose.

## Пример HTTP-запроса по добавлению товара в заказ

#### Запрос

```json
POST /orders/1/items

{
  "product_id": 2,
  "quantity": 5
}
```

#### Ответ

```json
{
  "message": "Item added successfully"
}
```

## Установка и запуск приложения

### Команды для установки и запуска приложения

```bash
git clone https://github.com/DimazKomarov/test_aiti_guru.git

cd test_aiti_guru

docker-compose up --build
```

После запуска в контейнерах будут автоматически созданы база данных, выполнены миграции и загружены тестовые данные.

#### Приложение будет доступно по адресу: http://localhost:8000

#### Swagger UI: http://localhost:8000/docs