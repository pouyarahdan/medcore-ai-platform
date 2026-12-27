
import os


class Settings:
    PROJECT_NAME = os.getenv(
        "MEDCORE_PROJECT_NAME",
        "MedCore AI Platform"
    )

    VERSION = os.getenv(
        "MEDCORE_VERSION",
        "0.1.0-dev"
    )

    DEBUG = os.getenv(
        "MEDCORE_DEBUG",
        "False"
    ).lower() == "true"


settings = Settings()
