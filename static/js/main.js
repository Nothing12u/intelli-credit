// Global state
let uploadedFiles = [];
let parsedData = {};
let researchData = {};
let analysisData = {};
let camData = {};

// Initialize
document.addEventListener('DOMContentLoaded', function() {
    initializeUploadZone();
    setupEventListeners();
});

// Upload Zone
function initializeUploadZone() {
    const dropZone = document.getElementById('dropZone');
    const fileInput = document.getElementById('fileInput');

    dropZone.addEventListener('click', () => fileInput.click());

    dropZone.addEventListener('dragover', (e) => {
        e.preventDefault();
        dropZone.classList.add('dragover');
    });

    dropZone.addEventListener('dragleave', () => {
        dropZone.classList.remove('dragover');
    });

    dropZone.addEventListener('drop', (e) => {
        e.preventDefault();
        dropZone.classList.remove('dragover');
        handleFiles(e.dataTransfer.files);
    });

    fileInput.addEventListener('change', (e) => {
        handleFiles(e.target.files);
    });
}

function handleFiles(files) {
    const validFiles = Array.from(files).filter(file => {
        const allowedTypes = ['application/pdf', 'text/csv', 
            'application/vnd.ms-excel', 
            'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'];
        return allowedTypes.includes(file.type) || file.name.match(/\.(pdf|csv|xlsx|xls)$/);
    });

    if (validFiles.length > 0) {
        uploadFiles(validFiles);
    }
}

async function uploadFiles(files) {
    const formData = new FormData();
    files.forEach(file => formData.append('files', file));

    showLoading('Uploading files...');

    try {
        const response = await fetch('/api/upload', {
            method: 'POST',
            body: formData
        });

        const result = await response.json();
        
        if (result.files) {
            uploadedFiles = result.files;
            displayUploadedFiles();
            document.getElementById('btnParse').disabled = false;
            document.getElementById('companyInfoForm').style.display = 'block';
        }
    } catch (error) {
        alert('Error uploading files: ' + error.message);
    } finally {
        hideLoading();
    }
}

function displayUploadedFiles() {
    const container = document.getElementById('uploadedFiles');
    container.innerHTML = uploadedFiles.map(file => `
        <div class="file-item">
            <div class="file-info">
                <i class="fas fa-file-${getFileIcon(file.filename)}"></i>
                <div>
                    <div class="file-name">${file.filename}</div>
                    <div class="file-size">${formatFileSize(file.size)}</div>
                </div>
            </div>
            <i class="fas fa-check-circle text-success"></i>
        </div>
    `).join('');
}

function getFileIcon(filename) {
    if (filename.endsWith('.pdf')) return 'pdf';
    if (filename.endsWith('.csv')) return 'csv';
    return 'excel';
}

function formatFileSize(bytes) {
    if (bytes < 1024) return bytes + ' B';
    if (bytes < 1024 * 1024) return (bytes / 1024).toFixed(1) + ' KB';
    return (bytes / (1024 * 1024)).toFixed(1) + ' MB';
}

// Parse Documents
async function parseDocuments() {
    if (uploadedFiles.length === 0) return;

    showLoading('Parsing documents and extracting data...');

    try {
        const response = await fetch('/api/parse-documents', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ files: uploadedFiles })
        });

        parsedData = await response.json();
        
        document.getElementById('btnResearch').disabled = false;
        document.getElementById('primary').style.display = 'block';
        document.getElementById('analysis').style.display = 'block';
        
        scrollToSection('primary');
    } catch (error) {
        console.error('Parse error:', error);
        alert('Error parsing documents: ' + error.message);
    } finally {
        hideLoading();
    }
}

// Secondary Research
async function performResearch() {
    const companyName = document.getElementById('companyName').value;
    const cin = document.getElementById('cinNumber').value;
    const promoterName = document.getElementById('promoterName').value;

    showLoading('Performing secondary research...');

    try {
        const response = await fetch('/api/research', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                company_name: companyName,
                cin: cin,
                promoter_name: promoterName
            })
        });

        researchData = await response.json();
        displayResearchFindings();
        
        document.getElementById('btnAnalyze').disabled = false;
    } catch (error) {
        console.error('Research error:', error);
        alert('Error performing research: ' + error.message);
    } finally {
        hideLoading();
    }
}

