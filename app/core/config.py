# app/core/config.py
# Central configuration: loads .env into the environment and exposes settings
# so the rest of the app never reads os.environ directly.

import os

from dotenv import load_dotenv

# Load variables from a local .env file (if present) before anything reads them.
load_dotenv()

# App settings with safe defaults for local development.
APP_ENV: str = os.getenv("APP_ENV", "development")
PORT: int = int(os.getenv("PORT", "8000"))


class Settings:
    app_env: str = APP_ENV
    port: int = PORT


settings = Settings()