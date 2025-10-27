import pandas as pd
import numpy as np
from sklearn.linear_model import LinearRegression
from typing import Dict, Any, List

class BatteryAnalyzer:
    def __init__(self):
        pass
    
    def comprehensive_analysis(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Perform comprehensive battery data analysis - ABSOLUT KEINE REKURSION!"""
        
        # Calculate all metrics INDEPENDENTLY
        health_score = self.calculate_health_score(df)
        degradation_analysis = self.analyze_degradation(df)
        performance_metrics = self.calculate_performance_metrics(df)
        predictive_insights = self.generate_predictive_insights(df)
        anomalies = self.detect_anomalies(df)
        
        # Generate recommendations using ONLY the calculated metrics
        recommendations = self._generate_recommendations_from_metrics(
            df, health_score, degradation_analysis, anomalies
        )
        
        analysis = {
            "health_score": health_score,
            "degradation_analysis": degradation_analysis,
            "performance_metrics": performance_metrics,
            "predictive_insights": predictive_insights,
            "anomalies": anomalies,
            "recommendations": recommendations
        }
        
        return analysis
    
    def calculate_health_score(self, df: pd.DataFrame) -> float:
        """Calculate overall battery health score (0-100)"""
        if 'capacity' not in df.columns or len(df) == 0:
            return 75.0
        
        try:
            initial_capacity = df['capacity'].iloc[0]
            current_capacity = df['capacity'].iloc[-1]
            
            if initial_capacity <= 0:
                return 75.0
                
            health_score = (current_capacity / initial_capacity) * 100
            
            # Adjust based on degradation rate
            if len(df) > 10:
                degradation_rate = self._calculate_degradation_rate(df)
                if degradation_rate > 1.0:
                    health_score *= 0.9
                elif degradation_rate < 0.1:
                    health_score *= 1.1
            
            return max(0, min(100, health_score))
        except:
            return 75.0
    
    def _calculate_degradation_rate(self, df: pd.DataFrame) -> float:
        """Calculate capacity degradation rate per cycle"""
        if 'capacity' not in df.columns or len(df) < 2:
            return 0.0
        
        try:
            X = np.array(range(len(df))).reshape(-1, 1)
            y = df['capacity'].values
            
            model = LinearRegression()
            model.fit(X, y)
            
            return abs(model.coef_[0])
        except:
            return 0.0
    
    def analyze_degradation(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Analyze capacity degradation patterns"""
        if 'capacity' not in df.columns:
            return {"error": "Capacity data not available"}
        
        try:
            degradation_rate = self._calculate_degradation_rate(df)
            initial_capacity = df['capacity'].iloc[0]
            current_capacity = df['capacity'].iloc[-1]
            total_loss = initial_capacity - current_capacity
            
            if initial_capacity > 0:
                loss_percentage = (total_loss / initial_capacity) * 100
            else:
                loss_percentage = 0
            
            degradation = {
                "total_loss": total_loss,
                "loss_percentage": loss_percentage,
                "rate_per_cycle": degradation_rate,
                "trend": "stable"
            }
            
            # Determine trend
            if degradation_rate > 0.5:
                degradation["trend"] = "high_degradation"
            elif degradation_rate > 0.2:
                degradation["trend"] = "moderate_degradation"
            elif degradation_rate > 0.05:
                degradation["trend"] = "low_degradation"
            else:
                degradation["trend"] = "very_low_degradation"
            
            return degradation
        except Exception as e:
            return {"error": f"Degradation analysis failed: {str(e)}"}
    
    def calculate_performance_metrics(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Calculate various performance metrics"""
        metrics = {}
        
        try:
            if 'capacity' in df.columns:
                metrics.update({
                    "current_capacity": float(df['capacity'].iloc[-1]),
                    "capacity_stability": float(df['capacity'].std()) if len(df) > 1 else 0.0,
                    "capacity_range": [float(df['capacity'].min()), float(df['capacity'].max())]
                })
            
            if 'voltage' in df.columns:
                metrics.update({
                    "avg_voltage": float(df['voltage'].mean()),
                    "voltage_stability": float(df['voltage'].std()) if len(df) > 1 else 0.0,
                })
            
            if 'current' in df.columns:
                metrics.update({
                    "avg_current": float(df['current'].mean()),
                    "current_variability": float(df['current'].std()) if len(df) > 1 else 0.0,
                })
        except:
            pass
        
        return metrics
    
    def generate_predictive_insights(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Generate predictive insights using ML"""
        insights = {}
        
        if 'capacity' in df.columns and len(df) > 10:
            try:
                X = np.array(range(len(df))).reshape(-1, 1)
                y = df['capacity'].values
                
                model = LinearRegression()
                model.fit(X, y)
                
                # Predict next 5 cycles (reduced from 10 for simplicity)
                future_cycles = np.array(range(len(df), len(df) + 5)).reshape(-1, 1)
                predictions = model.predict(future_cycles)
                
                insights["future_capacity"] = [max(0, float(pred)) for pred in predictions]
                insights["confidence"] = "medium"
                
            except Exception as e:
                insights["error"] = str(e)
        
        return insights
    
    def detect_anomalies(self, df: pd.DataFrame) -> List[Dict[str, Any]]:
        """Detect anomalies in battery data"""
        anomalies = []
        
        if 'capacity' in df.columns and len(df) > 5:
            try:
                mean_cap = df['capacity'].mean()
                std_cap = df['capacity'].std()
                
                if std_cap > 0:
                    for idx, row in df.iterrows():
                        z_score = abs(row['capacity'] - mean_cap) / std_cap
                        if z_score > 2:
                            anomalies.append({
                                "cycle": int(idx),
                                "metric": "capacity",
                                "value": float(row['capacity']),
                                "severity": "high" if z_score > 3 else "medium"
                            })
            except:
                pass
        
        return anomalies
    
    def _generate_recommendations_from_metrics(self, 
                                             df: pd.DataFrame,
                                             health_score: float,
                                             degradation_analysis: Dict[str, Any],
                                             anomalies: List[Dict[str, Any]]) -> List[str]:
        """Generate recommendations from pre-calculated metrics - ABSOLUT KEINE REKURSION!"""
        recommendations = []
        
        # Health-based recommendations
        if health_score < 50:
            recommendations.append("🚨 Consider battery replacement soon - health score is critical")
        elif health_score < 70:
            recommendations.append("⚠️ Monitor battery health closely - moderate degradation detected")
        else:
            recommendations.append("✅ Battery health is good - continue regular maintenance")
        
        # Degradation-based recommendations
        degradation_trend = degradation_analysis.get("trend", "stable")
        if degradation_trend == "high_degradation":
            recommendations.append("📉 High degradation rate detected - investigate usage patterns")
        elif degradation_trend == "moderate_degradation":
            recommendations.append("📊 Moderate degradation - optimize charging cycles")
        
        # Anomaly-based recommendations
        if anomalies and len(anomalies) > 0:
            recommendations.append("🔍 Anomalies detected in capacity data")
        
        # Data quality recommendations
        if len(df) < 10:
            recommendations.append("📈 Collect more data for better analysis accuracy")
        
        # General battery maintenance recommendations
        general_recommendations = [
            "🔋 Maintain optimal state of charge (20-80%)",
            "🌡️ Avoid extreme temperatures",
            "⚡ Use manufacturer-recommended charging equipment"
        ]
        
        # Add general recommendations if needed
        if len(recommendations) < 3:
            recommendations.extend(general_recommendations[:3 - len(recommendations)])
        
        return recommendations[:5]
    
    # ENTFERNE DIE ALTE generate_recommendations METHODE KOMPLETT!
    # Sie wird nicht mehr gebraucht!