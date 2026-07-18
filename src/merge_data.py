import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import logging
from typing import Dict, Tuple

logger = logging.getLogger(__name__)


class EDIMerger:
    """Merge and unify EDI documents into a complete order lifecycle"""
    
    def __init__(self, orders_df: pd.DataFrame, shipments_df: pd.DataFrame, 
                 invoices_df: pd.DataFrame, acknowledgements_df: pd.DataFrame = None):
        self.orders_df = orders_df.copy()
        self.shipments_df = shipments_df.copy()
        self.invoices_df = invoices_df.copy()
        self.acknowledgements_df = acknowledgements_df.copy() if acknowledgements_df is not None else pd.DataFrame()
        self.unified_df = None
        
    def create_unified_lifecycle(self) -> pd.DataFrame:
        """Create unified order lifecycle by merging all documents"""
        logger.info("Creating unified order lifecycle...")
        
        # Start with orders
        df = self.orders_df[['Order_ID', 'Order_Date', 'Customer_ID', 'SKU', 
                             'Quantity_Ordered', 'Unit_Price', 'Order_Total', 'Order_YearMonth']].copy()
        
        # Add acknowledgement info
        if len(self.acknowledgements_df) > 0:
            ack_info = self.acknowledgements_df[['Order_ID', 'Acknowledgement_Date', 'Ack_Status']].drop_duplicates(subset=['Order_ID'], keep='first')
            df = df.merge(ack_info, on='Order_ID', how='left')
        else:
            df['Acknowledgement_Date'] = pd.NaT
            df['Ack_Status'] = 'No Data'
        
        # Get first shipment info per order
        if len(self.shipments_df) > 0:
            ship_info = self.shipments_df.groupby('Order_ID').agg({
                'Ship_Date': 'min',
                'Delivery_Status': 'first',
                'Carrier_Name': 'first',
                'Quantity_Shipped': 'sum',
                'Shipment_ID': 'count'
            }).reset_index()
            ship_info.rename(columns={'Shipment_ID': 'Num_Shipments'}, inplace=True)
            
            df = df.merge(ship_info, on='Order_ID', how='left')
        else:
            df['Ship_Date'] = pd.NaT
            df['Delivery_Status'] = 'No Shipment'
            df['Carrier_Name'] = 'N/A'
            df['Quantity_Shipped'] = 0
            df['Num_Shipments'] = 0
        
        # Get invoice info
        if len(self.invoices_df) > 0:
            invoice_info = self.invoices_df.groupby('Order_ID').agg({
                'Invoice_Amount': 'sum',
                'Payment_Status': 'first',
                'Discrepancy_Code': lambda x: ', '.join(x.astype(str).unique()),
                'Invoice_ID': 'count'
            }).reset_index()
            invoice_info.rename(columns={'Invoice_ID': 'Num_Invoices'}, inplace=True)
            
            df = df.merge(invoice_info, on='Order_ID', how='left')
        else:
            df['Invoice_Amount'] = 0
            df['Payment_Status'] = 'No Invoice'
            df['Discrepancy_Code'] = 'None'
            df['Num_Invoices'] = 0
        
        # Calculate key metrics
        df = self._calculate_lifecycle_metrics(df)
        
        self.unified_df = df
        logger.info(f"Unified lifecycle created with {len(df)} orders")
        
        return df
    
    def _calculate_lifecycle_metrics(self, df: pd.DataFrame) -> pd.DataFrame:
        """Calculate lifecycle timing and status metrics"""
        
        # Time to acknowledge (days)
        df['Days_to_Ack'] = (df['Acknowledgement_Date'] - df['Order_Date']).dt.days
        
        # Time to ship (days)
        df['Days_to_Ship'] = (df['Ship_Date'] - df['Order_Date']).dt.days
        
        # Order fulfillment status based on delivery tracking
        df['Delivery_Status'] = df['Delivery_Status'].fillna('No Shipment')
        df['Fulfillment_Status'] = 'Pending'
        df.loc[df['Delivery_Status'] == 'Delivered', 'Fulfillment_Status'] = 'On-Time'
        df.loc[df['Delivery_Status'] == 'Delayed', 'Fulfillment_Status'] = 'Late'
        df.loc[df['Delivery_Status'] == 'In Transit', 'Fulfillment_Status'] = 'Pending'
        df.loc[df['Delivery_Status'] == 'No Shipment', 'Fulfillment_Status'] = 'Pending'
        
        # Quantity variance
        df['Quantity_Variance'] = df['Quantity_Shipped'] - df['Quantity_Ordered']
        df['Quantity_Variance_Pct'] = (df['Quantity_Variance'] / df['Quantity_Ordered'] * 100).round(2)
        
        # Amount variance
        df['Amount_Variance'] = df['Invoice_Amount'] - df['Order_Total']
        df['Amount_Variance_Pct'] = (df['Amount_Variance'] / df['Order_Total'] * 100).round(2)
        
        # Issue flag: late delivery, quantity/amount discrepancies, invoice holds, or explicit discrepancy codes
        df['Has_Issues'] = 'No'
        df.loc[
            (df['Fulfillment_Status'] == 'Late') |
            (df['Quantity_Variance'] != 0) |
            (df['Amount_Variance'] != 0) |
            (df['Discrepancy_Code'] != 'None') |
            (df['Payment_Status'] == 'On Hold'),
            'Has_Issues'
        ] = 'Yes'
        
        # Order lifecycle complete
        df['Lifecycle_Complete'] = 'No'
        df.loc[(df['Acknowledgement_Date'].notna()) & 
               (df['Ship_Date'].notna()) & 
               (df['Invoice_Amount'].notna()), 'Lifecycle_Complete'] = 'Yes'
        
        return df
    
    def get_lifecycle_summary(self) -> Dict:
        """Get summary statistics of lifecycle"""
        if self.unified_df is None:
            self.create_unified_lifecycle()
        
        summary = {
            'total_orders': len(self.unified_df),
            'total_order_value': self.unified_df['Order_Total'].sum(),
            'avg_order_value': self.unified_df['Order_Total'].mean(),
            'orders_acknowledged': self.unified_df['Acknowledgement_Date'].notna().sum(),
            'orders_shipped': self.unified_df['Ship_Date'].notna().sum(),
            'orders_invoiced': self.unified_df['Invoice_Amount'].notna().sum(),
            'on_time_shipments': (self.unified_df['Fulfillment_Status'] == 'On-Time').sum(),
            'late_shipments': (self.unified_df['Fulfillment_Status'] == 'Late').sum(),
            'orders_with_issues': (self.unified_df['Has_Issues'] == 'Yes').sum(),
            'avg_days_to_ack': self.unified_df['Days_to_Ack'].mean(),
            'avg_days_to_ship': self.unified_df['Days_to_Ship'].mean(),
            'orders_complete': (self.unified_df['Lifecycle_Complete'] == 'Yes').sum(),
        }
        
        return summary
