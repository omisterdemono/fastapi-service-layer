# Лабораторна робота 4. Service Layer та бізнес-логіка

ПІБ: [Здрок Д.О.]
Група: [КНІТ-63М]
Дата: [04.12.2025]

## Product Management API

REST API для додатка з управлінням базою даних продуктів, з використанням Service Layer, бізнес-логікою, валідаціями та dependency injection.

## Опис проєкта

Цей проєкт реалізує повноцінний CRUD API для менеджменту продуктів через базу даних з використанням Service Layer. API дозволяє створювати, переглядати, оновлювати та видаляти продукти, а також масово оновлювати їх кількість або змінювати ціни.

## Функціональність

- Створення нового продукта
- Редагування продукта
- Видалення продукта
- Отримання даних одного продукта
- Отримання списку продуктів з пагінацією та фільтрацією за кількістю або ціною
- Зміна кількості наявних продуктів за ід
- Масова зміна ціни або кількості продуктів за масивом ід з дотриманням бізнес-логіки та валідацій

## Технології

- Python 3.11+
- FastAPI - вебфреймворк для створення API
- Pydantic - валідація даних
- Uvicorn - ASGI сервер
- PostgreSQL - база даних
- Docker - контейнер для бази даних
- SQLAlchemy 2.0 - асинхронне виконання запитів

## Встановлення

1. Клонуйте репозиторій:

```bash
git clone https://github.com/omisterdemono/fastapi-service-layer.git
cd fastapi-service-layer
```

2. Створіть віртуальне середовище:

```bash
python -m venv venv
```

3. Активуйте віртуальне середовище:

- Windows: venv\Scripts\activate (or source venv/Scripts/activate)
- Linux/Mac: source venv/bin/activate

4. Встановіть залежності:

```bash
pip install -r requirements.txt
```

5. Створіть локальний .env з полем DATABASE_URL

6. Встановіть і запустіть PostgreSQL за допомогою Docker:

```bash
docker run --name products-postgres -e POSTGRES_PASSWORD=postgres -e POSTGRES_DB=products_db -p 5432:5432 -d postgres:15
```

Перевірте підключення до бази даних:

```bash
docker exec -it products-postgres psql -U postgres -d products_db
```

## Запуск

```bash
uvicorn app.main:app --reload
```

Застосунок буде доступний за адресою: http://localhost:8000

## Документація API

- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## Аналіз предметної області

### Таблиця ресурсів

| Ресурс  | Основні атрибути                                                     | Типи даних                                               |
| ------- | -------------------------------------------------------------------- | -------------------------------------------------------- |
| Product | id, created_at, updated_at, name, description, price, stock_quantity | UUID, datetime, datetime, string, string, float, integer |

### Обов'язкові та необов'язкові поля

- **Обов'язкові:** id, created_at, name, price, stock_quantity
- **Необов'язкові:** description, updated_at,
- **Автоматично згенеровані:** id, created_at, updated_at (default = null)

### API Endpoints

| Method | Endpoint                              | Description                                                                            |
| ------ | ------------------------------------- | -------------------------------------------------------------------------------------- |
| POST   | `/products/`                          | Create a new product                                                                   |
| GET    | `/products/`                          | Get list of products (pagination, filter by price, name and quantity)                  |
| GET    | `/products/{product_id}`              | Get product by ID                                                                      |
| PATCH  | `/products/{product_id}`              | Update product                                                                         |
| DELETE | `/products/{product_id}`              | Delete product                                                                         |
| POST   | `/products/{product_id}/reduce-stock` | Change quantity of product in stock by product ID                                      |
| POST   | `/products/bulk-update-prices`        | Update price for selected percent for array of products selected by ID with validation |

#### Таблиця endpoints

| HTTP метод | Шлях URI                                | Опис                                    | Статус-коди        |
| ---------- | --------------------------------------- | --------------------------------------- | ------------------ |
| GET        | /api/products/                          | Get all products (pagianted, filtrated) | 200                |
| GET        | /api/products/{product_id}              | Get one product                         | 200, 404           |
| POST       | /api/products                           | Create product                          | 201, 400, 409      |
| PATCH      | /api/products/{product_id}              | Update product                          | 200, 400, 404, 409 |
| DELETE     | /api/products/{product_id}              | Delete product                          | 204, 404           |
| POST       | /api/products/{product_id}/reduce-stock | Change quantity                         | 201, 400, 404      |
| POST       | /api/products/bulk-update-prices        | Change price for array of products      | 201, 400, 404      |

## Обґрунтування

- Іменники у множині — стандарт REST.
- GET — безпечний та ідемпотентний.
- POST → 201 Created.
- PATCH використовується для часткового оновлення.
- DELETE → 204 No Content.
- 400 — некоректні дані, 404 — ресурс не знайдено, 409 — конфлікт (наприклад, назва товару вже існує).
- Query-фільтри масштабовані та відповідають REST.

### Приклади використання

#### Отримання продукта

