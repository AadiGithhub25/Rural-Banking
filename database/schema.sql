-- Enable PostGIS extension for geospatial operations
CREATE EXTENSION IF NOT EXISTS postgis;

-- Districts table with demographic information
CREATE TABLE districts (
    district_id SERIAL PRIMARY KEY,
    district_name VARCHAR(100) NOT NULL,
    state_name VARCHAR(100) NOT NULL,
    total_population INTEGER NOT NULL,
    rural_population INTEGER NOT NULL,
    urban_population INTEGER NOT NULL,
    literacy_rate DECIMAL(5, 2),
    sc_population INTEGER,
    st_population INTEGER,
    working_population INTEGER,
    location GEOGRAPHY(POINT, 4326),  -- WGS84 coordinate system
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Bank branches table
CREATE TABLE bank_branches (
    branch_id SERIAL PRIMARY KEY,
    district_id INTEGER REFERENCES districts(district_id),
    bank_name VARCHAR(100) NOT NULL,
    branch_name VARCHAR(200) NOT NULL,
    ifsc_code VARCHAR(11) UNIQUE,
    branch_type VARCHAR(20) CHECK (branch_type IN ('Rural', 'Semi-Urban', 'Urban', 'Metropolitan')),
    location GEOGRAPHY(POINT, 4326),
    operational_status VARCHAR(20) DEFAULT 'Active' CHECK (operational_status IN ('Active', 'Closed', 'Merged')),
    opening_date DATE,
    closure_date DATE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Branch closures tracking table
CREATE TABLE branch_closures (
    closure_id SERIAL PRIMARY KEY,
    branch_id INTEGER REFERENCES bank_branches(branch_id),
    closure_date DATE NOT NULL,
    closure_reason TEXT,
    affected_population INTEGER,
    nearest_alternative_branch_id INTEGER REFERENCES bank_branches(branch_id),
    distance_to_alternative DECIMAL(10, 2),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Accessibility metrics table
CREATE TABLE accessibility_metrics (
    metric_id SERIAL PRIMARY KEY,
    district_id INTEGER REFERENCES districts(district_id),
    calculation_date DATE NOT NULL,
    total_branches INTEGER,
    branches_per_100k_population DECIMAL(10, 2),
    avg_distance_to_nearest_branch DECIMAL(10, 2),
    population_within_5km INTEGER,
    population_beyond_5km INTEGER,
    accessibility_score DECIMAL(5, 2),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Impact scores table
CREATE TABLE impact_scores (
    score_id SERIAL PRIMARY KEY,
    district_id INTEGER REFERENCES districts(district_id),
    calculation_date DATE NOT NULL,
    demographic_vulnerability DECIMAL(5, 2),
    geographic_isolation DECIMAL(5, 2),
    banking_density DECIMAL(5, 2),
    overall_impact_score DECIMAL(5, 2),
    risk_category VARCHAR(20) CHECK (risk_category IN ('Low', 'Medium', 'High', 'Critical')),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create spatial indexes for performance
CREATE INDEX idx_districts_location ON districts USING GIST(location);
CREATE INDEX idx_branches_location ON bank_branches USING GIST(location);
CREATE INDEX idx_branches_district ON bank_branches(district_id);
CREATE INDEX idx_branches_status ON bank_branches(operational_status);
CREATE INDEX idx_closures_date ON branch_closures(closure_date);
CREATE INDEX idx_impact_scores_district ON impact_scores(district_id);