function displayResearchFindings() {
    const container = document.getElementById('researchFindings');
    if (!container) return;

    let html = '';
    
    if (researchData.news && researchData.news.length > 0) {
        html += '<h4>Recent News</h4>';
        researchData.news.forEach(item => {
            html += `
                <div class="research-item">
                    <h4>${item.title}</h4>
                    <p>${item.summary}</p>
                    <div class="source">${item.source} - ${item.date}</div>
                </div>
            `;
        });
    }

    if (researchData.litigation && researchData.litigation.length > 0) {
        html += '<h4>Litigation History</h4>';
        researchData.litigation.forEach(item => {
            html += `
                <div class="research-item" style="border-left: 3px solid #ef4444;">
                    <h4>${item.case_type}</h4>
                    <p>${item.description}</p>
                    <div class="source">Status: ${item.status}</div>
                </div>
            `;
        });
    }

    container.innerHTML = html || '<p>No significant findings.</p>';
}

// Credit Analysis
async function performAnalysis() {
    const primaryInsights = {
        factory_capacity_utilization: parseInt(document.getElementById('capacityUtil').value) || 0,
        management_quality: document.getElementById('managementQuality').value,
        site_visit_remarks: document.getElementById('siteVisitRemarks').value,
        management_notes: document.getElementById('managementNotes').value
    };

    showLoading('Running comprehensive credit analysis...');

    try {
        const response = await fetch('/api/analyze', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                financial_data: parsedData.financial_statements || {},
                gst_data: parsedData.gst_data || {},
                bank_data: parsedData.bank_statement || {},
                research_data: researchData,
                primary_insights: primaryInsights
            })
        });

        // Check if response is JSON
        const contentType = response.headers.get('content-type');
        if (!contentType || !contentType.includes('application/json')) {
            const text = await response.text();
            console.error('Server returned HTML:', text);
            throw new Error('Server error - check console for details');
        }

        analysisData = await response.json();
        displayAnalysisResults();
        
        document.getElementById('cam').style.display = 'block';
        document.getElementById('btnGenerateCAM').disabled = false;
        scrollToSection('analysis');
    } catch (error) {
        console.error('Analysis error:', error);
        alert('Error performing analysis: ' + error.message);
    } finally {
        hideLoading();
    }
}

function displayAnalysisResults() {
    const { score, reconciliation, risk_factors, recommendation } = analysisData;

    // Display Score
    const scoreValue = document.getElementById('scoreValue');
    const scoreCircle = document.getElementById('scoreCircle');
    scoreValue.textContent = Math.round(score.total_score);
    scoreCircle.style.setProperty('--score', score.total_score / 10);

    // Score breakdown
    const breakdownHtml = Object.entries(score.component_scores).map(([key, value]) => `
        <div class="score-item">
            <span>${formatComponentName(key)}</span>
            <span>${Math.round(value)}/100</span>
        </div>
    `).join('');
    document.getElementById('scoreBreakdown').innerHTML = breakdownHtml;

    // Reconciliation
    displayReconciliation(reconciliation);

    // Risk Factors
    displayRiskFactors(risk_factors);

    // Five Cs
    displayFiveCs(score.component_scores);

    document.getElementById('analysisResults').style.display = 'block';
}

function displayReconciliation(reconciliation) {
    const details = document.getElementById('reconciliationDetails');
    if (!details) return;

    const discrepancy = reconciliation.discrepancy_percentage || 0;
    const statusClass = discrepancy > 20 ? 'text-danger' : discrepancy > 10 ? 'text-warning' : 'text-success';
    
    details.innerHTML = `
        <div style="display: grid; grid-template-columns: repeat(2, 1fr); gap: 1rem; margin-top: 1rem;">
            <div>
                <strong>GST Declared Sales:</strong> ₹${(reconciliation.gst_sales / 100000).toFixed(2)} Lakhs
            </div>
            <div>
                <strong>Bank Credits:</strong> ₹${(reconciliation.bank_credits / 100000).toFixed(2)} Lakhs
            </div>
            <div>
                <strong>Discrepancy:</strong> <span class="${statusClass}">${discrepancy.toFixed(1)}%</span>
            </div>
            <div>
                <strong>Status:</strong> ${reconciliation.status}
            </div>
        </div>
    `;
}

function displayRiskFactors(riskFactors) {
    const container = document.getElementById('riskFactors');
    if (!container) return;

    container.innerHTML = riskFactors.map(risk => `
        <div class="risk-factor ${risk.severity.toLowerCase()}">
            <div class="risk-icon">
                <i class="fas fa-${risk.severity === 'High' ? 'exclamation-circle' : risk.severity === 'Medium' ? 'exclamation-triangle' : 'info-circle'}"></i>
            </div>
            <div class="risk-content">
                <h4>${risk.category}</h4>
                <p>${risk.description}</p>
                <small>Impact: ${risk.impact}</small>
            </div>
        </div>
    `).join('');
}