```json
GET /products/1
{
  "name": "Lemon",
  "description": "Shiny yellow fruit from Spain",
  "price": 1,
  "stock_quantity": 7,
  "id": 4,
  "created_at": "2025-11-30T14:34:28.937810Z",
  "updated_at": null
}
```

#### Створення продукта

```json
POST /products/
{
  "name": "Orange",
  "description": "Sweet fruit from Turkey",
  "price": 2.31,
  "stock_quantity": 20
}
```

#### Редагування продукта

```json
PATCH /products/1
{
  "name": "Orange",
  "description": "Sweet fruit from Turkey",
  "price": 2.31,
  "stock_quantity": 20
}
```

**Пояснення**: при створенні продукта, всі поля є обов'язковими, крім `description`, а при редагуванні - усі поля опціональні. Використовується метод PATCH, щоб змінити лише ті поля, які необхідно. При редагуванні також автоматично оновиться поле `updated_at`.

#### Список продуктів з фільтрацією

```json
GET /products/?skip=0&limit=100&min_price=1&min_quantity=10
[
  {
    "name": "Apple",
    "description": "Red apples from Ukraine",
    "price": 1.23,
    "stock_quantity": 10,
    "id": 5,
    "created_at": "2025-11-30T14:36:08.997700Z",
    "updated_at": null
  },
  {
    "name": "Orange",
    "description": "Sweet fruit from Turkey",
    "price": 2.31,
    "stock_quantity": 20,
    "id": 6,
    "created_at": "2025-11-30T14:36:35.779016Z",
    "updated_at": null
  }
]
```

**Пояснення**: користувач може ввести мінімальну кількість продуктів, які треба пропустити (за умовчанням 0), кількість продуктів до показу на сторінці, відфільтрувати продукти за мінімальною ціною (від введеного числа й більше), за кількістю на складі (від введеного числа й вище), або за назвою (виведуться всі продукти, де в назві є введене слово).

#### Оновлення кількості продукта

```json
POST products/6/reduce-stock?quantity=30
{
  "name": "Orange",
  "description": "Sweet fruit from Turkey",
  "price": 2.31,
  "stock_quantity": 4,
  "id": 6,
  "created_at": "2025-11-30T14:36:35.779016Z",
  "updated_at": "2025-11-30T14:39:11.305692Z"
}
```

**Пояснення**: користувач вводить ід продукта та кількість, на яку планує замінити існуючу `stock_quantity`, поле `updated_at` оновиться автоматично. Після успішного редагування, повернеться весь об'єкт з оновленням.

#### Масова зміна цін на продукти у відсотках

```json
POST /products/bulk-update-prices
[
  {
    "name": "Lemon",
    "description": "Shiny yellow fruit from Spain",
    "price": 1.1,
    "stock_quantity": 7,
    "id": 4,
    "created_at": "2025-11-30T14:34:28.937810Z",
    "updated_at": "2025-11-30T14:40:31.002447Z"
  },
  {
    "name": "Apple",
    "description": "Red apples from Ukraine",
    "price": 1.35,
    "stock_quantity": 10,
    "id": 5,
    "created_at": "2025-11-30T14:36:08.997700Z",
    "updated_at": "2025-11-30T14:40:31.002447Z"
  }
]
```
**Пояснення**: Користувач вводить масив ід продуктів, які хоче змінити, й відсоток, на скільки планує змінити ціну у всіх вказаних продуктах. Проводиться валідація, чи ціна продукту не буде змінена на 50% або більше, в іншому випадку виведеться помилка. Перевіряється також наявність продуктів. Якщо хоча б по одному продукту валідація не проходить, уся транзакція скасовується.

#### Фільтрація продуктів

```
GET http://localhost:8000/api/products/4
GET http://localhost:8000/api/products/?skip=0&limit=100&min_price=1&min_quantity=10
GET http://localhost:8000/api/products/?skip=0&limit=100&name=Lemon
```

#### Скріншоти

1. Створення продукта (POST /products/)
   ![Створення продукта (POST /products/)](screenshots/create_product.jpg)

2. Конфлікт при створенні продукта (POST /products/)
   ![Конфлікт при створенні продукта (POST /products/)](screenshots/create_conflict.jpg)

3. Видалення продукта (DELETE /products/1)
   ![Видалення продукта](screenshots/delete_product.jpg)

4. Продукт не знайдено при видаленні (DELETE /products/1)
   ![Продукт не знайдено при видаленні](screenshots/delete_not_found.jpg)

5. Отримати продукт по ід (GET /products/1)
   ![Отримати продукт по ід](screenshots/get_one.jpg)

6. Продукт не знайдено (GET /products/1)
   ![Продукт не знайдено](screenshots/not_found.jpg)

7. Отримати багато продуктів з пагінацією (GET /products/?skip=0&limit=100)
   ![Отримати багато продуктів з пагінацією](screenshots/get_many_filtered.jpg)

8. Отримати продукти з фільтрацією по назві (GET /products/?name=Lemon)
   ![Отримати продукти з фільтрацією по назві](screenshots/get_by_name.jpg)

