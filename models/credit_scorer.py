import numpy as np
from datetime import datetime

class CreditScorer:
    def __init__(self):
        self.weights = {
            'character': 0.20,
            'capacity': 0.30,
            'capital': 0.20,
            'collateral': 0.15,
            'conditions': 0.15
        }
    
    def calculate_score(self, financial_data, gst_data, bank_data, 
                       research_data, reconciliation, primary_insights):
        """Calculate comprehensive credit score"""
        
        component_scores = {}
        
        # Character (20%)
        component_scores['character'] = self._score_character(research_data, primary_insights)
        
        # Capacity (30%)
        component_scores['capacity'] = self._score_capacity(financial_data, gst_data, bank_data, reconciliation)
        
        # Capital (20%)
        component_scores['capital'] = self._score_capital(financial_data)
        
        # Collateral (15%)
        component_scores['collateral'] = self._score_collateral(financial_data)
        
        # Conditions (15%)
        component_scores['conditions'] = self._score_conditions(research_data, primary_insights)
        
        # Calculate weighted total
        total_score = sum(
            component_scores[component] * weight 
            for component, weight in self.weights.items()
        )
        
        return {
            'total_score': total_score,
            'component_scores': component_scores,
            'calculated_at': datetime.now().isoformat()
        }
    
    def _score_character(self, research_data, primary_insights):
        """Score character based on promoter background and management quality"""
        score = 70  # Base score
        
        # Check litigation
        litigation = research_data.get('litigation', [])
        if len(litigation) > 0:
            score -= len(litigation) * 10
        
        # Check news sentiment
        news = research_data.get('news', [])
        negative_keywords = ['fraud', 'default', 'raid', 'investigation']
        for item in news:
            if any(keyword in item.get('title', '').lower() for keyword in negative_keywords):
                score -= 5
        
        # Management quality from primary insights
        mgmt_quality = primary_insights.get('management_quality', 'Average')
        mgmt_scores = {'Excellent': 15, 'Good': 10, 'Average': 0, 'Poor': -15}
        score += mgmt_scores.get(mgmt_quality, 0)
        
        return max(0, min(100, score))
    
    def _score_capacity(self, financial_data, gst_data, bank_data, reconciliation):
        """Score capacity based on cash flow and repayment ability"""
        score = 70
        
        # DSCR scoring
        dscr = financial_data.get('dscr', 1.0)
        if dscr >= 1.5:
            score += 20
        elif dscr >= 1.25:
            score += 10
        elif dscr < 1.0:
            score -= 20
        
        # GST-Bank reconciliation
        discrepancy = reconciliation.get('discrepancy_percentage', 0)
        if discrepancy > 30:
            score -= 30
        elif discrepancy > 20:
            score -= 20
        elif discrepancy > 10:
            score -= 10
        else:
            score += 10
        
        # Bank balance health
        avg_balance = bank_data.get('average_balance', 0)
        total_credits = bank_data.get('total_credits', 1)
        if avg_balance / total_credits > 0.1:
            score += 10
        
        # Bounce count
        bounce_count = bank_data.get('bounce_count', 0)
        score -= bounce_count * 3
        
        return max(0, min(100, score))
    
    def _score_capital(self, financial_data):
        """Score capital structure"""
        score = 70
        
        debt_equity = financial_data.get('debt_equity_ratio', 1.0)
        
        if debt_equity <= 1.0:
            score += 20
        elif debt_equity <= 2.0:
            score += 10
        elif debt_equity > 3.0:
            score -= 20
        
        return max(0, min(100, score))
    
    def _score_collateral(self, financial_data):
        """Score collateral coverage"""
        # Simplified - in production would use actual collateral valuation
        return 75  # Default moderate score
    
    def _score_conditions(self, research_data, primary_insights):
        """Score external conditions and sector health"""
        score = 70
        
        # Capacity utilization
        capacity_util = primary_insights.get('factory_capacity_utilization', 75)
        if capacity_util >= 80:
            score += 15
        elif capacity_util >= 60:
            score += 5
        elif capacity_util < 40:
            score -= 20
        
        # Sector analysis
        sector_analysis = research_data.get('sector_analysis', [])
        if sector_analysis:
            score += 5
        
        return max(0, min(100, score))
    
    def identify_risk_factors(self, score_result, reconciliation, research_data):
        """Identify specific risk factors"""
        risks = []
        
        # GST-Bank mismatch
        discrepancy = reconciliation.get('discrepancy_percentage', 0)
        if discrepancy > 20:
            risks.append({
                'category': 'Revenue Verification',
                'description': f'GST-Bank discrepancy of {discrepancy:.1f}% indicates potential revenue inflation',
                'severity': 'High' if discrepancy > 30 else 'Medium',
                'impact': 'Affects capacity assessment'
            })
        
        # Litigation risk
        litigation = research_data.get('litigation', [])
        if litigation:
            risks.append({
                'category': 'Legal Risk',
                'description': f'{len(litigation)} pending litigation(s) found',
                'severity': 'Medium',
                'impact': 'Character and repayment priority concern'
            })
        
        # Low capacity utilization
        if score_result['component_scores']['capacity'] < 50:
            risks.append({
                'category': 'Operational Risk',
                'description': 'Low debt service coverage ratio indicates repayment stress',
                'severity': 'High',
                'impact': 'Direct impact on loan repayment ability'
            })
        
        # High debt
        if score_result['component_scores']['capital'] < 50:
            risks.append({
                'category': 'Financial Risk',
                'description': 'High debt-to-equity ratio indicates over-leverage',
                'severity': 'Medium',
                'impact': 'Limited capacity for additional debt'
            })
        
        return risks if risks else [{
            'category': 'No Major Risks',
            'description': 'No significant risk factors identified',
            'severity': 'Low',
            'impact': 'N/A'
        }]
    
    def get_recommendation(self, score_result):
        """Generate lending recommendation"""
        total_score = score_result['total_score']
        
        if total_score >= 750:
            decision = "APPROVE"
            limit_multiplier = 0.5
            interest_rate = 10.5
            risk_premium = 1.0
        elif total_score >= 650:
            decision = "APPROVE WITH CONDITIONS"
            limit_multiplier = 0.3
            interest_rate = 12.0
            risk_premium = 2.5
        elif total_score >= 550:
            decision = "REVIEW REQUIRED"
            limit_multiplier = 0.2
            interest_rate = 14.0
            risk_premium = 4.0
        else:
            decision = "REJECT"
            limit_multiplier = 0
            interest_rate = 0
            risk_premium = 0
        
        # Calculate proposed limit (simplified)
        proposed_limit = 50000000 * limit_multiplier  # Base limit
        
        return {
            'decision': decision,
            'proposed_limit': proposed_limit,
            'interest_rate': interest_rate,
            'risk_premium': risk_premium,
            'rationale': self._generate_rationale(score_result, decision)
        }
    
    def _generate_rationale(self, score_result, decision):
        """Generate explanation for the decision"""
        strengths = []
        weaknesses = []
        
        components = score_result['component_scores']
        
        for component, score in components.items():
            if score >= 75:
                strengths.append(component.capitalize())
            elif score < 50:
                weaknesses.append(component.capitalize())
        
        rationale = f"Credit score of {score_result['total_score']:.0f}/1000. "
        
        if strengths:
            rationale += f"Strengths: {', '.join(strengths)}. "
        if weaknesses:
            rationale += f"Concerns: {', '.join(weaknesses)}. "
        
        rationale += f"Decision: {decision} based on overall risk assessment."
        
        return rationale