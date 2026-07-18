import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime
import logging
from typing import Dict

logger = logging.getLogger(__name__)

# Set style for better-looking plots
sns.set_style("whitegrid")
plt.rcParams['figure.figsize'] = (15, 10)


class EDIVisualizationDashboard:
    """Create comprehensive visualizations for EDI order lifecycle"""
    
    def __init__(self, unified_df: pd.DataFrame, kpis: Dict):
        self.unified_df = unified_df
        self.kpis = kpis
        self.output_dir = "output"
        
    def create_executive_dashboard(self):
        """Create executive summary dashboard"""
        logger.info("Creating executive dashboard...")
        
        fig = plt.figure(figsize=(20, 12))
        gs = fig.add_gridspec(3, 3, hspace=0.3, wspace=0.3)
        
        # 1. Order value distribution
        ax1 = fig.add_subplot(gs[0, 0])
        self.unified_df['Order_Total'].hist(bins=50, ax=ax1, color='steelblue', edgecolor='black')
        ax1.set_title('Order Value Distribution', fontsize=12, fontweight='bold')
        ax1.set_xlabel('Order Value ($)')
        ax1.set_ylabel('Frequency')
        
        # 2. Fulfillment status pie chart
        ax2 = fig.add_subplot(gs[0, 1])
        fulfillment_counts = self.unified_df['Fulfillment_Status'].value_counts()
        colors = ['green', 'red', 'orange']
        ax2.pie(fulfillment_counts.values, labels=fulfillment_counts.index, autopct='%1.1f%%', 
                colors=colors, startangle=90)
        ax2.set_title('Fulfillment Status', fontsize=12, fontweight='bold')
        
        # 3. Payment status breakdown
        ax3 = fig.add_subplot(gs[0, 2])
        payment_counts = self.unified_df['Payment_Status'].value_counts()
        ax3.barh(payment_counts.index, payment_counts.values, color='skyblue', edgecolor='black')
        ax3.set_title('Payment Status', fontsize=12, fontweight='bold')
        ax3.set_xlabel('Count')
        
        # 4. Timeline metrics
        ax4 = fig.add_subplot(gs[1, 0])
        timeline_data = ['Days to Ack', 'Days to Ship']
        timeline_values = [
            self.kpis['timeline_metrics']['avg_days_to_acknowledge'],
            self.kpis['timeline_metrics']['avg_days_to_ship']
        ]
        ax4.bar(timeline_data, timeline_values, color=['#1f77b4', '#ff7f0e'], edgecolor='black')
        ax4.set_title('Average Timeline (Days)', fontsize=12, fontweight='bold')
        ax4.set_ylabel('Days')
        for i, v in enumerate(timeline_values):
            ax4.text(i, v + 0.1, f'{v:.1f}', ha='center', fontweight='bold')
        
        # 5. Quality metrics
        ax5 = fig.add_subplot(gs[1, 1])
        quality_labels = ['Perfect\nOrders', 'Issues\nDetected']
        quality_values = [
            self.kpis['quality_metrics']['perfect_order_rate'],
            self.kpis['quality_metrics']['issue_rate']
        ]
        bars = ax5.bar(quality_labels, quality_values, color=['green', 'red'], edgecolor='black')
        ax5.set_title('Quality Metrics (%)', fontsize=12, fontweight='bold')
        ax5.set_ylabel('Percentage (%)')
        for bar, val in zip(bars, quality_values):
            height = bar.get_height()
            ax5.text(bar.get_x() + bar.get_width()/2., height,
                    f'{val:.1f}%', ha='center', va='bottom', fontweight='bold')
        
        # 6. Carrier performance
        ax6 = fig.add_subplot(gs[1, 2])
        carrier_data = self.kpis['carrier_metrics']['carrier_data']
        if carrier_data:
            carriers = [c['Carrier'] for c in carrier_data]
            delivery_rates = [c['Delivery_Rate'] for c in carrier_data]
            ax6.barh(carriers, delivery_rates, color='teal', edgecolor='black')
            ax6.set_title('Carrier Delivery Rate (%)', fontsize=12, fontweight='bold')
            ax6.set_xlabel('Delivery Rate (%)')
        
        # 7. Orders over time
        ax7 = fig.add_subplot(gs[2, :2])
        orders_by_month = self.unified_df.groupby('Order_YearMonth').size()
        ax7.plot(range(len(orders_by_month)), orders_by_month.values, marker='o', linewidth=2, markersize=8, color='darkblue')
        ax7.fill_between(range(len(orders_by_month)), orders_by_month.values, alpha=0.3, color='lightblue')
        ax7.set_title('Orders Over Time', fontsize=12, fontweight='bold')
        ax7.set_xlabel('Month')
        ax7.set_ylabel('Number of Orders')
        ax7.grid(True, alpha=0.3)
        
        # 8. Top KPIs summary
        ax8 = fig.add_subplot(gs[2, 2])
        ax8.axis('off')
        kpi_text = f"""
KEY PERFORMANCE INDICATORS
{'─'*30}
Total Orders: {self.kpis['order_metrics']['total_orders']:,}
Avg Order Value: ${self.kpis['order_metrics']['avg_order_value']:,.0f}
On-Time Rate: {self.kpis['fulfillment_metrics']['on_time_delivery_rate']:.1f}%
Perfect Order Rate: {self.kpis['quality_metrics']['perfect_order_rate']:.1f}%
Invoicing Rate: {self.kpis['financial_metrics']['invoicing_rate']:.1f}%
        """
        ax8.text(0.05, 0.95, kpi_text, transform=ax8.transAxes, fontsize=10,
                verticalalignment='top', fontfamily='monospace',
                bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))
        
        plt.suptitle('EDI Order Lifecycle - Executive Dashboard', fontsize=16, fontweight='bold', y=0.995)
        plt.savefig(f'{self.output_dir}/01_executive_dashboard.png', dpi=300, bbox_inches='tight')
        logger.info("Executive dashboard saved")
        plt.close()
    
    def create_fulfillment_analysis(self):
        """Create detailed fulfillment analysis"""
        logger.info("Creating fulfillment analysis dashboard...")
        
        fig = plt.figure(figsize=(18, 10))
        gs = fig.add_gridspec(2, 3, hspace=0.3, wspace=0.3)
        
        # 1. Fulfillment status over time
        ax1 = fig.add_subplot(gs[0, :2])
        fulfillment_by_month = pd.crosstab(self.unified_df['Order_YearMonth'], self.unified_df['Fulfillment_Status'])
        fulfillment_by_month.plot(kind='bar', stacked=True, ax=ax1, color=['green', 'red', 'orange'])
        ax1.set_title('Fulfillment Status Over Time', fontsize=12, fontweight='bold')
        ax1.set_xlabel('Month')
        ax1.set_ylabel('Number of Orders')
        ax1.legend(title='Status', loc='upper left')
        plt.setp(ax1.xaxis.get_majorticklabels(), rotation=45, ha='right')
        
        # 2. Days to ship distribution
        ax2 = fig.add_subplot(gs[0, 2])
        ship_data = self.unified_df[self.unified_df['Days_to_Ship'].notna()]['Days_to_Ship']
        ax2.hist(ship_data, bins=30, color='steelblue', edgecolor='black')
        ax2.axvline(ship_data.mean(), color='red', linestyle='--', linewidth=2, label=f'Mean: {ship_data.mean():.1f}')
        ax2.axvline(ship_data.median(), color='green', linestyle='--', linewidth=2, label=f'Median: {ship_data.median():.1f}')
        ax2.set_title('Days to Ship Distribution', fontsize=12, fontweight='bold')
        ax2.set_xlabel('Days')
        ax2.set_ylabel('Frequency')
        ax2.legend()
        
        # 3. Quantity variance analysis
        ax3 = fig.add_subplot(gs[1, 0])
        variance_categories = pd.cut(self.unified_df['Quantity_Variance_Pct'], 
                                     bins=[-np.inf, -10, -5, 0, 5, 10, np.inf],
                                     labels=['<-10%', '-10 to -5%', '-5 to 0%', '0 to 5%', '5 to 10%', '>10%'])
        variance_counts = variance_categories.value_counts().sort_index()
        ax3.bar(range(len(variance_counts)), variance_counts.values, color='coral', edgecolor='black')
        ax3.set_xticks(range(len(variance_counts)))
        ax3.set_xticklabels(variance_counts.index, rotation=45, ha='right')
        ax3.set_title('Quantity Variance Distribution (%)', fontsize=12, fontweight='bold')
        ax3.set_ylabel('Count')
        
        # 4. Shipments per order
        ax4 = fig.add_subplot(gs[1, 1])
        shipments_count = self.unified_df['Num_Shipments'].value_counts().sort_index()
        ax4.bar(shipments_count.index, shipments_count.values, color='teal', edgecolor='black')
        ax4.set_title('Shipments per Order', fontsize=12, fontweight='bold')
        ax4.set_xlabel('Number of Shipments')
        ax4.set_ylabel('Count')
        
        # 5. Delivery status breakdown
        ax5 = fig.add_subplot(gs[1, 2])
        delivery_status = self.unified_df['Delivery_Status'].value_counts()
        colors_delivery = sns.color_palette('husl', len(delivery_status))
        ax5.pie(delivery_status.values, labels=delivery_status.index, autopct='%1.1f%%', colors=colors_delivery)
        ax5.set_title('Delivery Status Distribution', fontsize=12, fontweight='bold')
        
        plt.suptitle('EDI Order Lifecycle - Fulfillment Analysis', fontsize=16, fontweight='bold')
        plt.savefig(f'{self.output_dir}/02_fulfillment_analysis.png', dpi=300, bbox_inches='tight')
        logger.info("Fulfillment analysis saved")
        plt.close()
    
    def create_financial_analysis(self):
        """Create financial analysis dashboard"""
        logger.info("Creating financial analysis dashboard...")
        
        fig = plt.figure(figsize=(18, 10))
        gs = fig.add_gridspec(2, 3, hspace=0.3, wspace=0.3)
        
        # 1. Revenue over time
        ax1 = fig.add_subplot(gs[0, :2])
        revenue_by_month = self.unified_df.groupby('Order_YearMonth')['Order_Total'].sum()
        ax1.plot(range(len(revenue_by_month)), revenue_by_month.values, marker='o', linewidth=2, markersize=8, color='darkgreen')
        ax1.fill_between(range(len(revenue_by_month)), revenue_by_month.values, alpha=0.3, color='lightgreen')
        ax1.set_title('Revenue Over Time', fontsize=12, fontweight='bold')
        ax1.set_xlabel('Month')
        ax1.set_ylabel('Revenue ($)')
        ax1.grid(True, alpha=0.3)
        
        # 2. Amount variance distribution
        ax2 = fig.add_subplot(gs[0, 2])
        variance_pct = self.unified_df[self.unified_df['Amount_Variance_Pct'].notna()]['Amount_Variance_Pct']
        ax2.hist(variance_pct, bins=30, color='gold', edgecolor='black')
        ax2.axvline(0, color='red', linestyle='--', linewidth=2, label='No Variance')
        ax2.set_title('Amount Variance (%) Distribution', fontsize=12, fontweight='bold')
        ax2.set_xlabel('Variance %')
        ax2.set_ylabel('Frequency')
        ax2.legend()
        
        # 3. Payment status distribution
        ax3 = fig.add_subplot(gs[1, 0])
        payment_status = self.unified_df['Payment_Status'].value_counts()
        colors_payment = sns.color_palette('Set2', len(payment_status))
        ax3.pie(payment_status.values, labels=payment_status.index, autopct='%1.1f%%', colors=colors_payment)
        ax3.set_title('Payment Status Distribution', fontsize=12, fontweight='bold')
        
        # 4. Order value by customer (top 10)
        ax4 = fig.add_subplot(gs[1, 1:])
        top_customers = self.unified_df.groupby('Customer_ID')['Order_Total'].sum().nlargest(10)
        ax4.barh(range(len(top_customers)), top_customers.values, color='steelblue', edgecolor='black')
        ax4.set_yticks(range(len(top_customers)))
        ax4.set_yticklabels(top_customers.index)
        ax4.set_title('Top 10 Customers by Revenue', fontsize=12, fontweight='bold')
        ax4.set_xlabel('Total Revenue ($)')
        for i, v in enumerate(top_customers.values):
            ax4.text(v, i, f' ${v:,.0f}', va='center')
        
        plt.suptitle('EDI Order Lifecycle - Financial Analysis', fontsize=16, fontweight='bold')
        plt.savefig(f'{self.output_dir}/03_financial_analysis.png', dpi=300, bbox_inches='tight')
        logger.info("Financial analysis saved")
        plt.close()
    
    def create_quality_metrics_dashboard(self):
        """Create quality and issue tracking dashboard"""
        logger.info("Creating quality metrics dashboard...")
        
        fig = plt.figure(figsize=(18, 10))
        gs = fig.add_gridspec(2, 3, hspace=0.3, wspace=0.3)
        
        # 1. Issue rate over time
        ax1 = fig.add_subplot(gs[0, :2])
        issues_by_month = pd.crosstab(self.unified_df['Order_YearMonth'], self.unified_df['Has_Issues'])
        issue_rate_by_month = (issues_by_month['Yes'] / (issues_by_month['Yes'] + issues_by_month['No']) * 100)
        ax1.plot(range(len(issue_rate_by_month)), issue_rate_by_month.values, marker='o', linewidth=2, markersize=8, color='darkred')
        ax1.fill_between(range(len(issue_rate_by_month)), issue_rate_by_month.values, alpha=0.3, color='lightcoral')
        ax1.set_title('Issue Rate Over Time', fontsize=12, fontweight='bold')
        ax1.set_xlabel('Month')
        ax1.set_ylabel('Issue Rate (%)')
        ax1.grid(True, alpha=0.3)
        
        # 2. Issue breakdown
        ax2 = fig.add_subplot(gs[0, 2])
        issues = self.unified_df['Has_Issues'].value_counts()
        colors_issues = ['green', 'red']
        ax2.pie(issues.values, labels=issues.index, autopct='%1.1f%%', colors=colors_issues)
        ax2.set_title('Orders with Issues', fontsize=12, fontweight='bold')
        
        # 3. Discrepancy codes
        ax3 = fig.add_subplot(gs[1, 0])
        discrepancies = self.unified_df['Discrepancy_Code'].value_counts().head(8)
        ax3.barh(range(len(discrepancies)), discrepancies.values, color='orange', edgecolor='black')
        ax3.set_yticks(range(len(discrepancies)))
        ax3.set_yticklabels(discrepancies.index)
        ax3.set_title('Top Discrepancy Codes', fontsize=12, fontweight='bold')
        ax3.set_xlabel('Count')
        
        # 4. Perfect order rate by customer
        ax4 = fig.add_subplot(gs[1, 1:])
        customer_perfect = self.unified_df.groupby('Customer_ID').apply(
            lambda x: ((x['Quantity_Variance'] == 0) & (x['Amount_Variance'] == 0)).sum() / len(x) * 100
        ).nlargest(10)
        ax4.barh(range(len(customer_perfect)), customer_perfect.values, color='darkgreen', edgecolor='black')
        ax4.set_yticks(range(len(customer_perfect)))
        ax4.set_yticklabels(customer_perfect.index)
        ax4.set_title('Perfect Order Rate by Customer (Top 10)', fontsize=12, fontweight='bold')
        ax4.set_xlabel('Perfect Order Rate (%)')
        for i, v in enumerate(customer_perfect.values):
            ax4.text(v, i, f' {v:.1f}%', va='center')
        
        plt.suptitle('EDI Order Lifecycle - Quality Metrics', fontsize=16, fontweight='bold')
        plt.savefig(f'{self.output_dir}/04_quality_metrics.png', dpi=300, bbox_inches='tight')
        logger.info("Quality metrics dashboard saved")
        plt.close()
    
    def create_all_dashboards(self):
        """Create all dashboards"""
        logger.info("Creating all visualization dashboards...")
        
        import os
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)
        
        self.create_executive_dashboard()
        self.create_fulfillment_analysis()
        self.create_financial_analysis()
        self.create_quality_metrics_dashboard()
        
        logger.info("All dashboards created successfully!")
