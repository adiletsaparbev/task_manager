from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from data_base.database import Base, engine
from routers import router as tasks_router

app = FastAPI(title="Geeks Tasks API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
async def startup():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

app.include_router(tasks_router, prefix="/api/v1")