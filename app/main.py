from fastapi import FastAPI
from .database import Base, engine
from . import models
from .routers import users, plans, memberships, payments, invoices, evaluations, notifications, reports
import os

app = FastAPI(title=os.getenv("APP_NAME", "FitHub API"))

# Crear tablas (para demo). En producción: usar Alembic.
Base.metadata.create_all(bind=engine)

app.include_router(users.router)
app.include_router(plans.router)
app.include_router(memberships.router)
app.include_router(payments.router)
app.include_router(invoices.router)
app.include_router(evaluations.router)
app.include_router(notifications.router)
app.include_router(reports.router)

@app.get("/")
def root():
    return {"msg": "IRON HOUSE API ok (sin clases ni accesos, pagos simulados)"}
