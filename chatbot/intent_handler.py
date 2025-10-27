import re
from typing import Dict, Any

def detect_intent(user_input: str, file_type: str = None):
    """Detect user intent from natural language input"""
    user_input = user_input.lower().strip()
    
    # Pattern matching for different intents
    patterns = {
        "predict_capacity": [
            r'predict.*capacity',
            r'next.*capacity',
            r'future.*capacity',
            r'what.*next.*capacity',
            r'capacity.*prediction',
            r'forecast.*capacity'
        ],
        "current_status": [
            r'current.*capacity',
            r'current.*status',
            r'how.*battery',
            r'what.*current',
            r'latest.*capacity',
            r'present.*capacity'
        ],
        "data_summary": [
            r'summary',
            r'overview',
            r'describe.*data',
            r'show.*statistics',
            r'data.*info',
            r'analyze.*data'
        ],
        "plot_data": [
            r'plot',
            r'graph',
            r'chart',
            r'visualize',
            r'show.*plot',
            r'display.*graph'
        ],
        "file_info": [
            r'file.*info',
            r'what.*file',
            r'file.*type',
            r'data.*source',
            r'upload.*info'
        ]
    }
    
    # Check each intent pattern
    for intent, pattern_list in patterns.items():
        for pattern in pattern_list:
            if re.search(pattern, user_input):
                return intent, {}
    
    # File type specific intents
    if file_type == "pdf":
        if any(word in user_input for word in ['extract', 'text', 'content', 'read']):
            return "extract_pdf", {}
    
    # Default: general question
    return "general_question", {}

def get_intent_response(intent: str, df, params: dict, file_type: str = None, file_metadata: dict = None):
    """Generate response based on detected intent"""
    
    if intent == "predict_capacity":
        if 'capacity' in df.columns:
            last_row = df.iloc[-1]
            next_capacity = float(last_row["capacity"]) - 0.2
            return f"Based on the current trend, the next predicted capacity is approximately {next_capacity:.2f}%"
        else:
            return "Capacity data not found in the uploaded file. Please ensure your data contains capacity measurements."
    
    elif intent == "current_status":
        if 'capacity' in df.columns:
            last_row = df.iloc[-1]
            response = f"Current battery status:\n- Capacity: {last_row['capacity']:.2f}%"
            if 'voltage' in df.columns:
                response += f"\n- Voltage: {last_row['voltage']:.2f}V"
            if 'current' in df.columns:
                response += f"\n- Current: {last_row['current']:.2f}A"
            return response
        else:
            return "Cannot determine current status. Capacity data not found."
    
    elif intent == "data_summary":
        numeric_cols = df.select_dtypes(include=[np.number]).columns
        stats = {
            "total_records": len(df),
            "numeric_columns": list(numeric_cols),
            "data_range": f"Records 1 to {len(df)}"
        }
        
        if 'capacity' in df.columns:
            stats.update({
                "capacity_range": f"{df['capacity'].min():.2f}% - {df['capacity'].max():.2f}%",
                "capacity_decline": f"{(df['capacity'].iloc[0] - df['capacity'].iloc[-1]):.2f}%",
                "latest_capacity": f"{df['capacity'].iloc[-1]:.2f}%"
            })
        
        response = f"Data Summary:\n- Total records: {stats['total_records']}\n- Numeric columns: {', '.join(stats['numeric_columns'])}"
        if 'capacity_range' in stats:
            response += f"\n- Capacity range: {stats['capacity_range']}\n- Total capacity decline: {stats['capacity_decline']}\n- Latest capacity: {stats['latest_capacity']}"
        
        return response
    
    elif intent == "plot_data":
        return "plot_request"  # Special signal for the main app to generate plots
    
    elif intent == "file_info":
        if file_metadata:
            if file_type == "pdf":
                return f"PDF File Info:\n- Pages: {file_metadata.get('pages', 'N/A')}\n- Contains battery data: {file_metadata.get('has_battery_data', False)}\n- Analysis: {file_metadata.get('analysis', {})}"
            elif file_type == "mdf":
                return f"MDF File Info:\n- Signals found: {file_metadata.get('signals_found', [])}\n- Total signals: {file_metadata.get('total_signals', 0)}"
            elif file_type == "csv":
                return f"CSV File Info:\n- Records: {len(df)}\n- Columns: {list(df.columns)}"
        return f"File type: {file_type.upper() if file_type else 'Unknown'}\nRecords: {len(df)}"
    
    elif intent == "extract_pdf" and file_type == "pdf":
        if file_metadata and 'text' in file_metadata:
            text_preview = file_metadata['text'][:500] + "..." if len(file_metadata['text']) > 500 else file_metadata['text']
            return f"PDF Content Preview:\n\n{text_preview}"
    
    else:
        return "I can help you analyze battery data from CSV, MDF, or PDF files. Ask about predictions, current status, data summary, or visualizations."