# Iron-House
pagina de gestion de gimnasio utilizando python para el backend 
# Iron-House API (FastAPI + PostgreSQL)

**Sin gestión de clases ni control de accesos. Pagos simulados (toggle a pagado).**

## Requisitos
- Python 3.11+
- PostgreSQL 14+

## Configuración
```bash
cp .env.example .env
# Edita DATABASE_URL
Instalación
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
Ejecutar
uvicorn app.main:app --reload
Visita: http://127.0.0.1:8000/docs
