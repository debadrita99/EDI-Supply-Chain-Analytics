import sys
import os
from pathlib import Path
import logging
from datetime import datetime
import json

sys.path.insert(0, str(Path(__file__).parent))

from load_data import EDIDataLoader
from merge_data import EDIMerger
from kpi_calculation import EDIKPICalculator
from visualization import EDIVisualizationDashboard

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('edi_analysis.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


def main():
    """Main execution pipeline for EDI Order Lifecycle Analysis"""
    
    logger.info("=" * 70)
    logger.info("EDI ORDER LIFECYCLE ANALYSIS - EXECUTION STARTED")
    logger.info("=" * 70)
    
    try:
        # Step 1: Load and Clean Data
        logger.info("\n[STEP 1] Loading and cleaning EDI data...")
        loader = EDIDataLoader(data_path="dumps")
        data_dict = loader.load_all_data()
        
        # Generate data quality report
        quality_report = loader.get_data_quality_report()
        logger.info(f"\nData Quality Report:")
        logger.info(f"  Orders: {quality_report['orders']['total_records']} records")
        logger.info(f"  Shipments: {quality_report['shipments']['total_records']} records")
        logger.info(f"  Invoices: {quality_report['invoices']['total_records']} records")
        logger.info(f"  Acknowledgements: {quality_report['acknowledgements']['total_records']} records")
        
        # Step 2: Merge and Unify Data
        logger.info("\n[STEP 2] Merging and unifying order lifecycle data...")
        merger = EDIMerger(
            orders_df=data_dict['orders'],
            shipments_df=data_dict['shipments'],
            invoices_df=data_dict['invoices'],
            acknowledgements_df=data_dict['acknowledgements']
        )
        unified_df = merger.create_unified_lifecycle()
        
        # Get lifecycle summary
        lifecycle_summary = merger.get_lifecycle_summary()
        logger.info(f"\nLifecycle Summary:")
        logger.info(f"  Total Orders: {lifecycle_summary['total_orders']:,}")
        logger.info(f"  Total Order Value: ${lifecycle_summary['total_order_value']:,.2f}")
        logger.info(f"  On-Time Shipments: {lifecycle_summary['on_time_shipments']} ({lifecycle_summary['on_time_shipments']/lifecycle_summary['total_orders']*100:.1f}%)")
        logger.info(f"  Complete Lifecycle: {lifecycle_summary['orders_complete']} ({lifecycle_summary['orders_complete']/lifecycle_summary['total_orders']*100:.1f}%)")
        
        # Step 3: Calculate KPIs
        logger.info("\n[STEP 3] Calculating Key Performance Indicators...")
        calculator = EDIKPICalculator(unified_df=unified_df)
        kpis = calculator.calculate_all_kpis()
        
        # Log KPI summary
        logger.info(calculator.get_kpi_summary_text())
        
        # Step 4: Create Visualizations
        logger.info("\n[STEP 4] Creating visualization dashboards...")
        visualizer = EDIVisualizationDashboard(unified_df=unified_df, kpis=kpis)
        visualizer.create_all_dashboards()
        
        # Step 5: Save Results
        logger.info("\n[STEP 5] Saving analysis results...")
        _save_results(unified_df, kpis, quality_report, lifecycle_summary)
        
        logger.info("\n" + "=" * 70)
        logger.info("EDI ORDER LIFECYCLE ANALYSIS - COMPLETED SUCCESSFULLY")
        logger.info("=" * 70)
        logger.info("\nOutput Files Generated:")
        logger.info("  ✓ output/01_executive_dashboard.png")
        logger.info("  ✓ output/02_fulfillment_analysis.png")
        logger.info("  ✓ output/03_financial_analysis.png")
        logger.info("  ✓ output/04_quality_metrics.png")
        logger.info("  ✓ output/unified_order_lifecycle.csv")
        logger.info("  ✓ output/kpi_metrics.json")
        logger.info("  ✓ output/analysis_report.txt")
        logger.info("\nNext Steps:")
        logger.info("  1. Review dashboards in output/ folder")
        logger.info("  2. Check BUSINESS_INSIGHTS.md for detailed analysis")
        logger.info("  3. Review INTERVIEW_PREP_GUIDE.md for Q&A")
        logger.info("  4. Share findings with stakeholders")
        
        return True
        
    except Exception as e:
        logger.error(f"\nERROR during execution: {str(e)}", exc_info=True)
        return False


def _save_results(unified_df, kpis, quality_report, lifecycle_summary):
    """Save analysis results to files"""
    
    os.makedirs('output', exist_ok=True)
    
    # Save unified dataset
    unified_df.to_csv('output/unified_order_lifecycle.csv', index=False)
    logger.info("  ✓ Saved unified order lifecycle data")
    
    # Save KPIs as JSON
    kpis_for_json = {}
    for category, metrics in kpis.items():
        if isinstance(metrics, dict):
            kpis_for_json[category] = {}
            for key, value in metrics.items():
                if isinstance(value, (int, float, str, bool)):
                    kpis_for_json[category][key] = value
                elif isinstance(value, list):
                    kpis_for_json[category][key] = str(value)
    
    with open('output/kpi_metrics.json', 'w') as f:
        json.dump(kpis_for_json, f, indent=2, default=str)
    logger.info("  ✓ Saved KPI metrics")
    
    # Save comprehensive analysis report
    report_text = _generate_analysis_report(kpis, lifecycle_summary, quality_report)
    with open('output/analysis_report.txt', 'w', encoding='utf-8') as f:
        f.write(report_text)
    logger.info("  ✓ Saved analysis report")


def _generate_analysis_report(kpis, lifecycle_summary, quality_report):
    """Generate comprehensive text report"""
    
    report = f"""
{'='*80}
EDI ORDER LIFECYCLE ANALYSIS REPORT
Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
{'='*80}

EXECUTIVE SUMMARY
{'-'*80}

Order Processing Performance:
  • Total Orders Processed: {lifecycle_summary['total_orders']:,}
  • Total Order Value: ${lifecycle_summary['total_order_value']:,.2f}
  • Average Order Value: ${lifecycle_summary['avg_order_value']:,.2f}
  • Unique Customers: {kpis['customer_metrics']['total_customers']}

Fulfillment Performance:
  • On-Time Delivery Rate: {kpis['fulfillment_metrics']['on_time_delivery_rate']:.2f}%
  • Late Delivery Rate: {kpis['fulfillment_metrics']['late_delivery_rate']:.2f}%
  • Shipment Rate: {kpis['fulfillment_metrics']['shipment_rate']:.2f}%
  • Average Days to Ship: {kpis['timeline_metrics']['avg_days_to_ship']:.2f} days

Quality Metrics:
  • Perfect Order Rate: {kpis['quality_metrics']['perfect_order_rate']:.2f}%
  • Orders with Issues: {kpis['quality_metrics']['orders_with_issues']}
  • Issue Rate: {kpis['quality_metrics']['issue_rate']:.2f}%
  • Discrepancy Rate: {kpis['quality_metrics']['discrepancy_rate']:.2f}%

Financial Metrics:
  • Total Invoiced Amount: ${kpis['financial_metrics']['total_invoiced_amount']:,.2f}
  • Invoicing Rate: {kpis['financial_metrics']['invoicing_rate']:.2f}%
  • Variance Rate: {kpis['financial_metrics']['variance_rate']:.2f}%

KEY FINDINGS
{'-'*80}

1. FULFILLMENT ANALYSIS
   Current on-time delivery rate ({kpis['fulfillment_metrics']['on_time_delivery_rate']:.1f}%) indicates 
   {"strong supplier relationships and efficient logistics" if kpis['fulfillment_metrics']['on_time_delivery_rate'] > 90 else "opportunity for improvement in supplier management"}
   
   Average days to ship: {kpis['timeline_metrics']['avg_days_to_ship']:.1f} days
   Target: 5-10 days

2. QUALITY & ACCURACY
   Perfect order rate of {kpis['quality_metrics']['perfect_order_rate']:.1f}% indicates 
   {"strong execution" if kpis['quality_metrics']['perfect_order_rate'] > 95 else "significant opportunity for quality improvement"}
   
   Common issues: {quality_report['invoices']['discrepancies'] if quality_report['invoices']['discrepancies'] else 'None identified'}

3. CUSTOMER INSIGHTS
   Top customer segment: {kpis['customer_metrics']['most_frequent_customers'][0]['Customer_ID'] if kpis['customer_metrics']['most_frequent_customers'] else 'N/A'}
   Average orders per customer: {kpis['order_metrics']['orders_per_customer']:.2f}

4. FINANCIAL HEALTH
   Total revenue: ${lifecycle_summary['total_order_value']:,.2f}
   Variance rate: {kpis['financial_metrics']['variance_rate']:.2f}% (target: <2%)
   {"Pricing is stable" if kpis['financial_metrics']['variance_rate'] < 5 else "Significant variance indicates pricing or discount issues"}

RECOMMENDATIONS
{'-'*80}

Priority 1 - Immediate Actions (0-30 Days):
  1. Implement real-time fulfillment dashboard for operations team
  2. Establish supplier performance scorecards
  3. Create automated alerts for late orders (>20 days pending)

Priority 2 - Short-term (30-90 Days):
  1. Root cause analysis of quality issues
  2. Supplier improvement plans for underperformers
  3. Process standardization across carriers

Priority 3 - Long-term (90+ Days):
  1. Demand forecasting with ML models
  2. Advanced supply chain optimization
  3. Predictive delivery date modeling

DATA QUALITY SUMMARY
{'-'*80}

EDI 850 (Purchase Orders):
  • Records: {quality_report['orders']['total_records']}
  • Date Range: {quality_report['orders']['date_range']}
  • Unique Customers: {quality_report['orders']['unique_customers']}
  • Unique SKUs: {quality_report['orders']['unique_skus']}

EDI 856 (Shipments):
  • Records: {quality_report['shipments']['total_records']}
  • Carriers: {quality_report['shipments']['carriers']}
  • Delivery Statuses: {', '.join(quality_report['shipments']['delivery_statuses'].keys())}

EDI 810 (Invoices):
  • Records: {quality_report['invoices']['total_records']}
  • Payment Statuses: {', '.join(quality_report['invoices']['payment_statuses'].keys())}

EDI 855 (Acknowledgements):
  • Records: {quality_report['acknowledgements']['total_records']}

NEXT STEPS
{'-'*80}

1. Share findings with stakeholder teams
2. Establish KPI monitoring schedule (weekly/monthly)
3. Implement recommended priority actions
4. Set up automated reporting pipeline
5. Plan quarterly review and strategy sessions

For detailed analysis, see: BUSINESS_INSIGHTS.md
For interview preparation, see: INTERVIEW_PREP_GUIDE.md

{'='*80}
End of Report
{'='*80}
"""
    
    return report


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)