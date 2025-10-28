import os
import re
from pathlib import Path

# 1. Fix .env
env_content = '''USE_SQLITE=False
DB_HOST=db.mjzbenlskqckcwnnrvwj.supabase.co
DB_PORT=5432
DB_NAME=postgres
DB_USER=postgres
DB_PASSWORD=Aadiruralbank@123
CRITICAL_DISTANCE_KM=5
POPULATION_THRESHOLD=10000'''

with open('.env', 'w', encoding='utf-8') as f:
    f.write(env_content)
print('✓ Fixed .env')

# 2. Fix config.py
config_content = '''import os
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
'''

Path('src').mkdir(exist_ok=True)
with open('src/config.py', 'w', encoding='utf-8') as f:
    f.write(config_content)
print('✓ Fixed src/config.py')

# 3. Fix main.py SQL queries
with open('main.py', 'r', encoding='utf-8') as f:
    main_content = f.read()

# Replace ROUND functions
main_content = re.sub(
    r'ROUND\(ST_Distance\(d\.location::geography, b\.location::geography\) / 1000, 2\)',
    'ROUND(CAST(ST_Distance(d.location::geography, b.location::geography) / 1000 AS NUMERIC), 2)',
    main_content
)
main_content = re.sub(
    r'ROUND\(\(dbs\.active_branches::DECIMAL / dbs\.total_population\) \* 100000, 2\)',
    'ROUND(CAST((dbs.active_branches::DECIMAL / dbs.total_population) * 100000 AS NUMERIC), 2)',
    main_content
)

with open('main.py', 'w', encoding='utf-8') as f:
    f.write(main_content)
print('✓ Fixed main.py SQL queries')

print('\n✓✓✓ ALL FIXES APPLIED ✓✓✓')
print('\nNow run: python main.py')