9. Оновити продукт (PATCH /products/1)
   ![Оновити продукт](screenshots/update.jpg)

10. Помилка валідації (POST /products)
    ![Помилка валідації](screenshots/validation_error.jpg)

11. Змінити кількість продуктів по ід (POST /products/1/reduce-stock)
    ![Змінити кількість продуктів по ід](screenshots/reduce_quantity.jpg)

12. Масове оновлення ціни продуктів за масивом ід (POST /products/bulk-update-prices)
    ![Масове оновлення ціни продуктів за масивом ід](screenshots/price_bulk_update.jpg)

13. Ціна занадто висока (POST /products/bulk-update-prices)
    ![Ціна занадто висока](screenshots/price_too_high.jpg)

14. Ціна занадто низька (POST /products/bulk-update-prices)
    ![Ціна занадто низька](screenshots/price_too_low.jpg)

## Реалізовані особливості

- **Валідація даних**: використано Pydantic Field з обмеженнями min_length, max_length
- **Пагінація**: параметри skip та limit для GET /products/
- **Фільтрація**: можливість фільтрувати за назвою, мінімальною ціною або кількістю продукта
- **Документація**: детальні описи всіх ендпоінтів
- **Обробка помилок**: коректні HTTP статус коди та повідомлення
- **Робота з реляційною базою даних**: використовується PostgreSQL
- **Робота з Docker**: база даних контейнеризована
- **Реалізація Repository Pattern**: архітектурний шаблон інкапсулює логіку доступу до даних
- **Асинхронність**: використовується SQLAlchemy для асинхронного виконання запитів
- **Бізнес-логіка**: Service layer відділяє бізнес-операції
- **Dependency Injection**:автоматичне створення та впровадження залежностей

## Контрольні запитання

1. **Яку роль відіграє service layer у архітектурі вебдодатків та які переваги надає його використання?**

Service layer інкапсулює бізнес-логіку додатка й відокремлює її від веб-рівня (роутерів) та рівня доступу до даних. Це забезпечує чистішу архітектуру, дає можливість повторно використовувати логіку в різних частинах системи, спрощує тестування та дозволяє уникати дублювання коду.

2. **Як працює система dependency injection у FastAPI та які основні способи визначення залежностей ви знаєте?**

FastAPI використовує декларативний стиль dependency injection: залежності оголошуються у параметрах функцій через `Depends()`. FastAPI автоматично створює, кешує та передає об’єкти. Основні способи:

- звичайні функції-залежності;
- залежності з параметрами;
- залежності-класи (через `__call__`);
- контекстні залежності з `yield` для створення/закриття ресурсів (наприклад, сесії БД).

3. **У чому полягає різниця між валідацією даних на рівні Pydantic схем та бізнес-валідацією у service layer?**

Pydantic схеми виконують структурну та типову валідацію (правильні типи, довжина, формат, діапазони).  
Service layer відповідає за бізнес-валідацію: правила, що залежать від домену (наприклад, “знижка не може перевищувати 50%”, “товару має вистачати на складі”).  
Перша гарантує коректність вхідних даних, друга — коректність бізнес-логіки.

4. **Чому важливо відокремлювати бізнес-логіку від роутерів та як це впливає на підтримуваність коду?**

Роутери повинні відповідати лише за обробку HTTP-рівня, а не за логіку роботи додатка. Відокремлення дозволяє зробити код читабельнішим, менше залежним від фреймворку, легшим у тестуванні й масштабуванні. Це зменшує кількість побічних ефектів і спрощує підтримку у великих проєктах.

5. **Які принципи проектування варто враховувати при організації service layer для забезпечення масштабованості додатка?**

- Single Responsibility Principle — кожен сервіс має виконувати одну роль.
- Чіткі кордони між сервісами та шаром доступу до даних.
- Мінімальні залежності та слабке зв’язування.
- Використання інтерфейсів або абстракцій для репозиторіїв.
- Уникнення бізнес-логіки в моделях та роутерах.
- Можливість розширення без модифікації існуючих компонентів (Open–Closed Principle).

6. **Як dependency injection спрощує тестування компонентів додатка та які переваги це надає при розробці?**

DI дозволяє підмінювати реальні залежності (наприклад, БД) на фейкові або мок-об’єкти під час тестування. Це дає змогу писати ізольовані юніт-тести, не залежати від реальних ресурсів і тестувати логіку швидко та надійно. Також це спрощує інтеграційні тести й робить компоненти взаємозамінними.

7. **Яким чином організація коду з service layer сприяє дотриманню принципу Single Responsibility Principle?**

Service layer розділяє відповідальності:

- роутери — за HTTP та інфраструктурну логіку;
- сервіси — за бізнес-логіку;
- репозиторії — за роботу з базою даних.

Це дозволяє кожному компоненту виконувати лише одну роль, зменшуючи складність, підвищуючи можливість повторного використання та спрощуючи внесення змін.

