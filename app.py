from flask import Flask, render_template, request, jsonify, send_file
from flask_cors import CORS
import os
import json
import pandas as pd
import numpy as np
from datetime import datetime
import time
from werkzeug.utils import secure_filename
from models.credit_scorer import CreditScorer
from models.cam_generator import CAMGenerator
from utils.data_parser import DataParser
from utils.research_agent import ResearchAgent
import io

app = Flask(__name__)
CORS(app)
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

# Configure upload folder
UPLOAD_FOLDER = 'static/uploads'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

# Initialize components
credit_scorer = CreditScorer()
cam_generator = CAMGenerator()
data_parser = DataParser()
research_agent = ResearchAgent()

# Allowed extensions
ALLOWED_EXTENSIONS = {'pdf', 'csv', 'xlsx', 'xls', 'doc', 'docx'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/upload', methods=['POST'])
def upload_files():
    """Handle multiple file uploads"""
    if 'files' not in request.files:
        return jsonify({'error': 'No files provided'}), 400
    
    files = request.files.getlist('files')
    uploaded_files = []
    
    for file in files:
        if file and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(filepath)
            uploaded_files.append({
                'filename': filename,
                'filepath': filepath,
                'size': os.path.getsize(filepath)
            })
    
    return jsonify({
        'message': f'{len(uploaded_files)} files uploaded successfully',
        'files': uploaded_files
    })

@app.route('/api/parse-documents', methods=['POST'])
def parse_documents():
    """Parse uploaded documents and extract data"""
    data = request.json
    files = data.get('files', [])
    
    extracted_data = {
        'gst_data': None,
        'bank_statement': None,
        'financial_statements': None,
        'annual_report': None,
        'errors': []
    }
    
    for file_info in files:
        try:
            filepath = file_info['filepath']
            filename = file_info['filename'].lower()
            
            if 'gst' in filename or 'gstr' in filename:
                extracted_data['gst_data'] = data_parser.parse_gst_file(filepath)
            elif 'bank' in filename:
                extracted_data['bank_statement'] = data_parser.parse_bank_statement(filepath)
            elif 'balance' in filename or 'profit' in filename or 'financial' in filename:
                extracted_data['financial_statements'] = data_parser.parse_financial_statement(filepath)
            elif 'annual' in filename or 'report' in filename:
                extracted_data['annual_report'] = data_parser.parse_annual_report(filepath)
                
        except Exception as e:
            extracted_data['errors'].append(f"Error parsing {file_info['filename']}: {str(e)}")
    
    return jsonify(extracted_data)

@app.route('/api/research', methods=['POST'])
def perform_research():
    """Perform secondary research on the company"""
    data = request.json
    company_name = data.get('company_name', '')
    cin = data.get('cin', '')
    promoter_name = data.get('promoter_name', '')
    
    research_results = {
        'news': [],
        'litigation': [],
        'regulatory': [],
        'sector_analysis': [],
        'promoter_background': []
    }
    
    # Simulate research (in production, this would call actual APIs)
    if company_name:
        research_results['news'] = research_agent.search_news(company_name)
        research_results['litigation'] = research_agent.search_litigation(company_name)
        research_results['sector_analysis'] = research_agent.analyze_sector(company_name)
    
    if promoter_name:
        research_results['promoter_background'] = research_agent.search_promoter(promoter_name)
    
    if cin:
        research_results['regulatory'] = research_agent.check_mca_filings(cin)
    
    return jsonify(research_results)

@app.route('/api/analyze', methods=['POST'])
def analyze_credit():
    """Perform comprehensive credit analysis"""
    data = request.json
    
    # Extract data from request
    financial_data = data.get('financial_data', {})
    gst_data = data.get('gst_data', {})
    bank_data = data.get('bank_data', {})
    research_data = data.get('research_data', {})
    primary_insights = data.get('primary_insights', {})
    
    # Perform GST-Bank reconciliation
    reconciliation = data_parser.reconcile_gst_bank(gst_data, bank_data)
    
    # Calculate credit score
    score_result = credit_scorer.calculate_score(
        financial_data=financial_data,
        gst_data=gst_data,
        bank_data=bank_data,
        research_data=research_data,
        reconciliation=reconciliation,
        primary_insights=primary_insights
    )
    
    # Generate risk factors
    risk_factors = credit_scorer.identify_risk_factors(
        score_result=score_result,
        reconciliation=reconciliation,
        research_data=research_data
    )
    
    return jsonify({
        'score': score_result,
        'reconciliation': reconciliation,
        'risk_factors': risk_factors,
        'recommendation': credit_scorer.get_recommendation(score_result)
    })

@app.route('/api/generate-cam', methods=['POST'])
def generate_cam():
    """Generate Credit Appraisal Memo"""
    data = request.json
    
    cam_data = {
        'company_info': data.get('company_info', {}),
        'financial_analysis': data.get('financial_analysis', {}),
        'risk_assessment': data.get('risk_assessment', {}),
        'score': data.get('score', {}),
        'recommendation': data.get('recommendation', {}),
        'research_findings': data.get('research_findings', {}),
        'primary_insights': data.get('primary_insights', {})
    }
    
    # Generate CAM
    cam_content = cam_generator.generate(cam_data)
    
    # Save to file
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    cam_filename = f"CAM_{cam_data['company_info'].get('name', 'Company')}_{timestamp}.pdf"
    cam_path = os.path.join(app.config['UPLOAD_FOLDER'], cam_filename)
    
    # For demo, save as text (in production, use proper PDF library)
    with open(cam_path, 'w') as f:
        f.write(cam_content)
    
    return jsonify({
        'message': 'CAM generated successfully',
        'filename': cam_filename,
        'content': cam_content,
        'download_url': f"/api/download/{cam_filename}"
    })

@app.route('/api/download/<filename>')
def download_file(filename):
    """Download generated CAM"""
    filepath = os.path.join(app.config['UPLOAD_FOLDER'], secure_filename(filename))
    return send_file(filepath, as_attachment=True)

@app.route('/api/simulate-data', methods=['GET'])
def simulate_data():
    """Generate sample data for demonstration"""
    return jsonify({
        'company_info': {
            'name': 'Indian Textiles Pvt. Ltd.',
            'cin': 'U17110MH2015PTC123456',
            'promoter': 'Rajesh Kumar',
            'sector': 'Textiles',
            'vintage': '8 years'
        },
        'financial_data': {
            'revenue': 50000000,
            'profit': 5000000,
            'debt': 20000000,
            'equity': 15000000,
            'current_assets': 25000000,
            'current_liabilities': 18000000,
            'dscr': 0.8,
            'debt_equity_ratio': 1.33
        },
        'gst_data': {
            'gstr1_sales': 50000000,
            'gstr3b_sales': 48000000,
            'itc_claimed': 3500000,
            'tax_paid': 2400000
        },
        'bank_data': {
            'total_credits': 32000000,
            'total_debits': 30000000,
            'average_balance': 2500000,
            'bounce_count': 5,
            'loan_emi': 450000
        },
        'primary_insights': {
            'factory_capacity_utilization': 40,
            'management_quality': 'Average',
            'site_visit_remarks': 'Factory found operating at 40% capacity. Machinery appears old.'
        }
    })
@app.errorhandler(404)
def not_found(error):
    return jsonify({'error': 'Endpoint not found', 'message': str(error)}), 404

@app.errorhandler(500)
def internal_error(error):
    return jsonify({'error': 'Internal server error', 'message': str(error)}), 500

@app.errorhandler(Exception)
def handle_exception(error):
    return jsonify({'error': 'Unexpected error', 'message': str(error)}), 500

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)