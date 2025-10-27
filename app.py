import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from utils.file_processor import process_csv, process_mdf, process_pdf, create_demo_battery_data, create_battery_plot
from analytics.battery_analyzer import BatteryAnalyzer
from services.llm_service import LLMService

# Page configuration
st.set_page_config(
    page_title="Battery AI Analyst",
    page_icon="🔋",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        text-align: center;
        margin-bottom: 1rem;
        font-weight: bold;
    }
    .metric-card {
        background: white;
        padding: 1rem;
        border-radius: 10px;
        border-left: 4px solid #667eea;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        margin: 0.5rem 0;
    }
</style>
""", unsafe_allow_html=True)

# Initialize services
@st.cache_resource
def init_services():
    return {
        'llm': LLMService(),
        'analyzer': BatteryAnalyzer()
    }

services = init_services()

# Initialize session state
if 'messages' not in st.session_state:
    st.session_state.messages = []
if 'df' not in st.session_state:
    st.session_state.df = None
if 'analysis' not in st.session_state:
    st.session_state.analysis = None
if 'current_file_type' not in st.session_state:
    st.session_state.current_file_type = None
if 'file_metadata' not in st.session_state:
    st.session_state.file_metadata = None

# Main app
st.markdown('<div class="main-header">🔋 Akkubot </div>', unsafe_allow_html=True)
st.markdown("""
<div style='text-align: center; color: #666; margin-bottom: 2rem;'>
    Advanced battery data analysis with AI-powered insights | Supports CSV, MDF, PDF files
