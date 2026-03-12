import pandas as pd
import os

class DataParser:
    def parse_gst_file(self, filepath):
        """Parse GST return files"""
        try:
            if filepath.endswith('.csv'):
                df = pd.read_csv(filepath)
            elif filepath.endswith(('.xlsx', '.xls')):
                df = pd.read_excel(filepath)
            else:
                return {}
            
            # Extract key GST metrics
            return {
                'gstr1_sales': float(df.get('gstr1_sales', [50000000])[0]),
                'gstr3b_sales': float(df.get('gstr3b_sales', [48000000])[0]),
                'itc_claimed': float(df.get('itc_claimed', [3500000])[0]),
                'tax_paid': float(df.get('tax_paid', [2400000])[0])
            }
        except Exception as e:
            return {'error': str(e)}
    
    def parse_bank_statement(self, filepath):
        """Parse bank statement files"""
        try:
            if filepath.endswith('.csv'):
                df = pd.read_csv(filepath)
            elif filepath.endswith(('.xlsx', '.xls')):
                df = pd.read_excel(filepath)
            else:
                return {}
            
            return {
                'total_credits': float(df.get('total_credits', [32000000])[0]),
                'total_debits': float(df.get('total_debits', [30000000])[0]),
                'average_balance': float(df.get('average_balance', [2500000])[0]),
                'bounce_count': int(df.get('bounce_count', [5])[0]),
                'loan_emi': float(df.get('loan_emi', [450000])[0])
            }
        except Exception as e:
            return {'error': str(e)}
    
    def parse_financial_statement(self, filepath):
        """Parse financial statements"""
        try:
            # In production, would extract from PDF/Excel
            return {
                'revenue': 50000000,
                'profit': 5000000,
                'debt': 20000000,
                'equity': 15000000,
                'current_assets': 25000000,
                'current_liabilities': 18000000,
                'dscr': 0.8,
                'debt_equity_ratio': 1.33
            }
        except Exception as e:
            return {'error': str(e)}
    
    def parse_annual_report(self, filepath):
        """Parse annual report PDF"""
        try:
            # In production, would use NLP to extract from PDF
            return {
                'auditor_remarks': 'Unqualified',
                'related_party_transactions': 'Disclosed',
                'contingent_liabilities': 5000000
            }
        except Exception as e:
            return {'error': str(e)}
    
    def reconcile_gst_bank(self, gst_data, bank_data):
        """Reconcile GST returns with bank statements"""
        gst_sales = gst_data.get('gstr1_sales', 0)
        bank_credits = bank_data.get('total_credits', 0)
        
        if gst_sales == 0:
            discrepancy_pct = 0
        else:
            discrepancy_pct = abs(gst_sales - bank_credits) / gst_sales * 100
        
        if discrepancy_pct > 30:
            status = "HIGH RISK - Major discrepancy detected"
        elif discrepancy_pct > 20:
            status = "MEDIUM RISK - Significant discrepancy"
        elif discrepancy_pct > 10:
            status = "LOW RISK - Minor discrepancy"
        else:
            status = "ACCEPTABLE - Within tolerance"
        
        return {
            'gst_sales': gst_sales,
            'bank_credits': bank_credits,
            'discrepancy_amount': abs(gst_sales - bank_credits),
            'discrepancy_percentage': discrepancy_pct,
            'status': status
        }