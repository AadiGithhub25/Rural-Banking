import matplotlib.pyplot as plt
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
import numpy as np
import seaborn as sns
from src.config import Config 

class Visualizer:
    """Creates interactive and static visualizations"""
    
    def __init__(self):
        self.config = Config()
        self.output_path = self.config.OUTPUT_PATH + 'charts/'
        
        # Set style
        plt.style.use('seaborn-v0_8-darkgrid')
        sns.set_palette("husl")
    
    def plot_risk_distribution(self, df, save=True):
        """Plot distribution of risk categories across districts"""
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 6))
        
        # Risk category counts
        risk_counts = df['risk_category'].value_counts().sort_index()
        colors = ['#2ecc71', '#f39c12', '#e74c3c', '#c0392b']
        
        ax1.bar(risk_counts.index, risk_counts.values, color=colors)
        ax1.set_xlabel('Risk Category', fontsize=12, fontweight='bold')
        ax1.set_ylabel('Number of Districts', fontsize=12, fontweight='bold')
        ax1.set_title('Distribution of Risk Categories', fontsize=14, fontweight='bold')
        ax1.grid(axis='y', alpha=0.3)
        
        # Add value labels on bars
        for i, v in enumerate(risk_counts.values):
            ax1.text(i, v + 0.5, str(v), ha='center', va='bottom', fontweight='bold')
        
        # Pie chart
        ax2.pie(risk_counts.values, labels=risk_counts.index, autopct='%1.1f%%',
                colors=colors, startangle=90)
        ax2.set_title('Risk Category Distribution (%)', fontsize=14, fontweight='bold')
        
        plt.tight_layout()
        
        if save:
            plt.savefig(f'{self.output_path}risk_distribution.png', dpi=300, bbox_inches='tight')
            print(f"Risk distribution chart saved")
        
        plt.show()
        
        return fig
    
    def plot_impact_scores(self, df, top_n=15, save=True):
        """Plot top N districts by overall impact score"""
        top_districts = df.nlargest(top_n, 'overall_impact_score')
        
        fig, ax = plt.subplots(figsize=(12, 8))
        
        bars = ax.barh(top_districts['district_name'], 
                       top_districts['overall_impact_score'],
                       color=top_districts['risk_category'].map({
                           'Low': '#2ecc71',
                           'Medium': '#f39c12',
                           'High': '#e74c3c',
                           'Critical': '#c0392b'
                       }))
        
        ax.set_xlabel('Overall Impact Score', fontsize=12, fontweight='bold')
        ax.set_ylabel('District', fontsize=12, fontweight='bold')
        ax.set_title(f'Top {top_n} Districts by Banking Access Impact', 
                     fontsize=14, fontweight='bold')
        ax.grid(axis='x', alpha=0.3)
        
        # Add value labels
        for i, (score, risk) in enumerate(zip(top_districts['overall_impact_score'], 
                                               top_districts['risk_category'])):
            ax.text(score + 1, i, f'{score:.1f} ({risk})', 
                   va='center', fontsize=9)
        
        plt.tight_layout()
        
        if save:
            plt.savefig(f'{self.output_path}impact_scores.png', dpi=300, bbox_inches='tight')
            print(f"Impact scores chart saved")
        
        plt.show()
        
        return fig
    
    def plot_component_analysis(self, df, save=True):
        """Plot component scores for vulnerability analysis"""
        components = ['demographic_vulnerability', 'geographic_isolation', 'banking_density']
        
        fig, axes = plt.subplots(1, 3, figsize=(18, 5))
        
        for idx, component in enumerate(components):
            axes[idx].hist(df[component], bins=20, color='skyblue', edgecolor='black', alpha=0.7)
            axes[idx].axvline(df[component].mean(), color='red', linestyle='--', 
                             linewidth=2, label=f'Mean: {df[component].mean():.1f}')
            axes[idx].set_xlabel('Score', fontsize=11, fontweight='bold')
            axes[idx].set_ylabel('Frequency', fontsize=11, fontweight='bold')
            axes[idx].set_title(component.replace('_', ' ').title(), 
                               fontsize=12, fontweight='bold')
            axes[idx].legend()
            axes[idx].grid(alpha=0.3)
        
        plt.tight_layout()
        
        if save:
            plt.savefig(f'{self.output_path}component_analysis.png', dpi=300, bbox_inches='tight')
            print(f"Component analysis chart saved")
        
        plt.show()
        
        return fig
    
    def plot_interactive_map(self, df, save=True):
        """Create interactive geographic visualization using Plotly"""
        # Retrieve latitude and longitude from database if not in df
        if 'latitude' not in df.columns:
            # You would query this from database
            # For now, using placeholder
            df['latitude'] = np.random.uniform(18.5, 22.5, len(df))
            df['longitude'] = np.random.uniform(73.0, 76.0, len(df))
        
        fig = px.scatter_geo(
            df,
            lat='latitude',
            lon='longitude',
            color='risk_category',
            hover_name='district_name',
            hover_data={
                'overall_impact_score': ':.2f',
                'branches_per_100k': ':.2f',
                'rural_percentage': ':.1f',
                'latitude': False,
                'longitude': False
            },
            size='total_population',
            color_discrete_map={
                'Low': '#2ecc71',
                'Medium': '#f39c12',
                'High': '#e74c3c',
                'Critical': '#c0392b'
            },
            title='Geographic Distribution of Banking Access Impact',
            scope='asia'
        )
        
        fig.update_geos(
            visible=True,
            resolution=50,
            showcountries=True,
            countrycolor="lightgray"
        )
        
        fig.update_layout(
            height=700,
            margin={"r":0,"t":50,"l":0,"b":0}
        )
        
        if save:
            fig.write_html(f'{self.output_path}interactive_map.html')
            print(f"Interactive map saved")
        
        fig.show()
        
        return fig
    
    def plot_correlation_heatmap(self, df, save=True):
        """Plot correlation heatmap of key metrics"""
        metrics = [
            'rural_percentage', 'literacy_rate', 'branches_per_100k',
            'distance_to_nearest_km', 'demographic_vulnerability',
            'geographic_isolation', 'overall_impact_score'
        ]
        
        correlation = df[metrics].corr()
        
        fig, ax = plt.subplots(figsize=(10, 8))
        
        sns.heatmap(correlation, annot=True, fmt='.2f', cmap='coolwarm',
                   center=0, square=True, linewidths=1, ax=ax,
                   cbar_kws={"shrink": 0.8})
        
        ax.set_title('Correlation Matrix of Banking Access Metrics', 
                     fontsize=14, fontweight='bold', pad=20)
        
        plt.tight_layout()
        
        if save:
            plt.savefig(f'{self.output_path}correlation_heatmap.png', dpi=300, bbox_inches='tight')
            print(f"Correlation heatmap saved")
        
        plt.show()
        
        return fig
    
    def plot_branch_accessibility(self, df, save=True):
        """Scatter plot: Population vs Branch Accessibility"""
        fig = px.scatter(
            df,
            x='total_population',
            y='branches_per_100k',
            color='risk_category',
            size='rural_percentage',
            hover_name='district_name',
            hover_data=['state_name', 'active_branches'],
            color_discrete_map={
                'Low': '#2ecc71',
                'Medium': '#f39c12',
                'High': '#e74c3c',
                'Critical': '#c0392b'
            },
            title='Banking Accessibility vs Population',
            labels={
                'total_population': 'Total Population',
                'branches_per_100k': 'Bank Branches per 100k Population'
            }
        )
        
        fig.update_layout(
            height=600,
            xaxis_title_font_size=14,
            yaxis_title_font_size=14
        )
        
        if save:
            fig.write_html(f'{self.output_path}branch_accessibility.html')
            print(f"Branch accessibility chart saved")
        
        fig.show()
        
        return fig
    
    def create_dashboard_summary(self, df, save=True):
        """Create summary statistics visualization"""
        fig, axes = plt.subplots(2, 2, figsize=(16, 12))
        
        # 1. Risk category by state
        risk_by_state = df.groupby(['state_name', 'risk_category']).size().unstack(fill_value=0)
        risk_by_state.plot(kind='bar', stacked=True, ax=axes[0, 0],
                          color=['#2ecc71', '#f39c12', '#e74c3c', '#c0392b'])
        axes[0, 0].set_title('Risk Distribution by State', fontsize=12, fontweight='bold')
        axes[0, 0].set_xlabel('State', fontweight='bold')
        axes[0, 0].set_ylabel('Number of Districts', fontweight='bold')
        axes[0, 0].legend(title='Risk Category')
        axes[0, 0].tick_params(axis='x', rotation=45)
        
        # 2. Branch density distribution
        axes[0, 1].hist(df['branches_per_100k'], bins=20, color='steelblue', edgecolor='black')
        axes[0, 1].axvline(df['branches_per_100k'].mean(), color='red', linestyle='--',
                          linewidth=2, label=f"Mean: {df['branches_per_100k'].mean():.2f}")
        axes[0, 1].set_title('Branch Density Distribution', fontsize=12, fontweight='bold')
        axes[0, 1].set_xlabel('Branches per 100k Population', fontweight='bold')
        axes[0, 1].set_ylabel('Frequency', fontweight='bold')
        axes[0, 1].legend()
        
        # 3. Rural vs Urban population affected
        total_rural = df['rural_population'].sum()
        total_urban = (df['total_population'] - df['rural_population']).sum()
        
        axes[1, 0].pie([total_rural, total_urban], labels=['Rural', 'Urban'],
                      autopct='%1.1f%%', colors=['#e67e22', '#3498db'], startangle=90)
        axes[1, 0].set_title('Rural vs Urban Population Distribution', 
                            fontsize=12, fontweight='bold')
        
        # 4. Top 10 most vulnerable districts
        top_10 = df.nlargest(10, 'overall_impact_score')
        axes[1, 1].barh(range(len(top_10)), top_10['overall_impact_score'], 
                       color='coral', edgecolor='black')
        axes[1, 1].set_yticks(range(len(top_10)))
        axes[1, 1].set_yticklabels(top_10['district_name'], fontsize=9)
        axes[1, 1].set_xlabel('Impact Score', fontweight='bold')
        axes[1, 1].set_title('Top 10 Most Vulnerable Districts', 
                            fontsize=12, fontweight='bold')
        axes[1, 1].invert_yaxis()
        
        plt.tight_layout()
        
        if save:
            plt.savefig(f'{self.output_path}dashboard_summary.png', dpi=300, bbox_inches='tight')
            print(f"Dashboard summary saved")
        
        plt.show()
        
        return fig
