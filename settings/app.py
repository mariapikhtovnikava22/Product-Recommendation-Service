from .base import env


DEFAULT_PORT = 8000


class AppConfig:
    HOST = env.str("APP_HOST", default="0.0.0.0")
    PORT = env.int("APP_PORT", default=DEFAULT_PORT)
    VERSION = env.str("VERSION", default="local")
    DEBUG = env.bool("DEBUG", default=False)
    PROJECT_NAME = env.str("PROJECT_NAME", default="product-recommendation-service")
    PROTOCOL = env.str("APP_PROTOCOL", default="http")

    CSV_PATH = env.str("CSV_PATH", default=r"app/data")
