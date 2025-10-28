import os
from dotenv import load_dotenv
from urllib.parse import quote_plus

load_dotenv()

class Config:
    USE_SQLITE = os.getenv('USE_SQLITE', 'False').lower() == 'true'
    
    if USE_SQLITE:
        DB_PATH = os.getenv('DB_PATH', 'data/rural_banking.db')
    else:
        DB_HOST = os.getenv('DB_HOST', 'localhost')
        DB_PORT = os.getenv('DB_PORT', '5432')
        DB_NAME = os.getenv('DB_NAME', 'postgres')
        DB_USER = os.getenv('DB_USER', 'postgres')
        DB_PASSWORD = os.getenv('DB_PASSWORD', '')
    
    RAW_DATA_PATH = 'data/raw/'
    PROCESSED_DATA_PATH = 'data/processed/'
    OUTPUT_PATH = 'outputs/'
    
    CRITICAL_DISTANCE_KM = int(os.getenv('CRITICAL_DISTANCE_KM', '5'))
    POPULATION_THRESHOLD = int(os.getenv('POPULATION_THRESHOLD', '10000'))
    VULNERABILITY_WEIGHTS = {
        'population_density': 0.25,
        'rural_percentage': 0.30,
        'literacy_rate': 0.15,
        'sc_st_percentage': 0.15,
        'distance_to_branch': 0.15
    }
    
    @classmethod
    def get_database_url(cls):
        if cls.USE_SQLITE:
            return f'sqlite:///{cls.DB_PATH}'
        else:
            encoded_password = quote_plus(cls.DB_PASSWORD)
            return f'postgresql://{cls.DB_USER}:{encoded_password}@{cls.DB_HOST}:{cls.DB_PORT}/{cls.DB_NAME}'
