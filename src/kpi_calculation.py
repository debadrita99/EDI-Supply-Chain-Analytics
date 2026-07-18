import pandas as pd
import numpy as np
from datetime import datetime
import logging
from typing import Dict

logger = logging.getLogger(__name__)


class EDIKPICalculator:
    """Calculate comprehensive KPIs for EDI order lifecycle"""
    
    def __init__(self, unified_df: pd.DataFrame):
        self.unified_df = unified_df.copy()
        self.kpis = {}
    
    def calculate_all_kpis(self) -> Dict:
        """Calculate all KPIs"""
        logger.info("Calculating KPIs...")
        
        self.kpis = {
            'order_metrics': self._calculate_order_metrics(),
            'fulfillment_metrics': self._calculate_fulfillment_metrics(),
            'financial_metrics': self._calculate_financial_metrics(),
            'quality_metrics': self._calculate_quality_metrics(),
            'timeline_metrics': self._calculate_timeline_metrics(),
            'carrier_metrics': self._calculate_carrier_metrics(),
            'customer_metrics': self._calculate_customer_metrics(),
        }
        
        return self.kpis
    
    def _calculate_order_metrics(self) -> Dict:
        """Calculate order-related KPIs"""
        return {
            'total_orders': len(self.unified_df),
            'total_order_value': self.unified_df['Order_Total'].sum(),
            'avg_order_value': self.unified_df['Order_Total'].mean(),
            'median_order_value': self.unified_df['Order_Total'].median(),
            'min_order_value': self.unified_df['Order_Total'].min(),
            'max_order_value': self.unified_df['Order_Total'].max(),
            'unique_customers': self.unified_df['Customer_ID'].nunique(),
            'unique_skus': self.unified_df['SKU'].nunique(),
            'orders_per_customer': len(self.unified_df) / self.unified_df['Customer_ID'].nunique(),
        }
    
    def _calculate_fulfillment_metrics(self) -> Dict:
        """Calculate fulfillment KPIs"""
        on_time = (self.unified_df['Fulfillment_Status'] == 'On-Time').sum()
        late = (self.unified_df['Fulfillment_Status'] == 'Late').sum()
        pending = (self.unified_df['Fulfillment_Status'] == 'Pending').sum()
        
        total_with_status = on_time + late + pending
        
        return {
            'on_time_delivery_rate': (on_time / total_with_status * 100) if total_with_status > 0 else 0,
            'late_delivery_rate': (late / total_with_status * 100) if total_with_status > 0 else 0,
            'pending_rate': (pending / total_with_status * 100) if total_with_status > 0 else 0,
            'orders_shipped': self.unified_df['Ship_Date'].notna().sum(),
            'shipment_rate': (self.unified_df['Ship_Date'].notna().sum() / len(self.unified_df) * 100),
            'total_shipments': self.unified_df['Num_Shipments'].sum(),
            'avg_shipments_per_order': self.unified_df['Num_Shipments'].mean(),
            'multi_shipment_orders': (self.unified_df['Num_Shipments'] > 1).sum(),
        }
    
    def _calculate_financial_metrics(self) -> Dict:
        """Calculate financial KPIs"""
        invoiced_orders = self.unified_df[self.unified_df['Invoice_Amount'].notna()]
        
        return {
            'total_invoiced_amount': self.unified_df['Invoice_Amount'].sum(),
            'invoicing_rate': (len(invoiced_orders) / len(self.unified_df) * 100) if len(self.unified_df) > 0 else 0,
            'avg_invoice_amount': invoiced_orders['Invoice_Amount'].mean() if len(invoiced_orders) > 0 else 0,
            'total_amount_variance': self.unified_df['Amount_Variance'].sum(),
            'avg_amount_variance_pct': self.unified_df['Amount_Variance_Pct'].mean(),
            'orders_with_variance': (self.unified_df['Amount_Variance'] != 0).sum(),
            'variance_rate': ((self.unified_df['Amount_Variance'] != 0).sum() / len(self.unified_df) * 100) if len(self.unified_df) > 0 else 0,
        }
    
    def _calculate_quality_metrics(self) -> Dict:
        """Calculate quality and accuracy KPIs"""
        quantity_mismatches = (self.unified_df['Quantity_Variance'] != 0).sum()
        discrepancy_count = (self.unified_df['Discrepancy_Code'] != 'None').sum()
        payment_holds = (self.unified_df['Payment_Status'] == 'On Hold').sum()
        delayed_deliveries = (self.unified_df['Delivery_Status'] == 'Delayed').sum()
        issues_mask = (
            (self.unified_df['Quantity_Variance'] != 0) |
            (self.unified_df['Amount_Variance'] != 0) |
            (self.unified_df['Discrepancy_Code'] != 'None') |
            (self.unified_df['Payment_Status'] == 'On Hold') |
            (self.unified_df['Delivery_Status'] == 'Delayed')
        )
        issues_count = issues_mask.sum()
        perfect_order_mask = ~issues_mask
        perfect_orders = perfect_order_mask.sum()
        
        return {
            'orders_with_issues': issues_count,
            'issue_rate': (issues_count / len(self.unified_df) * 100) if len(self.unified_df) > 0 else 0,
            'orders_with_quantity_variance': quantity_mismatches,
            'quantity_variance_rate': (quantity_mismatches / len(self.unified_df) * 100) if len(self.unified_df) > 0 else 0,
            'avg_quantity_variance': self.unified_df['Quantity_Variance'].mean(),
            'orders_with_discrepancies': discrepancy_count,
            'discrepancy_rate': (discrepancy_count / len(self.unified_df) * 100) if len(self.unified_df) > 0 else 0,
            'orders_with_payment_hold': payment_holds,
            'delayed_deliveries': delayed_deliveries,
            'perfect_orders': perfect_orders,
            'perfect_order_rate': (perfect_orders / len(self.unified_df) * 100) if len(self.unified_df) > 0 else 0,
        }
    
    def _calculate_timeline_metrics(self) -> Dict:
        """Calculate timeline KPIs"""
        ack_data = self.unified_df[self.unified_df['Days_to_Ack'].notna()]
        ship_data = self.unified_df[self.unified_df['Days_to_Ship'].notna()]
        
        return {
            'orders_acknowledged': len(ack_data),
            'acknowledgement_rate': (len(ack_data) / len(self.unified_df) * 100) if len(self.unified_df) > 0 else 0,
            'avg_days_to_acknowledge': ack_data['Days_to_Ack'].mean() if len(ack_data) > 0 else 0,
            'median_days_to_acknowledge': ack_data['Days_to_Ack'].median() if len(ack_data) > 0 else 0,
            'avg_days_to_ship': ship_data['Days_to_Ship'].mean() if len(ship_data) > 0 else 0,
            'median_days_to_ship': ship_data['Days_to_Ship'].median() if len(ship_data) > 0 else 0,
            'orders_acknowledged_same_day': len(ack_data[ack_data['Days_to_Ack'] == 0]) if len(ack_data) > 0 else 0,
            'orders_shipped_within_7_days': len(ship_data[ship_data['Days_to_Ship'] <= 7]) if len(ship_data) > 0 else 0,
            'orders_shipped_within_14_days': len(ship_data[ship_data['Days_to_Ship'] <= 14]) if len(ship_data) > 0 else 0,
        }
    
    def _calculate_carrier_metrics(self) -> Dict:
        """Calculate carrier performance KPIs"""
        carrier_perf = self.unified_df[self.unified_df['Carrier_Name'].notna()].groupby('Carrier_Name').agg({
            'Order_ID': 'count',
            'Delivery_Status': lambda x: (x == 'Delivered').sum(),
            'Quantity_Shipped': 'sum'
        }).reset_index()
        
        carrier_perf.columns = ['Carrier', 'Total_Shipments', 'Delivered', 'Total_Quantity']
        carrier_perf['Delivery_Rate'] = (carrier_perf['Delivered'] / carrier_perf['Total_Shipments'] * 100).round(2)
        
        return {
            'unique_carriers': self.unified_df['Carrier_Name'].nunique(),
            'carrier_data': carrier_perf.to_dict('records') if len(carrier_perf) > 0 else [],
        }
    
    def _calculate_customer_metrics(self) -> Dict:
        """Calculate customer-related KPIs"""
        customer_stats = self.unified_df.groupby('Customer_ID').agg({
            'Order_ID': 'count',
            'Order_Total': 'sum',
            'Fulfillment_Status': lambda x: (x == 'On-Time').sum()
        }).reset_index()
        
        customer_stats.columns = ['Customer_ID', 'Order_Count', 'Total_Spend', 'On_Time_Orders']
        customer_stats['On_Time_Rate'] = (customer_stats['On_Time_Orders'] / customer_stats['Order_Count'] * 100).round(2)
        
        return {
            'total_customers': len(customer_stats),
            'avg_orders_per_customer': customer_stats['Order_Count'].mean(),
            'avg_customer_spend': customer_stats['Total_Spend'].mean(),
            'top_customers_by_spend': customer_stats.nlargest(5, 'Total_Spend').to_dict('records'),
            'most_frequent_customers': customer_stats.nlargest(5, 'Order_Count').to_dict('records'),
        }
    
    def get_kpi_summary_text(self) -> str:
        """Generate human-readable KPI summary"""
        if not self.kpis:
            self.calculate_all_kpis()
        
        summary = f"""
EDI ORDER LIFECYCLE KPI SUMMARY
{'='*50}

ORDER METRICS
- Total Orders: {self.kpis['order_metrics']['total_orders']:,.0f}
- Total Order Value: ${self.kpis['order_metrics']['total_order_value']:,.2f}
- Avg Order Value: ${self.kpis['order_metrics']['avg_order_value']:,.2f}
- Unique Customers: {self.kpis['order_metrics']['unique_customers']}
- Orders per Customer: {self.kpis['order_metrics']['orders_per_customer']:.2f}

FULFILLMENT METRICS
- On-Time Delivery Rate: {self.kpis['fulfillment_metrics']['on_time_delivery_rate']:.2f}%
- Late Delivery Rate: {self.kpis['fulfillment_metrics']['late_delivery_rate']:.2f}%
- Shipment Rate: {self.kpis['fulfillment_metrics']['shipment_rate']:.2f}%
- Avg Days to Ship: {self.kpis['timeline_metrics']['avg_days_to_ship']:.2f} days

FINANCIAL METRICS
- Total Invoiced: ${self.kpis['financial_metrics']['total_invoiced_amount']:,.2f}
- Invoicing Rate: {self.kpis['financial_metrics']['invoicing_rate']:.2f}%
- Variance Rate: {self.kpis['financial_metrics']['variance_rate']:.2f}%

QUALITY METRICS
- Perfect Order Rate: {self.kpis['quality_metrics']['perfect_order_rate']:.2f}%
- Issue Rate: {self.kpis['quality_metrics']['issue_rate']:.2f}%
- Quantity Variance Rate: {self.kpis['quality_metrics']['quantity_variance_rate']:.2f}%
        """
        
        return summary
        