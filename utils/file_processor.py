import pandas as pd
import numpy as np
import io
import os
from typing import Union, Tuple, Optional, Dict, Any

def create_demo_battery_data() -> pd.DataFrame:
    """Create realistic demo battery data"""
    np.random.seed(42)  # For reproducible results
    
    cycles = 100
    base_capacity = 100
    
    # Create realistic capacity degradation with some noise
    capacity = [
        base_capacity - i*0.3 + np.random.normal(0, 0.05) 
        for i in range(cycles)
    ]
    
    # Ensure capacity doesn't go below 0
    capacity = [max(0, cap) for cap in capacity]
    
    df = pd.DataFrame({
        "cycle": list(range(cycles)),
        "capacity": capacity,
        "voltage": [3.7 - i*0.001 + np.random.normal(0, 0.01) for i in range(cycles)],
        "current": [0.5 + np.random.normal(0, 0.02) for _ in range(cycles)],
        "temperature": [25 + np.random.normal(0, 1) for _ in range(cycles)]
    })
    
    return df

def process_csv(file) -> pd.DataFrame:
    """Process CSV battery data file"""
    try:
        # Read CSV file
        if hasattr(file, 'read'):
            # If it's a file-like object
            df = pd.read_csv(file)
        else:
            # If it's a path or bytes
            df = pd.read_csv(io.BytesIO(file.getvalue()))
        
        # Basic data validation
        if df.empty:
            raise ValueError("CSV file is empty")
            
        # Ensure we have at least one numeric column
        numeric_cols = df.select_dtypes(include=[np.number]).columns
        if len(numeric_cols) == 0:
            raise ValueError("No numeric data found in CSV file")
        
        return df
        
    except Exception as e:
        # Fallback to demo data if CSV processing fails
        print(f"CSV processing error: {e}")
        return create_demo_battery_data()

def process_mdf(file) -> Tuple[pd.DataFrame, Dict[str, Any]]:
    """Process MDF file and extract battery-related signals"""
    try:
        # Try to import asammdf
        from asammdf import MDF
        
        # Save uploaded file temporarily
        temp_path = "temp_upload.mf4"
        with open(temp_path, "wb") as f:
            f.write(file.getbuffer())
        
        # Load MDF file
        mdf = MDF(temp_path)
        
        # Extract available signals
        signals = mdf.channels_db
        battery_signals = {}
        
        # Look for common battery-related signal names
        battery_keywords = ['voltage', 'current', 'capacity', 'soc', 'temp', 'cycle', 'charge', 'discharge']
        
        for signal_name in signals.keys():
            lower_name = signal_name.lower()
            if any(keyword in lower_name for keyword in battery_keywords):
                signal_data = mdf.get(signal_name)
                if signal_data is not None:
                    battery_signals[signal_name] = signal_data
        
        # Create DataFrame from available signals
        data_dict = {}
        time_vector = None
        
        for signal_name, signal in battery_signals.items():
            if signal is not None and signal.samples is not None:
                if time_vector is None and signal.timestamps is not None:
                    time_vector = signal.timestamps
                
                # Handle different signal lengths
                if time_vector is not None:
                    min_length = min(len(signal.samples), len(time_vector))
                else:
                    min_length = len(signal.samples)
                
                data_dict[signal_name] = signal.samples[:min_length]
        
        # If no time vector, create one
        if time_vector is None and data_dict:
            max_length = max(len(samples) for samples in data_dict.values())
            time_vector = np.arange(max_length)
        
        if time_vector is not None and data_dict:
            data_dict['time'] = time_vector[:len(next(iter(data_dict.values())))]
        
        df = pd.DataFrame(data_dict)
        
        # Clean up temporary file
        if os.path.exists(temp_path):
            os.remove(temp_path)
        
        # If no battery signals found, use demo data
        if df.empty or len(df.columns) == 0:
            raise ValueError("No battery-related signals found in MDF file")
            
        return df, {"signals_found": list(battery_signals.keys()), "total_signals": len(signals)}
        
    except Exception as e:
        # Fallback: create demo data
        print(f"MDF processing error: {e}")
        return create_demo_battery_data(), {"error": str(e), "using_demo": True}

