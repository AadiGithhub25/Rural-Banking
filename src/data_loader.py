import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from src.database import DatabaseManager

class DataLoader:
    """Handles loading and processing of raw data"""
    
    def __init__(self, db_manager):
        self.db = db_manager
    
    def generate_sample_bank_data(self, num_branches=100):
        """Generate realistic sample bank branch data"""
        np.random.seed(42)
        
        banks = ['State Bank of India', 'Punjab National Bank', 'Bank of Baroda', 
                 'HDFC Bank', 'ICICI Bank', 'Axis Bank', 'Union Bank of India']
        
        branch_types = ['Rural', 'Semi-Urban', 'Urban', 'Metropolitan']
        type_weights = [0.40, 0.30, 0.20, 0.10]  # More rural branches
        
        data = {
            'branch_name': [f"Branch_{i}" for i in range(num_branches)],
            'bank_name': np.random.choice(banks, num_branches),
            'branch_type': np.random.choice(branch_types, num_branches, p=type_weights),
            'latitude': np.random.uniform(18.5, 22.5, num_branches),
            'longitude': np.random.uniform(73.0, 76.0, num_branches),
            'opening_date': [datetime.now() - timedelta(days=np.random.randint(365*5, 365*20)) 
                           for _ in range(num_branches)],
            'operational_status': np.random.choice(['Active', 'Closed'], num_branches, p=[0.85, 0.15])
        }
        
        df = pd.DataFrame(data)
        df['ifsc_code'] = df.apply(lambda x: f"{x['bank_name'][:4].upper()}{np.random.randint(100000, 999999)}", axis=1)
        
        return df
    
    def generate_sample_census_data(self, num_districts=50):
        """Generate realistic sample census demographic data"""
        np.random.seed(42)
        
        states = ['Maharashtra', 'Gujarat', 'Madhya Pradesh', 'Rajasthan']
        
        data = {
            'district_name': [f"District_{i}" for i in range(num_districts)],
            'state_name': np.random.choice(states, num_districts),
            'total_population': np.random.randint(500000, 5000000, num_districts),
            'rural_percentage': np.random.uniform(50, 85, num_districts),
            'literacy_rate': np.random.uniform(55, 85, num_districts),
            'sc_percentage': np.random.uniform(8, 20, num_districts),
            'st_percentage': np.random.uniform(5, 40, num_districts),
            'latitude': np.random.uniform(18.5, 22.5, num_districts),
            'longitude': np.random.uniform(73.0, 76.0, num_districts)
        }
        
        df = pd.DataFrame(data)
        df['rural_population'] = (df['total_population'] * df['rural_percentage'] / 100).astype(int)
        df['urban_population'] = df['total_population'] - df['rural_population']
        df['sc_population'] = (df['total_population'] * df['sc_percentage'] / 100).astype(int)
        df['st_population'] = (df['total_population'] * df['st_percentage'] / 100).astype(int)
        df['working_population'] = (df['total_population'] * np.random.uniform(0.35, 0.45, num_districts)).astype(int)
        
        return df
    
    def load_csv_data(self, filepath):
        """Load data from CSV file"""
        try:
            df = pd.read_csv(filepath)
            print(f"Successfully loaded {len(df)} rows from {filepath}")
            return df
        except Exception as e:
            print(f"Error loading CSV: {str(e)}")
            return None
    
    def save_to_csv(self, df, filename):
        """Save DataFrame to CSV"""
        try:
            filepath = f"data/processed/{filename}"
            df.to_csv(filepath, index=False)
            print(f"Data saved to {filepath}")
            return True
        except Exception as e:
            print(f"Error saving CSV: {str(e)}")
            return False