function displayFiveCs(scores) {
    const container = document.getElementById('fiveCsGrid');
    if (!container) return;

    const csMapping = {
        'character': { label: 'Character', icon: 'fa-user-check' },
        'capacity': { label: 'Capacity', icon: 'fa-chart-line' },
        'capital': { label: 'Capital', icon: 'fa-coins' },
        'collateral': { label: 'Collateral', icon: 'fa-building' },
        'conditions': { label: 'Conditions', icon: 'fa-globe' }
    };

    container.innerHTML = Object.entries(csMapping).map(([key, config]) => {
        const score = scores[key] || 0;
        const rating = score >= 80 ? 'Excellent' : score >= 60 ? 'Good' : score >= 40 ? 'Average' : 'Poor';
        const color = score >= 80 ? 'text-success' : score >= 60 ? 'text-warning' : 'text-danger';
        
        return `
            <div class="cs-item">
                <div class="cs-icon ${color}">
                    <i class="fas ${config.icon}"></i>
                </div>
                <div class="cs-label">${config.label}</div>
                <div class="cs-rating ${color}">${Math.round(score)} - ${rating}</div>
            </div>
        `;
    }).join('');
}

// CAM Generation
async function generateCAM() {
    const companyInfo = {
        name: document.getElementById('companyName').value || 'Company Name',
        cin: document.getElementById('cinNumber').value,
        promoter: document.getElementById('promoterName').value,
        sector: document.getElementById('sector').value
    };

    showLoading('Generating Credit Appraisal Memo...');

    try {
        const response = await fetch('/api/generate-cam', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                company_info: companyInfo,
                financial_analysis: parsedData,
                risk_assessment: analysisData.risk_factors,
                score: analysisData.score,
                recommendation: analysisData.recommendation,
                research_findings: researchData,
                primary_insights: {
                    capacity_utilization: document.getElementById('capacityUtil').value,
                    management_quality: document.getElementById('managementQuality').value,
                    site_visit_remarks: document.getElementById('siteVisitRemarks').value
                }
            })
        });

        // Check if response is JSON
        const contentType = response.headers.get('content-type');
        if (!contentType || !contentType.includes('application/json')) {
            const text = await response.text();
            console.error('Server returned HTML:', text);
            throw new Error('Server error - check console for details');
        }

        camData = await response.json();
        displayCAM();
    } catch (error) {
        console.error('CAM error:', error);
        alert('Error generating CAM: ' + error.message);
    } finally {
        hideLoading();
    }
}

function displayCAM() {
    const { recommendation, score } = analysisData;
    const camPreview = document.getElementById('camPreview');
    const camMeta = document.getElementById('camMeta');
    const camContent = document.getElementById('camContent');

    camMeta.innerHTML = `
        <div><strong>Company:</strong> ${document.getElementById('companyName').value}</div>
        <div><strong>Date:</strong> ${new Date().toLocaleDateString()}</div>
        <div><strong>Credit Score:</strong> ${Math.round(score.total_score)}</div>
        <div><strong>Recommendation:</strong> ${recommendation.decision}</div>
    `;

    const recClass = recommendation.decision.toLowerCase().includes('reject') ? 'reject' : 
                     recommendation.decision.toLowerCase().includes('approve') ? 'approve' : '';

    camContent.innerHTML = `
        <div class="recommendation-box ${recClass}">
            <h3>Recommendation: ${recommendation.decision}</h3>
            <p><strong>Proposed Limit:</strong> ₹${(recommendation.proposed_limit / 100000).toFixed(2)} Lakhs</p>
            <p><strong>Interest Rate:</strong> ${recommendation.interest_rate}%</p>
            <p><strong>Risk Premium:</strong> ${recommendation.risk_premium}%</p>
        </div>

        <h3>Executive Summary</h3>
        <p>${camData.content || generateExecutiveSummary()}</p>

        <h3>Financial Analysis</h3>
        <ul>
            <li>GST-Bank Reconciliation: ${analysisData.reconciliation.status}</li>
            <li>Debt Service Coverage Ratio: ${analysisData.score.component_scores.capacity || 'N/A'}</li>
            <li>Debt-to-Equity Ratio: ${analysisData.score.component_scores.capital || 'N/A'}</li>
        </ul>

        <h3>Key Risk Factors</h3>
        <ul>
            ${analysisData.risk_factors.map(r => `<li>${r.category}: ${r.description}</li>`).join('')}
        </ul>

        <h3>Secondary Research Findings</h3>
        <p>${Object.keys(researchData).length > 0 ? 'Research completed with findings documented.' : 'No adverse findings.'}</p>

        <h3>Primary Due Diligence</h3>
        <p>Factory Capacity Utilization: ${document.getElementById('capacityUtil').value}%</p>
        <p>Management Quality: ${document.getElementById('managementQuality').value}</p>

        <h3>Decision Rationale</h3>
        <p>${recommendation.rationale}</p>
    `;

    camPreview.style.display = 'block';
    scrollToSection('cam');
}