</div>
""", unsafe_allow_html=True)

# Sidebar
with st.sidebar:
    st.header("⚙️ Configuration")
    
    # LLM Model Selection
    available_models = services['llm'].get_available_models()
    selected_model = st.selectbox(
        "AI Model",
        available_models,
        help="Select the AI model for analysis"
    )
    
    st.header("📁 Data Upload")
    
    file_type = st.radio(
        "File Type:",
        ["CSV", "MDF", "PDF"],
        horizontal=True
    )
    
    uploaded_file = st.file_uploader(
        f"Upload {file_type} file",
        type=["csv", "mf4", "pdf"],
        help="Upload your battery test data or reports"
    )
    
    if uploaded_file:
        with st.spinner("🔄 Processing file..."):
            try:
                if file_type == "CSV":
                    df = process_csv(uploaded_file)
                    metadata = {"type": "csv", "columns": list(df.columns)}
                elif file_type == "MDF":
                    df, metadata = process_mdf(uploaded_file)
                elif file_type == "PDF":
                    metadata = process_pdf(uploaded_file)
                    df = pd.DataFrame()  # PDFs don't have structured data
                
                st.session_state.df = df
                st.session_state.current_file_type = file_type.lower()
                st.session_state.file_metadata = metadata
                
                # Perform analysis
                if not df.empty:
                    st.session_state.analysis = services['analyzer'].comprehensive_analysis(df)
                
                st.success("✅ File processed successfully!")
                
            except Exception as e:
                st.error(f"Error processing file: {str(e)}")
    
    if st.button("🎮 Load Demo Data", use_container_width=True):
        st.session_state.df = create_demo_battery_data()
        st.session_state.current_file_type = "csv"
        st.session_state.file_metadata = {"type": "demo", "columns": list(st.session_state.df.columns)}
        st.session_state.analysis = services['analyzer'].comprehensive_analysis(st.session_state.df)
        st.success("✅ Demo data loaded!")
    
    st.markdown("---")
    
    # Quick actions
    st.header("🚀 Quick Actions")
    col1, col2 = st.columns(2)
    
    with col1:
        if st.button("📊 Show Viz", use_container_width=True):
            st.rerun()
    
    with col2:
        if st.button("🗑️ Clear Chat", use_container_width=True):
            st.session_state.messages = []
            st.rerun()

# Main content area
if st.session_state.df is not None and not st.session_state.df.empty:
    # Quick overview metrics
    st.subheader("📈 Quick Overview")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        if st.session_state.analysis:
            health_score = st.session_state.analysis['health_score']
            if health_score >= 80:
                st.metric("🏥 Health Score", f"{health_score:.1f}/100", "Good", delta_color="normal")
            elif health_score >= 60:
                st.metric("🏥 Health Score", f"{health_score:.1f}/100", "Fair", delta_color="off")
            else:
                st.metric("🏥 Health Score", f"{health_score:.1f}/100", "Poor", delta_color="inverse")
    
    with col2:
        if 'capacity' in st.session_state.df.columns:
            current_cap = st.session_state.df['capacity'].iloc[-1]
            initial_cap = st.session_state.df['capacity'].iloc[0]
            loss = initial_cap - current_cap
            st.metric("🔋 Current Capacity", f"{current_cap:.1f}%", f"-{loss:.1f}%")
    
    with col3:
        if st.session_state.analysis:
            deg_rate = st.session_state.analysis['degradation_analysis'].get('rate_per_cycle', 0)
            st.metric("📉 Degradation Rate", f"{deg_rate:.3f}%/cycle")
    
    with col4:
        st.metric("📊 Data Points", len(st.session_state.df))

# Data Preview and Visualizations
if st.session_state.df is not None and not st.session_state.df.empty:
    st.subheader("📊 Data Visualization")
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Data preview
        with st.expander("📋 Data Preview", expanded=True):
            st.dataframe(st.session_state.df.head(10), use_container_width=True)
            
            # Basic statistics
            numeric_cols = st.session_state.df.select_dtypes(include=[np.number]).columns
            if len(numeric_cols) > 0:
                st.write("**Basic Statistics:**")
                st.dataframe(st.session_state.df[numeric_cols].describe(), use_container_width=True)
    
    with col2:
        # Capacity plot
        if 'capacity' in st.session_state.df.columns:
            fig = create_battery_plot(st.session_state.df, "capacity")
            if fig:
                st.plotly_chart(fig, use_container_width=True)
        
        # Additional plots
        if st.session_state.df.select_dtypes(include=[np.number]).shape[1] > 1:
            with st.expander("📈 Additional Plots"):
                numeric_cols = st.session_state.df.select_dtypes(include=[np.number]).columns
                for col in numeric_cols[:3]:  # Show first 3 numeric columns
                    if col != 'capacity':
                        fig = px.line(st.session_state.df, y=col, title=f"{col.title()} Trend")
                        st.plotly_chart(fig, use_container_width=True)

# Analysis Dashboard
if st.session_state.analysis:
    st.subheader("🔍 Detailed Analysis")
    
    # Create tabs for different analysis sections
    tab1, tab2, tab3, tab4 = st.tabs(["📋 Summary", "📉 Degradation", "🔮 Predictions", "💡 Recommendations"])
    
    with tab1:
        # Health and performance summary
        col1, col2 = st.columns(2)
        
        with col1:
            st.write("**Performance Metrics:**")
            metrics = st.session_state.analysis.get('performance_metrics', {})
            for key, value in metrics.items():
                if isinstance(value, list):
                    st.write(f"{key.replace('_', ' ').title()}: {value[0]:.2f} - {value[1]:.2f}")
                elif isinstance(value, float):
                    st.write(f"{key.replace('_', ' ').title()}: {value:.2f}")
        
        with col2:
            st.write("**Degradation Analysis:**")
            degradation = st.session_state.analysis.get('degradation_analysis', {})
            if 'total_loss' in degradation:
                st.write(f"Total Capacity Loss: {degradation['total_loss']:.2f}%")
            if 'loss_percentage' in degradation:
                st.write(f"Loss Percentage: {degradation['loss_percentage']:.2f}%")
            if 'trend' in degradation:
                st.write(f"Trend: {degradation['trend'].replace('_', ' ').title()}")
    
    with tab2:
        # Degradation analysis
        if 'capacity' in st.session_state.df.columns:
            # Create degradation plot
            df = st.session_state.df
            degradation = st.session_state.analysis['degradation_analysis']
            
            fig = go.Figure()
            
            # Capacity line
            x_axis = df['cycle'] if 'cycle' in df.columns else df.index
            fig.add_trace(go.Scatter(
                x=x_axis, y=df['capacity'],
                mode='lines+markers',
                name='Capacity',
                line=dict(color='red', width=3)
            ))
            
            # Add trend line if available
            deg_rate = degradation.get('rate_per_cycle', 0)
            if deg_rate > 0:
                fig.add_annotation(
                    x=0.5, y=0.9,
                    xref="paper", yref="paper",
                    text=f"Degradation Rate: {deg_rate:.3f}%/cycle",
                    showarrow=False,
                    bgcolor="white",
                    bordercolor="black",
                    borderwidth=1
                )
            
            fig.update_layout(
                title="Capacity Degradation Analysis",
                xaxis_title="Cycle Number",
                yaxis_title="Capacity (%)",
                height=400
            )
            
            st.plotly_chart(fig, use_container_width=True)
    
    with tab3:
        # Predictive insights
        insights = st.session_state.analysis.get('predictive_insights', {})
        if 'future_capacity' in insights:
            st.write("**Future Capacity Predictions:**")
            future_caps = insights['future_capacity']
            for i, cap in enumerate(future_caps, 1):
                st.write(f"Cycle {i}: {cap:.2f}%")
        
        if 'confidence' in insights:
            st.write(f"**Prediction Confidence:** {insights['confidence']}")
    
    with tab4:
        # Recommendations
        recommendations = st.session_state.analysis.get('recommendations', [])
        if recommendations:
            st.write("**Actionable Recommendations:**")
            for i, rec in enumerate(recommendations, 1):
                st.write(f"{i}. {rec}")
        else:
            st.info("No specific recommendations available. Battery appears to be operating normally.")

# Chat Interface
st.markdown("---")
st.subheader("💬 QUICK ASK")

# Display chat history
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.write(message["content"])

# Smart question suggestions
st.write("**🤔 Try asking:**")
suggestions = [
    "What's the battery health status?",
    "Show me capacity trends", 
    "Predict future capacity",
    "Detect any anomalies",
    "Maintenance recommendations",
    "Degradation analysis"
]

cols = st.columns(3)
for i, suggestion in enumerate(suggestions):
    with cols[i % 3]:
        if st.button(suggestion, use_container_width=True, key=f"sugg_{i}"):
            st.session_state.messages.append({"role": "user", "content": suggestion})
            
            # Prepare context
            context = {
                'df_description': f"Battery data with {len(st.session_state.df)} cycles" if st.session_state.df is not None else "No data",
                'analysis': st.session_state.analysis,
                'file_type': st.session_state.current_file_type
            }
            
            # Get AI response
            response_data = services['llm'].generate_response(suggestion, context, selected_model)
            
            st.session_state.messages.append({
                "role": "assistant", 
                "content": response_data["response"]
            })
            
            st.rerun()

# Chat input
user_input = st.chat_input("Ask me anything about your battery data...")

if user_input:
    # Add user message
    st.session_state.messages.append({"role": "user", "content": user_input})
    
    # Prepare context
    context = {
        'df_description': f"Battery data with {len(st.session_state.df)} cycles, columns: {list(st.session_state.df.columns)}" if st.session_state.df is not None else "No data available",
        'analysis': st.session_state.analysis,
        'file_type': st.session_state.current_file_type
    }
    
    # Get AI response
    response_data = services['llm'].generate_response(user_input, context, selected_model)
    
    # Display response
    st.session_state.messages.append({"role": "assistant", "content": response_data["response"]})
    
    # Show suggestions if any
    if response_data.get("suggestions"):
        st.session_state.messages.append({
            "role": "assistant",
            "content": "💡 **Suggestions:**\n" + "\n".join([f"• {s}" for s in response_data["suggestions"]])
        })
    
    st.rerun()

# Footer
st.markdown("---")
st.markdown(
    """
    <div style='text-align: center; color: #666; padding: 1rem;'>
        🔋 <b>CHATBOT BATTERIETEST</b> | 
        CSV • MDF • PDF Support | 
        Interactive Visualizations | 
        AI-Powered Insights
    </div>
    """, 
    unsafe_allow_html=True
)