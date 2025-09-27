from fastapi import FastAPI
from .routes import router
from .database import init_db

# Buat instance FastAPI
app = FastAPI(title="ERP + AI + Data")

# Include router
app.include_router(router)

# Startup event: inisialisasi database
@app.on_event("startup")
def on_startup():
    init_db()
    print("Database initialized. Ready to run ERP + AI + Data system.")

# Root endpoint optional
@app.get("/")
def root():
    return {"message": "ERP + AI + Data system is running."}
