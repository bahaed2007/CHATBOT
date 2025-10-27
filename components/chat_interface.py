import streamlit as st
import pandas as pd
from typing import Dict, Any, List
import plotly.graph_objects as go
import plotly.express as px

class ChatInterface:
    def __init__(self):
        self.message_history = []
    
    def display_message(self, role: str, content: str, **kwargs):
        """Display a chat message with enhanced formatting"""
        
        with st.chat_message(role):
            if role == "user":
                st.markdown(f"**You:** {content}")
            else:
                # Parse structured response
                if isinstance(content, dict):
                    self._display_structured_response(content)
                else:
                    st.markdown(f"**BatteryBot:** {content}")
                
                # Display additional components
                if "plot_data" in kwargs:
                    self._display_plot(kwargs["plot_data"])
                
                if "suggestions" in kwargs:
                    self._display_suggestions(kwargs["suggestions"])
    
    def _display_structured_response(self, response_data: Dict[str, Any]):
        """Display structured LLM response"""
        
        st.markdown(f"**BatteryBot:** {response_data.get('response', '')}")
        
        # Display warnings
        if response_data.get('warnings'):
            with st.container():
                st.error("⚠️ **Important Notes:**")
                for warning in response_data['warnings']:
                    st.write(f"• {warning}")
        
        # Display analysis insights
        if response_data.get('analysis'):
            with st.expander("📊 Analysis Insights"):
                for key, value in response_data['analysis'].items():
                    st.write(f"**{key.replace('_', ' ').title()}:** {value}")
        
        # Display suggestions
        if response_data.get('suggestions'):
            self._display_suggestions(response_data['suggestions'])
    
    def _display_suggestions(self, suggestions: List[str]):
        """Display actionable suggestions"""
        with st.container():
            st.info("💡 **Suggestions:**")
            for suggestion in suggestions:
                st.write(f"• {suggestion}")
    
    def _display_plot(self, plot_data: Dict[str, Any]):
        """Display interactive plot"""
        if plot_data['type'] == 'capacity_trend':
            fig = self._create_capacity_trend_plot(plot_data['data'])
            st.plotly_chart(fig, use_container_width=True)
    
    def _create_capacity_trend_plot(self, data: pd.DataFrame) -> go.Figure:
        """Create capacity trend plot"""
        fig = px.line(data, x='cycle', y='capacity', 
                     title="Battery Capacity Trend",
                     labels={'capacity': 'Capacity (%)', 'cycle': 'Cycle Number'})
        
        fig.update_traces(line=dict(color='red', width=3),
                         mode='lines+markers')
        
        fig.update_layout(
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)',
            font=dict(size=12),
            hovermode='x unified'
        )
        
        return fig

def create_analysis_dashboard(analysis: Dict[str, Any]):
    """Create comprehensive analysis dashboard"""
    
    st.subheader("🔍 Comprehensive Battery Analysis")
    
    # Health Score
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        health_score = analysis.get('health_score', 0)
        st.metric("Overall Health Score", f"{health_score:.1f}/100")
    
    with col2:
        degradation = analysis.get('degradation_analysis', {})
        st.metric("Degradation Rate", f"{degradation.get('rate_per_cycle', 0):.3f}%/cycle")
    
    with col3:
        total_loss = degradation.get('total_loss', 0)
        st.metric("Total Capacity Loss", f"{total_loss:.2f}%")
    
    with col4:
        anomalies = len(analysis.get('anomalies', []))
        st.metric("Anomalies Detected", anomalies)
    
    # Detailed Analysis
    with st.expander("📈 Detailed Analysis", expanded=True):
        tab1, tab2, tab3, tab4 = st.tabs(["Performance", "Predictions", "Anomalies", "Recommendations"])
        
        with tab1:
            metrics = analysis.get('performance_metrics', {})
            for key, value in metrics.items():
                if isinstance(value, list):
                    st.write(f"**{key.replace('_', ' ').title()}:** {value[0]:.2f} - {value[1]:.2f}")
                elif isinstance(value, float):
                    st.write(f"**{key.replace('_', ' ').title()}:** {value:.2f}")
                else:
                    st.write(f"**{key.replace('_', ' ').title()}:** {value}")
        
        with tab2:
            insights = analysis.get('predictive_insights', {})
            if 'future_capacity' in insights:
                st.write("**Predicted Future Capacity:**")
                for i, cap in enumerate(insights['future_capacity']):
                    st.write(f"Cycle {i+1}: {cap:.2f}%")
            
            if 'eol_estimation' in insights:
                st.write(f"**Estimated End of Life:** Cycle {insights['eol_estimation']}")
        
        with tab3:
            anomalies = analysis.get('anomalies', [])
            if anomalies:
                for anomaly in anomalies:
                    st.warning(f"Cycle {anomaly['cycle']}: {anomaly['metric']} = {anomaly['value']:.2f}")
            else:
                st.success("No anomalies detected")
        
        with tab4:
            recommendations = analysis.get('recommendations', [])
            for rec in recommendations:
                st.write(f"• {rec}")