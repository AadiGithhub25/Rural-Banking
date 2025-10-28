import pandas as pd
import numpy as np
from scipy.spatial.distance import cdist
from src.database import DatabaseManager

class GeospatialAnalyzer:
    """Performs geospatial analysis on banking infrastructure"""
    
    def __init__(self, db_manager):
        self.db = db_manager
    
    def calculate_haversine_distance(self, lat1, lon1, lat2, lon2):
        """
        Calculate distance between two points using Haversine formula
        Returns distance in kilometers
        """
        R = 6371  # Earth's radius in kilometers
        
        lat1, lon1, lat2, lon2 = map(np.radians, [lat1, lon1, lat2, lon2])
        
        dlat = lat2 - lat1
        dlon = lon2 - lon1
        
        a = np.sin(dlat/2)**2 + np.cos(lat1) * np.cos(lat2) * np.sin(dlon/2)**2
        c = 2 * np.arcsin(np.sqrt(a))
        
        return R * c
    
    def find_nearest_branch(self, district_coords, branch_coords):
        """Find nearest bank branch for each district"""
        distances = []
        nearest_branches = []
        
        for d_lat, d_lon in district_coords:
            min_dist = float('inf')
            nearest_idx = -1
            
            for idx, (b_lat, b_lon) in enumerate(branch_coords):
                dist = self.calculate_haversine_distance(d_lat, d_lon, b_lat, b_lon)
                if dist < min_dist:
                    min_dist = dist
                    nearest_idx = idx
            
            distances.append(min_dist)
            nearest_branches.append(nearest_idx)
        
        return distances, nearest_branches
    
    def calculate_branch_coverage(self, district_id, radius_km=5):
        """
        Calculate population covered within radius of active branches
        Uses PostGIS ST_DWithin for efficient spatial query
        """
        query = """
        SELECT 
            d.district_id,
            d.district_name,
            d.total_population,
            COUNT(b.branch_id) as branches_within_radius,
            ROUND(AVG(ST_Distance(d.location::geography, b.location::geography)) / 1000, 2) as avg_distance_km
        FROM districts d
        LEFT JOIN bank_branches b ON ST_DWithin(
            d.location::geography,
            b.location::geography,
            %s * 1000
        ) AND b.operational_status = 'Active'
        WHERE d.district_id = %s
        GROUP BY d.district_id, d.district_name, d.total_population
        """
        
        result = self.db.read_sql(query, params=(radius_km, district_id))
        return result
    
    def calculate_accessibility_metrics(self):
        """Calculate comprehensive accessibility metrics for all districts"""
        query = """
        WITH district_branch_stats AS (
            SELECT 
                d.district_id,
                d.district_name,
                d.total_population,
                d.rural_population,
                COUNT(b.branch_id) FILTER (WHERE b.operational_status = 'Active') as active_branches,
                COUNT(b.branch_id) FILTER (WHERE b.operational_status = 'Closed') as closed_branches
            FROM districts d
            LEFT JOIN bank_branches b ON d.district_id = b.district_id
            GROUP BY d.district_id, d.district_name, d.total_population, d.rural_population
        ),
        nearest_distances AS (
            SELECT DISTINCT ON (d.district_id)
                d.district_id,
                ROUND(CAST(ST_Distance(d.location::geography, b.location::geography) / 1000 AS NUMERIC), 2) as distance_to_nearest_km
            FROM districts d
            CROSS JOIN bank_branches b
            WHERE b.operational_status = 'Active'
            ORDER BY d.district_id, ST_Distance(d.location::geography, b.location::geography)
        )
        SELECT 
            dbs.*,
            nd.distance_to_nearest_km,
            ROUND(CAST((dbs.active_branches::DECIMAL / dbs.total_population) * 100000 AS NUMERIC), 2) as branches_per_100k,
            CASE 
                WHEN dbs.active_branches = 0 THEN 'Critical'
                WHEN nd.distance_to_nearest_km > 15 THEN 'High'
                WHEN nd.distance_to_nearest_km > 10 THEN 'Medium'
                ELSE 'Low'
            END as risk_level
        FROM district_branch_stats dbs
        LEFT JOIN nearest_distances nd ON dbs.district_id = nd.district_id
        ORDER BY nd.distance_to_nearest_km DESC NULLS FIRST
        """
        
        return self.db.read_sql(query)
    
    def analyze_closure_impact(self, closure_id):
        """Analyze impact of specific branch closure"""
        query = """
        SELECT 
            bc.closure_id,
            bb.branch_name,
            bb.bank_name,
            d.district_name,
            bc.closure_date,
            bc.affected_population,
            bc.distance_to_alternative,
            b_alt.branch_name as alternative_branch_name,
            ROUND(ST_Distance(bb.location::geography, b_alt.location::geography) / 1000, 2) as actual_distance_km
        FROM branch_closures bc
        JOIN bank_branches bb ON bc.branch_id = bb.branch_id
        JOIN districts d ON bb.district_id = d.district_id
        LEFT JOIN bank_branches b_alt ON bc.nearest_alternative_branch_id = b_alt.branch_id
        WHERE bc.closure_id = %s
        """
        
        return self.db.read_sql(query, params=(closure_id,))
