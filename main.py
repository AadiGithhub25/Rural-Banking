import os
import sys
from datetime import datetime
from src.database import DatabaseManager
from src.data_loader import DataLoader
from src.geospatial_analyzer import GeospatialAnalyzer
from src.impact_calculator import ImpactCalculator
from src.visualizations import Visualizer

def setup_directories():
    """Create necessary directories if they don't exist"""
    directories = [
        'data/raw',
        'data/processed',
        'outputs/charts',
        'outputs/reports'
    ]
    
    for directory in directories:
        os.makedirs(directory, exist_ok=True)
    print("Directories set up successfully")

def initialize_database():
    """Initialize database connection and load schema"""
    db = DatabaseManager()
    if db.connect():
        print("Database initialized successfully")
        return db
    else:
        print("Failed to initialize database")
        sys.exit(1)

def load_sample_data(db):
    """Generate and load sample data"""
    loader = DataLoader(db)
    
    print("\n=== Generating Sample Data ===")
    
    # Generate sample census data
    census_df = loader.generate_sample_census_data(num_districts=50)
    loader.save_to_csv(census_df, 'sample_census_data.csv')
    print(f"Generated {len(census_df)} districts")
    
    # Generate sample bank branch data
    branches_df = loader.generate_sample_bank_data(num_branches=200)
    loader.save_to_csv(branches_df, 'sample_bank_branches.csv')
    print(f"Generated {len(branches_df)} bank branches")
    
    return census_df, branches_df

def perform_geospatial_analysis(db):
    """Perform geospatial analysis"""
    print("\n=== Performing Geospatial Analysis ===")
    
    analyzer = GeospatialAnalyzer(db)
    
    # Calculate accessibility metrics
    accessibility_df = analyzer.calculate_accessibility_metrics()
    print(f"Calculated accessibility for {len(accessibility_df)} districts")
    
    return accessibility_df

def calculate_impact_scores(db):
    """Calculate social impact scores"""
    print("\n=== Calculating Impact Scores ===")
    
    calculator = ImpactCalculator(db)
    impact_df = calculator.get_district_impact_analysis()
    
    print(f"Calculated impact scores for {len(impact_df)} districts")
    print(f"\nRisk Category Distribution:")
    print(impact_df['risk_category'].value_counts())
    
    # Save to database
    calculator.save_impact_scores(impact_df)
    
    # Save to CSV
    impact_df.to_csv('data/processed/impact_analysis_results.csv', index=False)
    print("\nImpact analysis saved to CSV")
    
    return impact_df

def create_visualizations(impact_df):
    """Generate all visualizations"""
    print("\n=== Creating Visualizations ===")
    
    viz = Visualizer()
    
    # Create all charts
    viz.plot_risk_distribution(impact_df)
    viz.plot_impact_scores(impact_df, top_n=15)
    viz.plot_component_analysis(impact_df)
    viz.plot_correlation_heatmap(impact_df)
    viz.plot_branch_accessibility(impact_df)
    viz.create_dashboard_summary(impact_df)
    viz.plot_interactive_map(impact_df)
    
    print("\nAll visualizations created successfully")

def generate_report(impact_df):
    """Generate summary report"""
    print("\n" + "="*60)
    print("RURAL BANKING ACCESS IMPACT ANALYSIS - SUMMARY REPORT")
    print("="*60)
    print(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"\nTotal Districts Analyzed: {len(impact_df)}")
    print(f"Total Population Covered: {impact_df['total_population'].sum():,}")
    print(f"Total Rural Population: {impact_df['rural_population'].sum():,}")
    
    print("\n--- Risk Distribution ---")
    risk_dist = impact_df['risk_category'].value_counts()
    for category, count in risk_dist.items():
        percentage = (count / len(impact_df)) * 100
        print(f"{category}: {count} districts ({percentage:.1f}%)")
    
    print("\n--- Key Metrics ---")
    print(f"Average Impact Score: {impact_df['overall_impact_score'].mean():.2f}")
    print(f"Average Branch Density: {impact_df['branches_per_100k'].mean():.2f} per 100k")
    print(f"Average Distance to Nearest Branch: {impact_df['distance_to_nearest_km'].mean():.2f} km")
    
    print("\n--- Most Vulnerable Districts ---")
    top_5 = impact_df.nlargest(5, 'overall_impact_score')[['district_name', 'state_name', 'overall_impact_score', 'risk_category']]
    for idx, row in top_5.iterrows():
        print(f"{row['district_name']}, {row['state_name']}: {row['overall_impact_score']:.2f} ({row['risk_category']})")
    
    print("\n--- Recommendations ---")
    critical_districts = len(impact_df[impact_df['risk_category'] == 'Critical'])
    high_districts = len(impact_df[impact_df['risk_category'] == 'High'])
    
    if critical_districts > 0:
        print(f"â€¢ {critical_districts} districts require immediate intervention")
    if high_districts > 0:
        print(f"â€¢ {high_districts} districts need priority attention")
    
    print(f"â€¢ Focus on districts with >15km average distance to branches")
    print(f"â€¢ Consider mobile banking units for remote areas")
    
    print("\n" + "="*60)
    
    # Save report to file
    report_path = 'outputs/reports/impact_analysis_report.txt'
    with open(report_path, 'w') as f:
        f.write("RURAL BANKING ACCESS IMPACT ANALYSIS - SUMMARY REPORT\n")
        f.write("="*60 + "\n")
        f.write(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        # Add more report content...
    
    print(f"\nFull report saved to: {report_path}")

def main():
    """Main execution function"""
    print("="*60)
    print("RURAL BANKING ACCESS IMPACT ANALYZER")
    print("="*60)
    
    # Setup
    setup_directories()
    
    # Initialize database
    db = initialize_database()
    
    # Load data
    census_df, branches_df = load_sample_data(db)
    
    # Perform analysis
    accessibility_df = perform_geospatial_analysis(db)
    impact_df = calculate_impact_scores(db)
    
    # Create visualizations
    create_visualizations(impact_df)
    
    # Generate report
    generate_report(impact_df)
    
    # Cleanup
    db.close()
    
    print("\n" + "="*60)
    print("Analysis completed successfully!")
    print("="*60)

if __name__ == "__main__":
    main()

