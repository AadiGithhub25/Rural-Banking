import pandas as pd
import numpy as np
from src.config import Config  
from src.database import DatabaseManager

class ImpactCalculator:
    """Calculates social impact scores for rural banking access"""
    
    def __init__(self, db_manager):
        self.db = db_manager
        self.config = Config()
        self.weights = self.config.VULNERABILITY_WEIGHTS
    
    def calculate_demographic_vulnerability(self, df):
        """
        Calculate demographic vulnerability score (0-100)
        Higher score = higher vulnerability
        """
        # Normalize metrics to 0-100 scale
        df['rural_score'] = (df['rural_percentage'] / 100) * 100
        df['literacy_score'] = ((100 - df['literacy_rate']) / 100) * 100
        df['sc_st_score'] = ((df['sc_percentage'] + df['st_percentage']) / 50) * 100
        
        df['demographic_vulnerability'] = (
            df['rural_score'] * 0.4 +
            df['literacy_score'] * 0.3 +
            df['sc_st_score'] * 0.3
        )
        
        return df
    
    def calculate_geographic_isolation(self, df):
        """
        Calculate geographic isolation score based on branch accessibility
        """
        # Distance-based scoring
        df['distance_score'] = np.minimum(df['distance_to_nearest_km'] / 20 * 100, 100)
        
        # Branch density scoring
        median_branches = df['branches_per_100k'].median()
        df['density_score'] = np.maximum(0, (median_branches - df['branches_per_100k']) / median_branches * 100)
        
        df['geographic_isolation'] = (
            df['distance_score'] * 0.6 +
            df['density_score'] * 0.4
        )
        
        return df
    
    def calculate_banking_density_score(self, df):
        """Calculate banking infrastructure density score"""
        # National average branches per 100k population (India ~14-15)
        national_avg = 14.5
        
        df['banking_density'] = np.maximum(0, 
            ((national_avg - df['branches_per_100k']) / national_avg) * 100
        )
        
        return df
    
    def calculate_overall_impact_score(self, df):
        """
        Calculate comprehensive impact score combining all factors
        Score range: 0-100 (higher = higher risk/impact)
        """
        df = self.calculate_demographic_vulnerability(df)
        df = self.calculate_geographic_isolation(df)
        df = self.calculate_banking_density_score(df)
        
        df['overall_impact_score'] = (
            df['demographic_vulnerability'] * 0.35 +
            df['geographic_isolation'] * 0.40 +
            df['banking_density'] * 0.25
        )
        
        # Categorize risk levels
        df['risk_category'] = pd.cut(
            df['overall_impact_score'],
            bins=[0, 25, 50, 75, 100],
            labels=['Low', 'Medium', 'High', 'Critical']
        )
        
        return df
    
    def get_district_impact_analysis(self):
        """Retrieve comprehensive district-level impact analysis"""
        query = """
        SELECT 
            d.district_id,
            d.district_name,
            d.state_name,
            d.total_population,
            d.rural_population,
            ROUND((d.rural_population::DECIMAL / d.total_population) * 100, 2) as rural_percentage,
            d.literacy_rate,
            ROUND((d.sc_population::DECIMAL / d.total_population) * 100, 2) as sc_percentage,
            ROUND((d.st_population::DECIMAL / d.total_population) * 100, 2) as st_percentage,
            COUNT(b.branch_id) FILTER (WHERE b.operational_status = 'Active') as active_branches,
            ROUND((COUNT(b.branch_id) FILTER (WHERE b.operational_status = 'Active')::DECIMAL / d.total_population) * 100000, 2) as branches_per_100k
        FROM districts d
        LEFT JOIN bank_branches b ON d.district_id = b.district_id
        GROUP BY d.district_id, d.district_name, d.state_name, d.total_population, 
                 d.rural_population, d.literacy_rate, d.sc_population, d.st_population
        """
        
        df = self.db.read_sql(query)
        
        # Add distance metrics from accessibility analysis
        accessibility_df = self.get_accessibility_data()
        df = df.merge(accessibility_df[['district_id', 'distance_to_nearest_km']], 
                     on='district_id', how='left')
        
        # Fill missing distances with high value (indicating no branches)
        df['distance_to_nearest_km'].fillna(50, inplace=True)
        
        # Calculate all impact scores
        df = self.calculate_overall_impact_score(df)
        
        return df
    
    def get_accessibility_data(self):
        """Helper function to get accessibility metrics"""
        query = """
        SELECT DISTINCT ON (d.district_id)
            d.district_id,
            ROUND(CAST(ST_Distance(d.location::geography, b.location::geography) / 1000 AS NUMERIC), 2) as distance_to_nearest_km
        FROM districts d
        CROSS JOIN bank_branches b
        WHERE b.operational_status = 'Active'
        ORDER BY d.district_id, ST_Distance(d.location::geography, b.location::geography)
        """
        
        return self.db.read_sql(query)
    
    def save_impact_scores(self, df):
        """Save calculated impact scores to database"""
        scores_df = df[[
            'district_id', 'demographic_vulnerability', 
            'geographic_isolation', 'banking_density', 
            'overall_impact_score', 'risk_category'
        ]].copy()
        
        scores_df['calculation_date'] = pd.Timestamp.now().date()
        
        return self.db.insert_dataframe(scores_df, 'impact_scores', if_exists='append')
