from pydantic_settings import BaseSettings
from typing import Optional

class Settings(BaseSettings):
    # Database
    DATABASE_URL: str = "postgresql+asyncpg://postgres:your_password@localhost/cancer_genomics"
    
    # API Configuration
    API_TITLE: str = "Cancer Genomics Analysis API"
    API_VERSION: str = "1.0.0"
    DEBUG: bool = True
    
    # CORS
    CORS_ORIGINS: list = ["http://localhost:3000", "http://localhost:5173"]
    
    # ML Model paths
    MODEL_SAVE_PATH: str = "./models"
    DATA_PATH: str = "./data/raw"
    
    # Analysis settings
    MIN_TRAINING_SAMPLES: int = 400
    TEST_SIZE: float = 0.2
    RANDOM_STATE: int = 42
    
    class Config:
        env_file = ".env"
        case_sensitive = True

settings = Settings()