def process_pdf(file) -> Dict[str, Any]:
    """Extract text from PDF file for battery reports"""
    try:
        # Try to import PyPDF2
        try:
            import PyPDF2
        except ImportError:
            # Fallback to pypdf if PyPDF2 is not available
            import pypdf as PyPDF2
        
        pdf_reader = PyPDF2.PdfReader(io.BytesIO(file.getvalue()))
        text = ""
        for page in pdf_reader.pages:
            text += page.extract_text() + "\n"
        
        # Analyze text for battery-related information
        analysis = analyze_battery_pdf(text)
        
        return {
            "text": text[:1000] + "..." if len(text) > 1000 else text,  # Limit text length
            "pages": len(pdf_reader.pages),
            "analysis": analysis,
            "has_battery_data": any(keyword in text.lower() for keyword in [
                'battery', 'capacity', 'voltage', 'cycle', 'soc', 'charge', 'discharge'
            ])
        }
    except Exception as e:
        print(f"PDF processing error: {e}")
        return {
            "text": f"Error processing PDF: {str(e)}",
            "pages": 0,
            "analysis": {},
            "has_battery_data": False
        }

def analyze_battery_pdf(text: str) -> Dict[str, Any]:
    """Analyze PDF text for battery-related information"""
    text_lower = text.lower()
    analysis = {
        "contains_capacity": any(keyword in text_lower for keyword in ['capacity', 'ah', 'kwh', 'wh']),
        "contains_voltage": any(keyword in text_lower for keyword in ['voltage', 'v', 'volt']),
        "contains_current": any(keyword in text_lower for keyword in ['current', 'a', 'ampere', 'amp']),
        "contains_cycles": any(keyword in text_lower for keyword in ['cycle', 'cycling', 'lifecycle']),
        "contains_temperature": any(keyword in text_lower for keyword in ['temperature', 'temp', '°c', '°f']),
        "contains_efficiency": any(keyword in text_lower for keyword in ['efficiency', 'efficient', 'performance']),
        "word_count": len(text.split()),
        "estimated_pages": len(text.split('\n')) // 50 + 1
    }
    return analysis

def create_battery_plot(df: pd.DataFrame, signal_type: str = "capacity"):
    """Create interactive battery data plots"""
    try:
        import plotly.express as px
        import plotly.graph_objects as go
        
        if signal_type == "capacity" and 'capacity' in df.columns:
            x_axis = df['cycle'] if 'cycle' in df.columns else df.index
            
            fig = go.Figure()
            
            # Main capacity line
            fig.add_trace(go.Scatter(
                x=x_axis, 
                y=df['capacity'],
                mode='lines+markers',
                name='Capacity',
                line=dict(color='#FF6B6B', width=3),
                marker=dict(size=6),
                hovertemplate='Cycle: %{x}<br>Capacity: %{y:.2f}%<extra></extra>'
            ))
            
            # Add trend line if we have enough data
            if len(df) > 5:
                try:
                    x_values = np.array(range(len(df)))
                    y_values = df['capacity'].values
                    
                    # Linear regression for trend line
                    z = np.polyfit(x_values, y_values, 1)
                    trend_line = np.poly1d(z)(x_values)
                    
                    fig.add_trace(go.Scatter(
                        x=x_axis,
                        y=trend_line,
                        mode='lines',
                        name='Trend',
                        line=dict(color='#FF9FF3', width=2, dash='dash'),
                        hovertemplate='Trend: %{y:.2f}%<extra></extra>'
                    ))
                except:
                    pass  # Skip trend line if calculation fails
            
            fig.update_layout(
                title="Battery Capacity Trend",
                xaxis_title="Cycle Number",
                yaxis_title="Capacity (%)",
                hovermode='x unified',
                showlegend=True,
                height=400,
                plot_bgcolor='rgba(0,0,0,0)',
                paper_bgcolor='rgba(0,0,0,0)',
            )
            
            return fig
            
        elif signal_type == "voltage" and 'voltage' in df.columns:
            x_axis = df['cycle'] if 'cycle' in df.columns else df.index
            
            fig = px.line(df, x=x_axis, y='voltage',
                         title="Battery Voltage Trend",
                         labels={'voltage': 'Voltage (V)'})
            
            fig.update_traces(
                line=dict(color='#4ECDC4', width=2),
                marker=dict(size=4)
            )
            
            fig.update_layout(height=350)
            return fig
            
        else:
            # Plot first numeric column if specific type not available
            numeric_cols = df.select_dtypes(include=[np.number]).columns
            if len(numeric_cols) > 0:
                first_col = numeric_cols[0]
                x_axis = df['cycle'] if 'cycle' in df.columns else df.index
                
                fig = px.line(df, x=x_axis, y=first_col,
                             title=f"{first_col.title()} Trend")
                fig.update_layout(height=350)
                return fig
        
        return None
        
    except Exception as e:
        print(f"Plot creation error: {e}")
        return None

