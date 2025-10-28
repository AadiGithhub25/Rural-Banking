import psycopg2
from psycopg2.extras import RealDictCursor
from sqlalchemy import create_engine
import pandas as pd
from src.config import Config

class DatabaseManager:
    """Manages database connections and operations"""
    
    def __init__(self):
        self.config = Config()
        self.engine = None
        self.connection = None
        
    def connect(self):
        """Establish database connection"""
        try:
            self.connection = psycopg2.connect(
                host=self.config.DB_HOST,
                port=self.config.DB_PORT,
                database=self.config.DB_NAME,
                user=self.config.DB_USER,
                password=self.config.DB_PASSWORD
            )
            self.engine = create_engine(self.config.get_database_url())
            print("Database connection established successfully")
            return True
        except Exception as e:
            print(f"Error connecting to database: {str(e)}")
            return False
    
    def execute_query(self, query, params=None, fetch=True):
        """Execute SQL query and return results"""
        try:
            cursor = self.connection.cursor(cursor_factory=RealDictCursor)
            cursor.execute(query, params)
            
            if fetch:
                results = cursor.fetchall()
                cursor.close()
                return results
            else:
                self.connection.commit()
                cursor.close()
                return True
        except Exception as e:
            print(f"Error executing query: {str(e)}")
            self.connection.rollback()
            return None
    
    def read_sql(self, query, params=None):
        """Read SQL query into pandas DataFrame"""
        try:
            return pd.read_sql(query, self.engine, params=params)
        except Exception as e:
            print(f"Error reading SQL: {str(e)}")
            return None
    
    def insert_dataframe(self, df, table_name, if_exists='append'):
        """Insert pandas DataFrame into database table"""
        try:
            df.to_sql(table_name, self.engine, if_exists=if_exists, index=False)
            print(f"Successfully inserted {len(df)} rows into {table_name}")
            return True
        except Exception as e:
            print(f"Error inserting DataFrame: {str(e)}")
            return False
    
    def close(self):
        """Close database connections"""
        if self.connection:
            self.connection.close()
        if self.engine:
            self.engine.dispose()
        print("Database connections closed")
