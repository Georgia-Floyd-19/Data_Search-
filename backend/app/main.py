from fastapi import FastAPI

from app.api.v1 import connectors as connectors_router
from app.api.v1 import dictionary as dictionary_router
from app.api.v1 import semantic_dictionary as semantic_router
from app.api.v1 import translation as translation_router
from app.api.v1 import security as security_router
from app.core.database import Base, engine
from app.core.config import settings

app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="Plateforme d'exploration de donnees en langage naturel",
)

app.include_router(connectors_router.router)
app.include_router(dictionary_router.router)
app.include_router(semantic_router.router)
app.include_router(translation_router.router)
app.include_router(security_router.router)


@app.get("/")
async def root():
    return {
        "message": f"Bienvenue sur {settings.APP_NAME}",
        "version": settings.APP_VERSION,
    }


@app.get("/health")
async def health():
    return {"status": "ok"}


@app.on_event("startup")
async def startup():
    Base.metadata.create_all(bind=engine)