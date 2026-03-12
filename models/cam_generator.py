from datetime import datetime

class CAMGenerator:
    def generate(self, data):
        """Generate Credit Appraisal Memo content"""
        
        company = data.get('company_info', {})
        score = data.get('score', {})
        recommendation = data.get('recommendation', {})
        risk_factors = data.get('risk_assessment', [])
        research = data.get('research_findings', {})
        primary = data.get('primary_insights', {})
        
        cam = f"""
================================================================================
                    CREDIT APPRAISAL MEMO (CAM)
================================================================================

Date: {datetime.now().strftime('%B %d, %Y')}
Prepared by: Intelli-Credit AI System

--------------------------------------------------------------------------------
SECTION 1: BORROWER INFORMATION
--------------------------------------------------------------------------------

Company Name        : {company.get('name', 'N/A')}
CIN Number          : {company.get('cin', 'N/A')}
Promoter            : {company.get('promoter', 'N/A')}
Sector              : {company.get('sector', 'N/A').upper()}
Date of Appraisal   : {datetime.now().strftime('%d-%m-%Y')}

--------------------------------------------------------------------------------
SECTION 2: EXECUTIVE SUMMARY
--------------------------------------------------------------------------------

RECOMMENDATION: {recommendation.get('decision', 'PENDING')}

Credit Score: {score.get('total_score', 0):.0f}/1000

Proposed Credit Limit: Rs. {recommendation.get('proposed_limit', 0)/100000:.2f} Lakhs
Interest Rate: {recommendation.get('interest_rate', 0):.2f}%
Risk Premium: {recommendation.get('risk_premium', 0):.2f}%

--------------------------------------------------------------------------------
SECTION 3: FIVE Cs OF CREDIT ANALYSIS
--------------------------------------------------------------------------------

CHARACTER (Weight: 20%): {score.get('component_scores', {}).get('character', 0):.0f}/100
- Promoter background and track record
- Management quality assessment
- Litigation history review

CAPACITY (Weight: 30%): {score.get('component_scores', {}).get('capacity', 0):.0f}/100
- Cash flow generation ability
- Debt service coverage ratio
- GST-Bank reconciliation status

CAPITAL (Weight: 20%): {score.get('component_scores', {}).get('capital', 0):.0f}/100
- Debt-to-equity ratio
- Capital structure adequacy
- Leverage assessment

COLLATERAL (Weight: 15%): {score.get('component_scores', {}).get('collateral', 0):.0f}/100
- Security coverage
- Asset quality
- Realizable value

CONDITIONS (Weight: 15%): {score.get('component_scores', {}).get('conditions', 0):.0f}/100
- Sector outlook
- Capacity utilization
- External factors

--------------------------------------------------------------------------------
SECTION 4: FINANCIAL ANALYSIS
--------------------------------------------------------------------------------

GST-BANK RECONCILIATION:
- GST Declared Sales: Rs. {data.get('financial_analysis', {}).get('gst_data', {}).get('gstr1_sales', 0)/100000:.2f} Lakhs
- Bank Credits: Rs. {data.get('financial_analysis', {}).get('bank_data', {}).get('total_credits', 0)/100000:.2f} Lakhs
- Discrepancy: {data.get('financial_analysis', {}).get('reconciliation', {}).get('discrepancy_percentage', 0):.1f}%

KEY FINANCIAL RATIOS:
- Debt Service Coverage Ratio: {data.get('financial_analysis', {}).get('financial_statements', {}).get('dscr', 'N/A')}
- Debt-to-Equity Ratio: {data.get('financial_analysis', {}).get('financial_statements', {}).get('debt_equity_ratio', 'N/A')}

--------------------------------------------------------------------------------
SECTION 5: RISK ASSESSMENT
--------------------------------------------------------------------------------

IDENTIFIED RISK FACTORS:

"""
        
        for risk in risk_factors:
            cam += f"""
[{risk.get('severity', 'N/A').upper()} RISK] {risk.get('category', 'N/A')}
Description: {risk.get('description', 'N/A')}
Impact: {risk.get('impact', 'N/A')}

"""
        
        cam += f"""
--------------------------------------------------------------------------------
SECTION 6: SECONDARY RESEARCH FINDINGS
--------------------------------------------------------------------------------

LITIGATION HISTORY:
{self._format_research_items(research.get('litigation', []))}

NEWS & MEDIA:
{self._format_research_items(research.get('news', []))}

REGULATORY COMPLIANCE:
{self._format_research_items(research.get('regulatory', []))}

--------------------------------------------------------------------------------
SECTION 7: PRIMARY DUE DILIGENCE
--------------------------------------------------------------------------------

Site Visit Observations:
- Factory Capacity Utilization: {primary.get('capacity_utilization', 'N/A')}%
- Management Quality: {primary.get('management_quality', 'N/A')}
- Remarks: {primary.get('site_visit_remarks', 'N/A')}

--------------------------------------------------------------------------------
SECTION 8: DECISION RATIONALE
--------------------------------------------------------------------------------

{recommendation.get('rationale', 'Detailed rationale based on comprehensive analysis')}

--------------------------------------------------------------------------------
SECTION 9: TERMS & CONDITIONS (If Approved)
--------------------------------------------------------------------------------

1. Credit Limit: Rs. {recommendation.get('proposed_limit', 0)/100000:.2f} Lakhs
2. Interest Rate: {recommendation.get('interest_rate', 0):.2f}% per annum
3. Risk Premium: {recommendation.get('risk_premium', 0):.2f}%
4. Tenure: To be decided based on requirement
5. Security: As per bank norms
6. Covenants: 
   - Quarterly financial statements submission
   - Stock statement submission (monthly)
   - No adverse change in management
   - Maintenance of minimum DSCR of 1.25

--------------------------------------------------------------------------------
SECTION 10: APPROVALS
--------------------------------------------------------------------------------

Prepared by: ___________________
Credit Officer

Reviewed by: ___________________
Senior Credit Manager

Approved by: ___________________
Chief Risk Officer

================================================================================
                         END OF CREDIT APPRAISAL MEMO
================================================================================
"""
        
        return cam
    
    def _format_research_items(self, items):
        """Format research items for CAM"""
        if not items:
            return "No adverse findings"
        
        formatted = ""
        for item in items:
            formatted += f"- {item.get('title', item.get('case_type', 'N/A'))}: {item.get('summary', item.get('description', 'N/A'))}\n"
        
        return formatted