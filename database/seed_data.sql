-- Insert sample districts (Maharashtra example)
INSERT INTO districts (district_name, state_name, total_population, rural_population, urban_population, literacy_rate, sc_population, st_population, working_population, location)
VALUES
    ('Dhule', 'Maharashtra', 2050862, 1534789, 516073, 72.80, 205086, 820344, 920388, ST_SetSRID(ST_MakePoint(74.7749, 20.9042), 4326)),
    ('Nandurbar', 'Maharashtra', 1648295, 1434655, 213640, 64.38, 164830, 1093316, 740533, ST_SetSRID(ST_MakePoint(74.2444, 21.3717), 4326)),
    ('Jalgaon', 'Maharashtra', 4229917, 2938542, 1291375, 78.20, 422992, 633739, 1903463, ST_SetSRID(ST_MakePoint(75.5626, 20.9974), 4326)),
    ('Ahmednagar', 'Maharashtra', 4543083, 3179758, 1363325, 79.05, 908617, 181723, 2044387, ST_SetSRID(ST_MakePoint(74.7380, 19.0948), 4326)),
    ('Nashik', 'Maharashtra', 6107187, 3370798, 2736389, 82.31, 671792, 793590, 2748234, ST_SetSRID(ST_MakePoint(73.7898, 19.9975), 4326));

-- Insert sample bank branches
INSERT INTO bank_branches (district_id, bank_name, branch_name, ifsc_code, branch_type, location, operational_status, opening_date)
VALUES
    (1, 'State Bank of India', 'Dhule Main Branch', 'SBIN0001234', 'Urban', ST_SetSRID(ST_MakePoint(74.7749, 20.9042), 4326), 'Active', '2005-03-15'),
    (1, 'Bank of Maharashtra', 'Sakri Rural Branch', 'MAHB0005678', 'Rural', ST_SetSRID(ST_MakePoint(74.6890, 20.8512), 4326), 'Closed', '2008-06-20'),
    (2, 'Punjab National Bank', 'Nandurbar Branch', 'PUNB0009012', 'Semi-Urban', ST_SetSRID(ST_MakePoint(74.2444, 21.3717), 4326), 'Active', '2010-01-10'),
    (2, 'Central Bank of India', 'Shahada Branch', 'CBIN0003456', 'Rural', ST_SetSRID(ST_MakePoint(74.4721, 21.5461), 4326), 'Closed', '2012-09-05'),
    (3, 'State Bank of India', 'Jalgaon Main', 'SBIN0007890', 'Urban', ST_SetSRID(ST_MakePoint(75.5626, 20.9974), 4326), 'Active', '2003-11-25'),
    (3, 'HDFC Bank', 'Pachora Branch', 'HDFC0001122', 'Semi-Urban', ST_SetSRID(ST_MakePoint(75.3594, 20.6700), 4326), 'Active', '2015-04-12'),
    (4, 'ICICI Bank', 'Ahmednagar Urban', 'ICIC0003344', 'Urban', ST_SetSRID(ST_MakePoint(74.7380, 19.0948), 4326), 'Active', '2007-07-18'),
    (4, 'Bank of India', 'Sangamner Branch', 'BKID0005566', 'Rural', ST_SetSRID(ST_MakePoint(74.2117, 19.5645), 4326), 'Active', '2009-02-14'),
    (5, 'Axis Bank', 'Nashik Road Branch', 'UTIB0007788', 'Metropolitan', ST_SetSRID(ST_MakePoint(73.7898, 19.9975), 4326), 'Active', '2011-12-01'),
    (5, 'Union Bank of India', 'Igatpuri Branch', 'UBIN0009900', 'Rural', ST_SetSRID(ST_MakePoint(73.5613, 19.6952), 4326), 'Active', '2006-08-30');

-- Insert branch closures
INSERT INTO branch_closures (branch_id, closure_date, closure_reason, affected_population, nearest_alternative_branch_id, distance_to_alternative)
VALUES
    (2, '2023-03-15', 'Low transaction volume and operational costs', 45000, 1, 12.5),
    (4, '2023-06-20', 'Merger with nearby branch', 32000, 3, 18.3);

-- Calculate and insert initial accessibility metrics
INSERT INTO accessibility_metrics (district_id, calculation_date, total_branches, branches_per_100k_population, avg_distance_to_nearest_branch, population_within_5km, population_beyond_5km, accessibility_score)
SELECT 
    d.district_id,
    CURRENT_DATE,
    COUNT(b.branch_id) as total_branches,
    ROUND((COUNT(b.branch_id)::DECIMAL / d.total_population) * 100000, 2) as branches_per_100k,
    15.5 as avg_distance,  -- Placeholder, calculated in application
    d.urban_population + (d.rural_population * 0.3) as pop_within_5km,
    d.rural_population * 0.7 as pop_beyond_5km,
    65.5 as accessibility_score  -- Placeholder, calculated in application
FROM districts d
LEFT JOIN bank_branches b ON d.district_id = b.district_id AND b.operational_status = 'Active'
GROUP BY d.district_id, d.total_population, d.urban_population, d.rural_population;
