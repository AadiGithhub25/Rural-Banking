import psycopg2
from dotenv import load_dotenv
import os

load_dotenv()

print('Connecting to Supabase...')
conn = psycopg2.connect(
    host=os.getenv('DB_HOST'),
    port=os.getenv('DB_PORT'),
    database=os.getenv('DB_NAME'),
    user=os.getenv('DB_USER'),
    password=os.getenv('DB_PASSWORD')
)
print('✓ Connected!')

cursor = conn.cursor()

# Enable PostGIS
print('Enabling PostGIS extension...')
cursor.execute('CREATE EXTENSION IF NOT EXISTS postgis;')
conn.commit()
print('✓ PostGIS enabled')

# Load schema
print('Loading schema...')
with open('database/schema.sql', 'r', encoding='utf-8') as f:
    schema_sql = f.read()
    cursor.execute(schema_sql)
    conn.commit()
print('✓ Schema loaded')

# Check tables created
cursor.execute("SELECT tablename FROM pg_tables WHERE schemaname='public';")
tables = cursor.fetchall()
print(f'\n✓ Created tables: {[t[0] for t in tables]}')

cursor.close()
conn.close()
print('\n✓ Setup complete!')
