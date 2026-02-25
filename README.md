# Smart Inventory & Sales Prediction API

Backend API for inventory management, sales tracking, and basic stock prediction.

## Tech Stack
- Python
- FastAPI
- SQLAlchemy
- PostgreSQL (or SQLite fallback)
- JWT Authentication
- Docker

## Folder Structure
```text
inventory-api/
├── app/
│   ├── models/
│   │   ├── __init__.py
│   │   ├── entities.py
│   │   └── schemas.py
│   ├── routes/
│   │   ├── __init__.py
│   │   ├── auth.py
│   │   ├── products.py
│   │   ├── reports.py
│   │   └── sales.py
│   ├── services/
│   │   ├── auth.py
│   │   └── dependencies.py
│   ├── database/
│   │   ├── __init__.py
│   │   └── db.py
│   └── main.py
├── requirements.txt
├── README.md
└── Dockerfile
```

## Features

### Core
- User registration and login with JWT
- Add / update / delete / list products
- Record sales
- Auto stock update after sale
- Low stock alert API
- Monthly sales report API

### Advanced
- Basic sales prediction API
- Predict next month stock based on average sales from the last 3 months

## Environment Variables

| Variable | Description | Default |
|---|---|---|
| `DATABASE_URL` | SQLAlchemy DB URL | `sqlite:///./inventory.db` |
| `SECRET_KEY` | JWT signing secret | `change-me-in-production` |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | Access token expiry in minutes | `60` |

## Run Locally

```bash
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Swagger UI:
- `http://127.0.0.1:8000/docs`

## Docker

```bash
docker build -t inventory-api .
docker run -p 8000:8000 inventory-api
```

## API Endpoints

### Auth
- `POST /auth/register`
- `POST /auth/login`

### Products (JWT required)
- `POST /products`
- `GET /products`
- `PUT /products/{product_id}`
- `DELETE /products/{product_id}`

### Sales (JWT required)
- `POST /sales`

### Reports (JWT required)
- `GET /reports/low-stock`
- `GET /reports/monthly-sales?months=6`
- `GET /reports/predict-stock`

## Example Flow
1. Register or login and copy JWT token.
2. Use `Authorize` in Swagger with `Bearer <token>`.
3. Create products.
4. Record sales to auto-deduct stock.
5. Call reports:
   - Low stock alerts
   - Monthly sales totals
   - Next month stock prediction
