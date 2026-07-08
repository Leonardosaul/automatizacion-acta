from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from app.controller.web.auth_controller import router as web_auth_router
from app.controller.api.auth_controller import router as api_auth_router

from app.controller.web.dashboard_controller import router as web_dashboard_router
from app.controller.api.dashboard_controller import router as api_dashboard_router

def create_app() -> FastAPI:
    app = FastAPI(title="Automatizacion de Actas")

    app.mount(
        "/static",
        StaticFiles(directory="app/static"),
        name="static"
    )

    app.include_router(web_auth_router)
    app.include_router(api_auth_router)

    app.include_router(web_dashboard_router)
    app.include_router(api_dashboard_router)

    return app