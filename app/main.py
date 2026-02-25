from fastapi import FastAPI

from app.database.db import Base, engine
from app.routes import auth, products, reports, sales


Base.metadata.create_all(bind=engine)

app = FastAPI(title="Smart Inventory & Sales Prediction API", version="1.0.0")

app.include_router(auth.router)
app.include_router(products.router)
app.include_router(sales.router)
app.include_router(reports.router)


@app.get("/")
def health():
    return {"status": "ok", "message": "Inventory API is running"}
