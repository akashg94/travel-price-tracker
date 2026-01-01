import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.database import init_db
from app.core.config import get_settings

from app.api.v1.system import router as system_router
from app.api.v1.trips import router as trips_router
from app.api.v1.flights import router as flights_router

settings = get_settings()

app = FastAPI(title="Travel Price Tracker API")

# CORS: allow your frontend (Vite runs on 5173)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
def startup_event():
    print("🚀 Starting Travel Price Tracker API...")
    print(f"📊 Database: {settings.DB_NAME}@{settings.DB_HOST}")
    init_db()
    print("✅ Database initialized successfully")

# Routers
app.include_router(system_router, prefix=settings.API_PREFIX)
app.include_router(trips_router, prefix=settings.API_PREFIX)
app.include_router(flights_router, prefix=settings.API_PREFIX)

# Root
@app.get("/")
def root():
    return {"status": "ok", "service": "Travel Price Tracker"}

if __name__ == "__main__":
    uvicorn.run(
        "app.main:app",
        host=settings.API_HOST,
        port=settings.API_PORT,
        reload=settings.API_RELOAD,
    )
