import psycopg2
from dotenv import load_dotenv
import os

# Load environment variables
load_dotenv()

# Print what was loaded
print('Environment variables loaded:')
print(f'  DB_HOST: {os.getenv("DB_HOST")}')
print(f'  DB_PORT: {os.getenv("DB_PORT")}')
print(f'  DB_NAME: {os.getenv("DB_NAME")}')
print(f'  DB_USER: {os.getenv("DB_USER")}')
print(f'  DB_PASSWORD: {os.getenv("DB_PASSWORD")}')

# Try to connect
print('\nAttempting connection...')
try:
    conn = psycopg2.connect(
        host=os.getenv('DB_HOST', 'localhost'),
        port=os.getenv('DB_PORT', '5432'),
        database=os.getenv('DB_NAME', 'rural_banking_db'),
        user=os.getenv('DB_USER', 'postgres'),
        password=os.getenv('DB_PASSWORD', 'postgres123')
    )
    print('✓ Connection successful!')
    conn.close()
except Exception as e:
    print(f'✗ Connection failed: {e}')
