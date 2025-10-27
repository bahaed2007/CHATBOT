import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
import numpy as np
import streamlit as st

class BatteryVisualizations:
    def __init__(self):
        self.color_palette = {
            'capacity': '#FF6B6B',
            'voltage': '#4ECDC4', 
            'current': '#45B7D1',
            'temperature': '#96CEB4'
        }
    
    def create_comprehensive_dashboard(self, df: pd.DataFrame, analysis: dict) -> None:
        """Create a simple visualization dashboard"""
        
        try:
            # Basic capacity plot
            if 'capacity' in df.columns:
                self._create_basic_plots(df)
            
            # Health indicator
            if 'health_score' in analysis:
                self._create_health_display(analysis['health_score'])
            
            # Degradation info
            if 'degradation_analysis' in analysis:
                self._show_degradation_info(analysis['degradation_analysis'])
                
        except Exception as e:
            st.error(f"Visualization error: {str(e)}")
    
    def _create_basic_plots(self, df: pd.DataFrame) -> None:
        """Create basic battery plots"""
        col1, col2 = st.columns(2)
        
        with col1:
            # Capacity trend
            x_axis = df['cycle'] if 'cycle' in df.columns else df.index
            fig = px.line(df, x=x_axis, y='capacity', 
                         title="Capacity Trend",
                         labels={'capacity': 'Capacity (%)'})
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            # Additional metrics if available
            numeric_cols = [col for col in ['voltage', 'current', 'temperature'] 
                          if col in df.columns]
            if numeric_cols:
                fig = px.line(df, x=df.index, y=numeric_cols[0],
                             title=f"{numeric_cols[0].title()} Trend")
                st.plotly_chart(fig, use_container_width=True)
    
    def _create_health_display(self, health_score: float) -> None:
        """Create health score display"""
        st.subheader("🏥 Battery Health")
        
        if health_score >= 80:
            st.success(f"Health Score: {health_score:.1f}/100 (Good)")
        elif health_score >= 60:
            st.warning(f"Health Score: {health_score:.1f}/100 (Fair)") 
        else:
            st.error(f"Health Score: {health_score:.1f}/100 (Poor)")
    
    def _show_degradation_info(self, degradation: dict) -> None:
        """Show degradation information"""
        st.subheader("📉 Degradation Analysis")
        
        if 'rate_per_cycle' in degradation:
            st.write(f"Degradation Rate: {degradation['rate_per_cycle']:.3f}% per cycle")
        
        if 'total_loss' in degradation:
            st.write(f"Total Capacity Loss: {degradation['total_loss']:.2f}%")