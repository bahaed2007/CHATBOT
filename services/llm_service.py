import random
from typing import Dict, Any, List

class LLMService:
    def __init__(self):
        pass
    
    def get_available_models(self) -> List[str]:
        return ["local-smart", "local-basic"]
    
    def generate_response(self, prompt: str, context: Dict[str, Any], model: str = "local-smart") -> Dict[str, Any]:
        """Generate intelligent dummy responses without API calls"""
        
        prompt_lower = prompt.lower()
        
        # Context-aware responses
        if any(word in prompt_lower for word in ['health', 'condition', 'status']):
            response = self._get_health_response(context)
        elif any(word in prompt_lower for word in ['predict', 'future', 'forecast']):
            response = self._get_prediction_response(context)
        elif any(word in prompt_lower for word in ['trend', 'degradation', 'decline']):
            response = self._get_trend_response(context)
        elif any(word in prompt_lower for word in ['anomaly', 'problem', 'issue']):
            response = self._get_anomaly_response(context)
        elif any(word in prompt_lower for word in ['recommend', 'suggest', 'advice']):
            response = self._get_recommendation_response(context)
        else:
            response = self._get_general_response(context)
        
        return response
    
    def _get_health_response(self, context: Dict[str, Any]) -> Dict[str, Any]:
        analysis = context.get('analysis', {})
        health_score = analysis.get('health_score', 75)
        
        if health_score >= 80:
            response_text = "The battery is in excellent health with minimal degradation. Continue current maintenance practices."
        elif health_score >= 60:
            response_text = "The battery shows moderate health with some degradation. Regular monitoring is recommended."
        else:
            response_text = "The battery health is concerning with significant degradation. Consider replacement soon."
        
        return {
            "response": response_text,
            "suggestions": [
                "Monitor capacity weekly",
                "Check voltage stability",
                "Maintain optimal temperature ranges"
            ]
        }
    
    def _get_prediction_response(self, context: Dict[str, Any]) -> Dict[str, Any]:
        analysis = context.get('analysis', {})
        insights = analysis.get('predictive_insights', {})
        
        if 'future_capacity' in insights:
            future_caps = insights['future_capacity']
            response_text = f"Based on current trends, I predict the capacity will be {future_caps[0]:.1f}% in the next cycle."
        else:
            response_text = "I need more historical data to make accurate predictions. Continue collecting data for better forecasts."
        
        return {
            "response": response_text,
            "suggestions": [
                "Collect more cycles for better predictions",
                "Monitor degradation rate changes",
                "Compare with manufacturer specifications"
            ]
        }
    
    def _get_trend_response(self, context: Dict[str, Any]) -> Dict[str, Any]:
        analysis = context.get('analysis', {})
        degradation = analysis.get('degradation_analysis', {})
        
        trend = degradation.get('trend', 'stable')
        rate = degradation.get('rate_per_cycle', 0)
        
        response_text = f"The battery shows {trend.replace('_', ' ')} degradation with a rate of {rate:.3f}% per cycle."
        
        return {
            "response": response_text,
            "suggestions": [
                "Track degradation rate monthly",
                "Compare with expected lifespan",
                "Optimize usage patterns if degradation is high"
            ]
        }
    
    def _get_anomaly_response(self, context: Dict[str, Any]) -> Dict[str, Any]:
        analysis = context.get('analysis', {})
        anomalies = analysis.get('anomalies', [])
        
        if anomalies:
            response_text = f"I detected {len(anomalies)} anomalies in the capacity data that may need investigation."
        else:
            response_text = "No significant anomalies detected in the current data. The battery appears to be operating normally."
        
        return {
            "response": response_text,
            "suggestions": [
                "Review specific anomaly cycles",
                "Check for measurement errors",
                "Monitor for recurring patterns"
            ]
        }
    
    def _get_recommendation_response(self, context: Dict[str, Any]) -> Dict[str, Any]:
        analysis = context.get('analysis', {})
        recommendations = analysis.get('recommendations', [])
        
        if recommendations:
            response_text = "Here are my key recommendations based on the battery analysis:"
            # Return the actual recommendations from analysis
            return {
                "response": response_text,
                "suggestions": recommendations[:3]  # Return top 3 recommendations
            }
        else:
            response_text = "Based on the analysis, continue current maintenance practices as the battery is performing well."
            
            return {
                "response": response_text,
                "suggestions": [
                    "Continue regular monitoring",
                    "Maintain optimal charging habits",
                    "Follow manufacturer guidelines"
                ]
            }
    
    def _get_general_response(self, context: Dict[str, Any]) -> Dict[str, Any]:
        general_responses = [
            "I've analyzed your battery data and can provide insights on performance, health, and maintenance recommendations.",
            "The battery data shows interesting patterns. I can help you understand specific aspects of the performance.",
            "Based on the available data, I can assist with capacity analysis, degradation tracking, and maintenance planning."
        ]
        
        return {
            "response": random.choice(general_responses),
            "suggestions": [
                "Ask about battery health status",
                "Request capacity predictions", 
                "Inquire about maintenance recommendations"
            ]
        }