def create_comprehensive_dashboard(df: pd.DataFrame, analysis: Dict[str, Any]):
    """Create a comprehensive visualization dashboard"""
    try:
        import plotly.express as px
        import plotly.graph_objects as go
        from plotly.subplots import make_subplots
        
        st = __import__('streamlit')
        
        st.subheader("📊 Comprehensive Analysis Dashboard")
        
        # Create tabs for different visualization types
        tab1, tab2, tab3 = st.tabs(["📈 Trends", "🔍 Health", "📋 Summary"])
        
        with tab1:
            col1, col2 = st.columns(2)
            
            with col1:
                # Capacity trend
                if 'capacity' in df.columns:
                    fig = create_battery_plot(df, "capacity")
                    if fig:
                        st.plotly_chart(fig, use_container_width=True)
                
                # Voltage trend
                if 'voltage' in df.columns:
                    fig = create_battery_plot(df, "voltage")
                    if fig:
                        st.plotly_chart(fig, use_container_width=True)
            
            with col2:
                # Multi-metric overview
                numeric_cols = df.select_dtypes(include=[np.number]).columns
                if len(numeric_cols) > 0:
                    # Show correlation heatmap if we have multiple numeric columns
                    if len(numeric_cols) > 1:
                        corr_matrix = df[numeric_cols].corr()
                        fig = px.imshow(corr_matrix, 
                                      title="Feature Correlations",
                                      color_continuous_scale='RdBu_r',
                                      aspect="auto")
                        st.plotly_chart(fig, use_container_width=True)
                    
                    # Show distribution of first numeric column
                    first_col = numeric_cols[0]
                    fig = px.histogram(df, x=first_col, 
                                     title=f"{first_col.title()} Distribution")
                    st.plotly_chart(fig, use_container_width=True)
        
        with tab2:
            col1, col2 = st.columns(2)
            
            with col1:
                # Health score gauge
                health_score = analysis.get('health_score', 0)
                fig = go.Figure(go.Indicator(
                    mode = "gauge+number",
                    value = health_score,
                    domain = {'x': [0, 1], 'y': [0, 1]},
                    title = {'text': "Battery Health Score"},
                    gauge = {
                        'axis': {'range': [None, 100]},
                        'bar': {'color': "darkblue"},
                        'steps': [
                            {'range': [0, 60], 'color': "lightcoral"},
                            {'range': [60, 80], 'color': "lightyellow"},
                            {'range': [80, 100], 'color': "lightgreen"}],
                    }
                ))
                fig.update_layout(height=300)
                st.plotly_chart(fig, use_container_width=True)
            
            with col2:
                # Degradation info
                degradation = analysis.get('degradation_analysis', {})
                if 'rate_per_cycle' in degradation:
                    st.metric("Degradation Rate", f"{degradation['rate_per_cycle']:.3f}%/cycle")
                if 'total_loss' in degradation:
                    st.metric("Total Capacity Loss", f"{degradation['total_loss']:.2f}%")
                
                # Anomalies
                anomalies = analysis.get('anomalies', [])
                st.metric("Anomalies Detected", len(anomalies))
        
        with tab3:
            # Performance metrics
            metrics = analysis.get('performance_metrics', {})
            if metrics:
                st.write("**Performance Metrics:**")
                for key, value in metrics.items():
                    if isinstance(value, list):
                        st.write(f"- {key.replace('_', ' ').title()}: {value[0]:.2f} to {value[1]:.2f}")
                    elif isinstance(value, float):
                        st.write(f"- {key.replace('_', ' ').title()}: {value:.2f}")
            
            # Recommendations
            recommendations = analysis.get('recommendations', [])
            if recommendations:
                st.write("**Recommendations:**")
                for rec in recommendations:
                    st.write(f"- {rec}")
                    
    except Exception as e:
        print(f"Dashboard creation error: {e}")
        # Fallback to simple display
        st = __import__('streamlit')
        st.error(f"Could not create dashboard: {str(e)}")