function generateExecutiveSummary() {
    const { score, recommendation } = analysisData;
    const companyName = document.getElementById('companyName').value;
    
    return `Based on comprehensive analysis of ${companyName || 'the company'}, the credit score is ${Math.round(score.total_score)}/1000. ` +
           `The company shows ${score.total_score >= 700 ? 'strong' : score.total_score >= 500 ? 'moderate' : 'weak'} creditworthiness. ` +
           `Key strengths include ${score.component_scores.capital >= 70 ? 'strong capital structure' : 'areas for improvement in capital management'}. ` +
           `Primary concerns identified: ${analysisData.risk_factors.slice(0, 2).map(r => r.category).join(', ') || 'None'}.`;
}

function downloadCAM() {
    const blob = new Blob([camData.content || document.getElementById('camContent').innerText], { type: 'text/plain' });
    const url = window.URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `CAM_${document.getElementById('companyName').value}_${new Date().toISOString().split('T')[0]}.txt`;
    a.click();
}

// Demo Data
async function loadDemoData() {
    showLoading('Loading demo data...');
    
    try {
        const response = await fetch('/api/simulate-data');
        const demoData = await response.json();

        // Populate form fields
        document.getElementById('companyName').value = demoData.company_info.name;
        document.getElementById('cinNumber').value = demoData.company_info.cin;
        document.getElementById('promoterName').value = demoData.company_info.promoter;
        document.getElementById('sector').value = demoData.company_info.sector;
        
        document.getElementById('capacityUtil').value = demoData.primary_insights.factory_capacity_utilization;
        document.getElementById('managementQuality').value = demoData.primary_insights.management_quality;
        document.getElementById('siteVisitRemarks').value = demoData.primary_insights.site_visit_remarks;

        // Set parsed data
        parsedData = {
            financial_statements: demoData.financial_data,
            gst_data: demoData.gst_data,
            bank_statement: demoData.bank_data
        };

        // Simulate research data
        researchData = {
            news: [
                { title: 'Textile sector faces headwinds', summary: 'Raw material prices up 15%', source: 'Economic Times', date: '2026-03-01' }
            ],
            litigation: [
                { case_type: 'Vendor Dispute', description: 'Small vendor payment dispute', status: 'Pending' }
            ]
        };

        // Auto-run analysis
        document.getElementById('companyInfoForm').style.display = 'block';
        document.getElementById('primary').style.display = 'block';
        document.getElementById('analysis').style.display = 'block';
        document.getElementById('btnResearch').disabled = false;
        document.getElementById('btnAnalyze').disabled = false;

        await performAnalysis();
        
    } catch (error) {
        console.error('Demo error:', error);
        alert('Error loading demo data: ' + error.message);
    } finally {
        hideLoading();
    }
}

// Utilities
function showLoading(text) {
    document.getElementById('loadingText').textContent = text;
    document.getElementById('loadingOverlay').style.display = 'flex';
}

function hideLoading() {
    document.getElementById('loadingOverlay').style.display = 'none';
}

function scrollToSection(sectionId) {
    document.getElementById(sectionId).scrollIntoView({ behavior: 'smooth' });
}

function formatComponentName(name) {
    return name.charAt(0).toUpperCase() + name.slice(1);
}

function setupEventListeners() {
    // Smooth scroll for nav links
    document.querySelectorAll('.nav-links a').forEach(link => {
        link.addEventListener('click', (e) => {
            e.preventDefault();
            const target = document.querySelector(link.getAttribute('href'));
            if (target) target.scrollIntoView({ behavior: 'smooth' });
        });
    });
}