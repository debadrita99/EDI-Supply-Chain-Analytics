import pandas as pd
import os
from pathlib import Path
from typing import Tuple, Dict, Optional
import logging
from datetime import datetime
import warnings
warnings.filterwarnings('ignore')

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


class EDIDataLoader:
    """Load and clean EDI documents (850, 855, 856, 810)"""
    
    def __init__(self, data_path: str = "dumps"):
        self.data_path = Path(data_path)
        self.orders_df = None
        self.acknowledgements_df = None
        self.shipments_df = None
        self.invoices_df = None
        
    def load_all_data(self) -> Dict[str, pd.DataFrame]:
        """Load all EDI documents"""
        logger.info("Starting data loading...")
        
        try:
            self.orders_df = self._load_and_clean_orders()
            logger.info(f"Orders (850): {len(self.orders_df)} records loaded")
            
            self.acknowledgements_df = self._load_and_clean_acknowledgements()
            logger.info(f"Acknowledgements (855): {len(self.acknowledgements_df)} records loaded")
            
            self.shipments_df = self._load_and_clean_shipments()
            logger.info(f"Shipments (856): {len(self.shipments_df)} records loaded")
            
            self.invoices_df = self._load_and_clean_invoices()
            logger.info(f"Invoices (810): {len(self.invoices_df)} records loaded")
            
            return {
                'orders': self.orders_df,
                'acknowledgements': self.acknowledgements_df,
                'shipments': self.shipments_df,
                'invoices': self.invoices_df
            }
        except Exception as e:
            logger.error(f"Error loading data: {str(e)}")
            raise
    
    def _load_and_clean_orders(self) -> pd.DataFrame:
        """Load and clean EDI 850 (Orders)"""
        file_path = self.data_path / "Orders_EDI850_Large.csv"
        
        df = pd.read_csv(file_path)
        
        # Data cleaning
        df['Order_Date'] = pd.to_datetime(df['Order_Date'], errors='coerce')
        df['Quantity_Ordered'] = pd.to_numeric(df['Quantity_Ordered'], errors='coerce')
        df['Unit_Price'] = pd.to_numeric(df['Unit_Price'], errors='coerce')
        
        # Calculate order total
        df['Order_Total'] = df['Quantity_Ordered'] * df['Unit_Price']
        
        # Remove nulls
        df = df.dropna(subset=['Order_ID', 'Order_Date', 'Quantity_Ordered', 'Unit_Price'])
        
        # Add year-month for analysis
        df['Order_YearMonth'] = df['Order_Date'].dt.to_period('M')
        
        logger.info(f"Orders cleaned: {len(df)} records after cleaning")
        return df
    
    def _load_and_clean_acknowledgements(self) -> pd.DataFrame:
        """Load and clean EDI 855 (Purchase Order Acknowledgements)"""
        import glob
        
        # Find 855 file
        file_pattern = self.data_path / "855_USA_OT_Dump*.csv"
        files = glob.glob(str(file_pattern))
        
        if not files:
            logger.warning("No 855 acknowledgement file found, returning empty dataframe")
            return pd.DataFrame(columns=['Order_ID', 'Acknowledgement_Date', 'Ack_Status', 'Acknowledgement_ID'])
        
        file_path = files[0]
        
        try:
            # The 855 file has a specific format with sep= declaration
            df = pd.read_csv(file_path, sep=',', skiprows=1)
            
            # Rename columns to standardized names
            if 'purchase order number' in df.columns:
                df['Order_ID'] = df['purchase order number']
            if 'Arrival time' in df.columns:
                df['Acknowledgement_Date'] = pd.to_datetime(df['Arrival time'], errors='coerce')
            if 'Transaction type' in df.columns:
                df['Ack_Status'] = df['Transaction type']
            
            # Create Acknowledgement_ID from available columns
            if 'OpenText transaction ID' in df.columns:
                df['Acknowledgement_ID'] = df['OpenText transaction ID']
            
            # Select relevant columns
            required_cols = ['Order_ID', 'Acknowledgement_Date', 'Ack_Status', 'Acknowledgement_ID']
            existing_cols = [col for col in required_cols if col in df.columns]
            df = df[existing_cols].copy()
            
            # Clean Order_ID
            df['Order_ID'] = df['Order_ID'].astype(str).str.strip()
            df = df.dropna(subset=['Order_ID'])
            df = df[df['Order_ID'] != '']
            
            logger.info(f"Acknowledgements cleaned: {len(df)} records after cleaning")
            return df
            
        except Exception as e:
            logger.warning(f"Error loading acknowledgements: {str(e)}, returning empty dataframe")
            return pd.DataFrame(columns=['Order_ID', 'Acknowledgement_Date', 'Ack_Status', 'Acknowledgement_ID'])
    
    def _load_and_clean_shipments(self) -> pd.DataFrame:
        """Load and clean EDI 856 (Shipments)"""
        file_path = self.data_path / "Shipments_EDI856_Large.csv"
        
        df = pd.read_csv(file_path)
        
        # Data cleaning
        df['Ship_Date'] = pd.to_datetime(df['Ship_Date'], errors='coerce')
        df['Quantity_Shipped'] = pd.to_numeric(df['Quantity_Shipped'], errors='coerce')
        
        # Remove nulls
        df = df.dropna(subset=['Shipment_ID', 'Order_ID', 'Ship_Date', 'Quantity_Shipped'])
        
        # Standardize delivery status
        df['Delivery_Status'] = df['Delivery_Status'].str.strip().str.title()
        
        # Add year-month for analysis
        df['Ship_YearMonth'] = df['Ship_Date'].dt.to_period('M')
        
        logger.info(f"Shipments cleaned: {len(df)} records after cleaning")
        return df
    
    def _load_and_clean_invoices(self) -> pd.DataFrame:
        """Load and clean EDI 810 (Invoices)"""
        file_path = self.data_path / "Invoices_EDI810_Large.csv"
        
        df = pd.read_csv(file_path)
        
        # Data cleaning
        df['Invoice_Amount'] = pd.to_numeric(df['Invoice_Amount'], errors='coerce')
        df['Payment_Status'] = df['Payment_Status'].str.strip()
        
        # Remove nulls
        df = df.dropna(subset=['Invoice_ID', 'Order_ID', 'Invoice_Amount'])
        
        # Standardize discrepancy code
        df['Discrepancy_Code'] = df['Discrepancy_Code'].fillna('None').astype(str)
        
        logger.info(f"Invoices cleaned: {len(df)} records after cleaning")
        return df
    
    def get_data_quality_report(self) -> Dict:
        """Generate data quality report"""
        report = {
            'orders': {
                'total_records': len(self.orders_df),
                'null_counts': self.orders_df.isnull().sum().to_dict(),
                'date_range': f"{self.orders_df['Order_Date'].min()} to {self.orders_df['Order_Date'].max()}" if len(self.orders_df) > 0 else "N/A",
                'unique_customers': self.orders_df['Customer_ID'].nunique() if len(self.orders_df) > 0 else 0,
                'unique_skus': self.orders_df['SKU'].nunique() if len(self.orders_df) > 0 else 0,
            },
            'shipments': {
                'total_records': len(self.shipments_df),
                'null_counts': self.shipments_df.isnull().sum().to_dict(),
                'delivery_statuses': self.shipments_df['Delivery_Status'].value_counts().to_dict() if len(self.shipments_df) > 0 else {},
                'carriers': self.shipments_df['Carrier_Name'].nunique() if len(self.shipments_df) > 0 else 0,
            },
            'invoices': {
                'total_records': len(self.invoices_df),
                'null_counts': self.invoices_df.isnull().sum().to_dict(),
                'payment_statuses': self.invoices_df['Payment_Status'].value_counts().to_dict() if len(self.invoices_df) > 0 else {},
                'discrepancies': self.invoices_df['Discrepancy_Code'].value_counts().to_dict() if len(self.invoices_df) > 0 else {},
            },
            'acknowledgements': {
                'total_records': len(self.acknowledgements_df),
                'null_counts': self.acknowledgements_df.isnull().sum().to_dict() if len(self.acknowledgements_df) > 0 else {},
            }
        }
        return report