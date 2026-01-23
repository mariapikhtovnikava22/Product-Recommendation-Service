from fastapi import FastAPI

from settings.app import AppConfig
from web.routes import all_routers


def get_application() -> FastAPI:
    application = FastAPI(title=AppConfig.PROJECT_NAME, debug=AppConfig.DEBUG, version=AppConfig.VERSION)

    for router in all_routers:
        application.include_router(router)

    return application


app = get_application()
