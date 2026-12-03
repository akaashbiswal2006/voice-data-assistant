"""
Voice-Enabled Natural Language Data Assistant
Main Streamlit Application
Professional, Accessible, Multi-Generational UI
"""

import streamlit as st
import plotly.express as px
import pandas as pd
import json
import base64
from pathlib import Path
from datetime import datetime

# Import modules
from config.settings import *
from src.utils import load_data, get_data_info, load_sample_data, format_number, generate_color_palette
from src.voice_processor import get_voice_processor
from src.nlp_engine import get_nlp_engine, ParsedCommand, Intent
from src.data_analyzer import get_data_analyzer
from src.visualizer import (create_chart, CHART_CREATORS, create_bar_chart,
                            create_line_chart, create_pie_chart, create_scatter_chart)

# Page config - MUST BE FIRST
st.set_page_config(
    page_title=APP_TITLE,
    page_icon=APP_ICON,
    layout="wide",
    initial_sidebar_state="expanded",
    menu_items={
        'Get Help': 'https://github.com/yourusername/voice-data-assistant',
        'Report a bug': 'https://github.com/yourusername/voice-data-assistant/issues',
        'About': f'{APP_TITLE} v1.0 - Talk to your data naturally'
    }
)


# Load custom CSS
def load_css():
    css_path = Path(__file__).parent / "assets" / "styles.css"
    if css_path.exists():
        with open(css_path) as f:
            st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)
    else:
        # Inline critical CSS
        st.markdown("""
        <style>
        .stApp { font-family: 'Inter', sans-serif; }
        .app-header { background: linear-gradient(135deg, #2E86AB 0%, #A23B72 100%); color: white; padding: 2rem; border-radius: 12px; margin-bottom: 2rem; }
        .voice-button { width: 80px; height: 80px; border-radius: 50%; border: none; background: linear-gradient(135deg, #2E86AB 0%, #A23B72 100%); color: white; font-size: 1.5rem; cursor: pointer; }
        .voice-button.listening { animation: pulse 1.5s infinite; background: linear-gradient(135deg, #C73E1D 0%, #E53935 100%); }
        @keyframes pulse { 0% { box-shadow: 0 0 0 0 rgba(199,62,29,0.4); } 70% { box-shadow: 0 0 0 20px rgba(199,62,29,0); } 100% { box-shadow: 0 0 0 0 rgba(199,62,29,0); } }
        .chat-container { max-height: 400px; overflow-y: auto; padding: 1rem; background: white; border-radius: 12px; border: 1px solid #E0E0E0; }
        .chat-message { display: flex; gap: 0.75rem; animation: fadeIn 0.3s ease; }
        .chat-message .avatar { width: 40px; height: 40px; border-radius: 50%; display: flex; align-items: center; justify-content: center; font-size: 1.2rem; }
        .chat-message.assistant .avatar { background: linear-gradient(135deg, #2E86AB 0%, #A23B72 100%); color: white; }
        .chat-message.user .avatar { background: #F18F01; color: white; }
        .chat-message .content { max-width: 80%; padding: 0.75rem 1rem; border-radius: 8px; font-size: 1rem; line-height: 1.5; }
        .chat-message.assistant .content { background: #F0F4F8; color: #1A1A2E; }
        .chat-message.user .content { background: #2E86AB; color: white; }
        .metric-card { background: white; border-radius: 12px; padding: 1.5rem; box-shadow: 0 2px 8px rgba(0,0,0,0.08); border: 1px solid #E0E0E0; }
        .metric-card h3 { margin: 0 0 0.5rem; color: #4A4A6A; font-size: 0.9rem; font-weight: 500; text-transform: uppercase; }
        .metric-card .value { font-size: 2rem; font-weight: 700; color: #2E86AB; margin: 0; }
        @keyframes fadeIn { from { opacity: 0; transform: translateY(10px); } to { opacity: 1; transform: translateY(0); } }
        </style>
        """, unsafe_allow_html=True)


load_css()


# Initialize session state
def init_session_state():
    defaults = {
        'messages': [],
        'data_loaded': False,
        'current_df': None,
        'original_df': None,
        'voice_active': False,
        'listening': False,
        'last_command': "",
        'accessibility': {
            'large_font': False,
            'high_contrast': False,
            'voice_feedback': True,
            'reduced_motion': False
        },
        'chart_history': [],
        'export_ready': False,
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


init_session_state()

# Initialize components
voice_processor = get_voice_processor()
nlp_engine = get_nlp_engine()
data_analyzer = get_data_analyzer()

# Apply accessibility classes
accessibility_class = ""
if st.session_state.accessibility['large_font']:
    accessibility_class += " large-font"
if st.session_state.accessibility['high_contrast']:
    accessibility_class += " high-contrast"

st.markdown(f'<div class="stApp {accessibility_class}">', unsafe_allow_html=True)

# ============ HELPER FUNCTIONS ============

def process_command(text: str):
    """Process a natural language command"""
    # Add user message
    st.session_state.messages.append({
        'role': 'user',
        'content': text,
        'timestamp': datetime.now().isoformat()
    })

    # Parse with NLP
    parsed = nlp_engine.parse(text)

    # Execute with data analyzer
    result = data_analyzer.execute(parsed)

    # Build assistant response
    response_msg = {
        'role': 'assistant',
        'content': result.get('message', 'Done!'),
        'type': result.get('type', 'text'),
        'timestamp': datetime.now().isoformat()
    }

    # Add chart data if present
    if result.get('type') == 'chart':
        response_msg['chart_data'] = result.get('data', {})
        response_msg['chart_type'] = result.get('chart_type', 'bar')
        response_msg['title'] = result.get('data', {}).get('title', '')
        response_msg['x_label'] = result.get('data', {}).get('x_label', '')
        response_msg['y_label'] = result.get('data', {}).get('y_label', '')

    # Add table data if present
    elif result.get('type') == 'table':
        response_msg['table_data'] = result.get('data')

    # Add metric data if present
    elif result.get('type') == 'metric':
        response_msg['metric_data'] = result.get('data', {})

    # Add help data if present
    elif result.get('type') == 'help':
        response_msg['help_data'] = result.get('data', {})
        response_msg['content'] = "Here are the available commands:"

    # Add export info if present
    elif result.get('type') == 'export':
        response_msg['export_data'] = result.get('data', {})

    st.session_state.messages.append(response_msg)

    # Speak response if voice feedback enabled
    if st.session_state.accessibility['voice_feedback'] and voice_available:
        speak_text = result.get('message', '')
        if len(speak_text) > 200:
            speak_text = speak_text[:200] + "..."
        voice_processor.speak(speak_text)

    # Update current dataframe
    st.session_state.current_df = data_analyzer.get_current_data()


def generate_quick_chart(chart_type: str, params: dict):
    """Generate chart from quick builder"""
    try:
        df = st.session_state.current_df

        if chart_type == "Bar Chart":
            x, y = params['x_col'], params['y_col']
            agg = params['agg_func'].lower()
            if agg == 'mean':
                data = df.groupby(x)[y].mean().sort_values(ascending=False).head(20)
            elif agg == 'sum':
                data = df.groupby(x)[y].sum().sort_values(ascending=False).head(20)
            elif agg == 'count':
                data = df.groupby(x)[y].count().sort_values(ascending=False).head(20)
            elif agg == 'min':
                data = df.groupby(x)[y].min().sort_values(ascending=False).head(20)
            else:
                data = df.groupby(x)[y].max().sort_values(ascending=False).head(20)

            chart_data = {
                'x': data.index.tolist(),
                'y': data.values.tolist(),
                'title': f"{agg.capitalize()} of {y} by {x}",
                'x_label': x,
                'y_label': f"{agg.capitalize()} {y}"
            }
            fig = create_bar_chart(chart_data, **chart_data)

        elif chart_type == "Line Chart":
            x, y = params['x_col'], params['y_col']
            agg = params['agg_func'].lower()
            if agg == 'mean':
                data = df.groupby(x)[y].mean().sort_index()
            elif agg == 'sum':
                data = df.groupby(x)[y].sum().sort_index()
            else:
                data = df.groupby(x)[y].count().sort_index()

            chart_data = {
                'x': data.index.tolist(),
                'y': data.values.tolist(),
                'title': f"{agg.capitalize()} of {y} over {x}",
                'x_label': x,
                'y_label': f"{agg.capitalize()} {y}"
            }
            fig = create_line_chart(chart_data, **chart_data)

        elif chart_type == "Pie Chart":
            cat = params['pie_col']
            val = params['value_col']
            if val == "Count":
                counts = df[cat].value_counts().head(10)
            else:
                counts = df.groupby(cat)[val].sum().sort_values(ascending=False).head(10)

            chart_data = {
                'labels': counts.index.tolist(),
                'values': counts.values.tolist(),
                'title': f"Distribution of {cat}"
            }
            fig = create_pie_chart(chart_data, title=chart_data['title'])

        elif chart_type == "Scatter Plot":
            x, y = params['x_col'], params['y_col']
            color = params.get('color_col')

            if color and color != "None":
                # Color by category
                fig = px.scatter(df, x=x, y=y, color=color,
                                 title=f"{y} vs {x} by {color}",
                                 color_discrete_sequence=COLOR_PALETTE)
            else:
                chart_data = {
                    'x': df[x].tolist(),
                    'y': df[y].tolist(),
                    'title': f"{y} vs {x}",
                    'x_label': x,
                    'y_label': y
                }
                fig = create_scatter_chart(chart_data, **chart_data)

        elif chart_type == "Histogram":
            col = params['hist_col']
            b = params['bins']

            chart_data = {
                'x': [],
                'y': [],
                'title': f"Distribution of {col}",
                'x_label': col,
                'y_label': "Frequency"
            }
            # Use plotly directly for histogram
            fig = px.histogram(df, x=col, nbins=b,
                               title=f"Distribution of {col}",
                               color_discrete_sequence=[PRIMARY_COLOR])
            fig.update_layout(template="plotly_white", font=dict(family="Inter, sans-serif"))

        elif chart_type == "Box Plot":
            val = params['box_col']
            group = params.get('group_col')

            if group and group != "None":
                fig = px.box(df, x=group, y=val,
                             title=f"{val} by {group}",
                             color_discrete_sequence=COLOR_PALETTE)
            else:
                fig = px.box(df, y=val,
                             title=f"Distribution of {val}",
                             color_discrete_sequence=[PRIMARY_COLOR])
            fig.update_layout(template="plotly_white", font=dict(family="Inter, sans-serif"))

        st.session_state.current_chart = fig
        st.success("Chart generated!")
        st.rerun()

    except Exception as e:
        st.error(f"Chart error: {str(e)}")


def export_data(format: str):
    """Export current data"""
    df = st.session_state.current_df
    if df is None:
        st.error("No data to export")
        return

    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')

    if format == "CSV":
        data = df.to_csv(index=False)
        mime = "text/csv"
        ext = "csv"
    elif format == "Excel":
        import io
        buffer = io.BytesIO()
        df.to_excel(buffer, index=False, engine='openpyxl')
        data = buffer.getvalue()
        mime = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        ext = "xlsx"
    else:  # JSON
        data = df.to_json(orient='records', indent=2)
        mime = "application/json"
        ext = "json"

    st.download_button(
        f"Download {format}",
        data,
        f"data_export_{timestamp}.{ext}",
        mime,
        use_container_width=True
    )
    st.success(f"Ready to download as {format}!")

# ============ HEADER ============
st.markdown(f"""
<div class="app-header" role="banner">
    <h1>{APP_ICON} {APP_TITLE}</h1>
    <p>{APP_DESCRIPTION}</p>
</div>
""", unsafe_allow_html=True)

# ============ SIDEBAR ============
with st.sidebar:
    st.markdown('<div class="sidebar-content">', unsafe_allow_html=True)

    # Data Loading Section
    st.markdown('<div class="sidebar-section">', unsafe_allow_html=True)
    st.markdown("### 📁 Load Data")

    # File uploader
    uploaded_file = st.file_uploader(
        "Upload CSV, Excel, or JSON",
        type=['csv', 'xlsx', 'xls', 'json'],
        help="Maximum file size: 50MB",
        label_visibility="collapsed"
    )

    # Quick load buttons
    col1, col2 = st.columns(2)
    with col1:
        if st.button("📊 Sample Data", use_container_width=True, help="Load built-in sample dataset"):
            df = load_sample_data()
            result = data_analyzer.load_data(df)
            st.session_state.current_df = df
            st.session_state.original_df = df.copy()
            st.session_state.data_loaded = True
            nlp_engine.update_columns(list(df.columns))
            st.success(result['message'])
            st.rerun()

    with col2:
        if st.button("🔄 Reset", use_container_width=True, help="Clear current data"):
            st.session_state.current_df = None
            st.session_state.original_df = None
            st.session_state.data_loaded = False
            st.session_state.messages = []
            st.rerun()

    st.markdown('</div>', unsafe_allow_html=True)

    # Process uploaded file
    if uploaded_file:
        with st.spinner("Loading data..."):
            temp_path = Path("data") / uploaded_file.name
            temp_path.parent.mkdir(exist_ok=True)
            with open(temp_path, "wb") as f:
                f.write(uploaded_file.getbuffer())

            df = load_data(temp_path)
            if df is not None:
                result = data_analyzer.load_data(df)
                st.session_state.current_df = df
                st.session_state.original_df = df.copy()
                st.session_state.data_loaded = True
                nlp_engine.update_columns(list(df.columns))
                st.success(result['message'])
                st.rerun()

    # Data Info Section
    if st.session_state.data_loaded and st.session_state.current_df is not None:
        df = st.session_state.current_df
        info = get_data_info(df)

        st.markdown('<div class="sidebar-section">', unsafe_allow_html=True)
        st.markdown("### 📊 Dataset Info")

        col1, col2 = st.columns(2)
        with col1:
            st.metric("Rows", f"{info['rows']:,}")
            st.metric("Columns", info['columns'])
        with col2:
            st.metric("Numeric", len(info['numeric_columns']))
            st.metric("Categorical", len(info['categorical_columns']))

        with st.expander("📋 Column Details"):
            for col in df.columns:
                dtype = str(df[col].dtype)
                missing = df[col].isnull().sum()
                st.caption(f"**{col}** ({dtype}) - {missing} missing")

        st.markdown('</div>', unsafe_allow_html=True)

    # Voice Settings
    st.markdown('<div class="sidebar-section">', unsafe_allow_html=True)
    st.markdown("### 🎤 Voice Settings")

    voice_available = voice_processor.is_available()

    if voice_available:
        st.success("✅ Voice Ready")
        st.session_state.accessibility['voice_feedback'] = st.checkbox(
            "Voice Feedback",
            value=st.session_state.accessibility['voice_feedback'],
            help="Speak responses aloud"
        )
    else:
        st.warning("⚠️ Voice Unavailable")
        st.caption("Install: `pip install SpeechRecognition pyttsx3 pyaudio`")

    st.markdown('</div>', unsafe_allow_html=True)

    # Accessibility Settings
    st.markdown('<div class="sidebar-section">', unsafe_allow_html=True)
    st.markdown("### ♿ Accessibility")

    st.session_state.accessibility['large_font'] = st.checkbox(
        "🔍 Large Text",
        value=st.session_state.accessibility['large_font'],
        help="Increase font size for better readability"
    )

    st.session_state.accessibility['high_contrast'] = st.checkbox(
        "🌓 High Contrast",
        value=st.session_state.accessibility['high_contrast'],
        help="High contrast colors for visual accessibility"
    )

    st.session_state.accessibility['reduced_motion'] = st.checkbox(
        "🎞️ Reduce Motion",
        value=st.session_state.accessibility['reduced_motion'],
        help="Disable animations"
    )

    st.markdown('</div>', unsafe_allow_html=True)

    # Quick Commands Reference
    st.markdown('<div class="sidebar-section">', unsafe_allow_html=True)
    st.markdown("### 💡 Quick Commands")

    commands = [
        ("📂 Load Data", '"Load sample data"'),
        ("👀 View Data", '"Show me the data"'),
        ("🔢 Count Rows", '"How many rows?"'),
        ("📈 Average", '"Average of sales"'),
        ("📊 Sum", '"Total of revenue"'),
        ("🔍 Filter", '"Filter where sales > 1000"'),
        ("📊 Chart", '"Make a bar chart"'),
        ("🔄 Reset", '"Clear data"'),
        ("❓ Help", '"Help"'),
    ]

    for label, cmd in commands:
        st.caption(f"**{label}**: `{cmd}`")

    st.markdown('</div>', unsafe_allow_html=True)

# ============ MAIN CONTENT ============
if not st.session_state.data_loaded:
    # Welcome Screen
    st.markdown("""
    <div style="text-align: center; padding: 3rem;">
        <h2>Welcome to Voice Data Assistant</h2>
        <p style="font-size: 1.2rem; color: #666; max-width: 600px; margin: 0 auto 2rem;">
            Talk to your data naturally. Ask questions in plain English and get instant insights, 
            visualizations, and answers - no coding required.
        </p>
    </div>
    """, unsafe_allow_html=True)

    # Feature cards
    col1, col2, col3 = st.columns(3)

    features = [
        ("🎤", "Voice Control", "Speak naturally to query your data. No typing needed."),
        ("📊", "Smart Visualizations", "Auto-generates charts: bar, line, pie, scatter, histogram."),
        ("🧠", "Natural Language", "Understands plain English: 'average of sales by region'"),
        ("♿", "Accessible Design", "High contrast, large text, voice feedback for all users."),
        ("📁", "Multiple Formats", "Supports CSV, Excel, JSON, and databases."),
        ("🔒", "Privacy First", "All processing happens locally. Your data never leaves."),
    ]

    for i, (icon, title, desc) in enumerate(features):
        with [col1, col2, col3][i % 3]:
            st.markdown(f"""
            <div class="metric-card" style="text-align: center; height: 160px; display: flex; flex-direction: column; justify-content: center;">
                <div style="font-size: 2.5rem;">{icon}</div>
                <h4 style="margin: 0.5rem 0;">{title}</h4>
                <p style="margin: 0; color: #666; font-size: 0.9rem;">{desc}</p>
            </div>
            """, unsafe_allow_html=True)

    st.stop()

# Data is loaded - show main interface
df = st.session_state.current_df

# Tabs for different views
tab1, tab2, tab3, tab4 = st.tabs(["💬 Chat", "📊 Data View", "📈 Visualizations", "⚙️ Settings"])

# ============ TAB 1: CHAT INTERFACE ============
with tab1:
    # Voice Input Section
    st.markdown("### 🎤 Voice Command")

    voice_col1, voice_col2, voice_col3 = st.columns([1, 3, 1])

    with voice_col2:
        # Big voice button
        voice_button_key = "voice_btn"

        if st.session_state.listening:
            btn_label = "🔴 Listening..."
            btn_class = "voice-button listening"
            btn_disabled = True
        else:
            btn_label = "🎤 Tap to Speak"
            btn_class = "voice-button"
            btn_disabled = not voice_available

        # Use a styled button
        voice_clicked = st.button(
            btn_label,
            key=voice_button_key,
            use_container_width=True,
            disabled=btn_disabled,
            help="Click and speak your command" if voice_available else "Voice not available - check microphone permissions"
        )

        if voice_clicked and voice_available:
            st.session_state.listening = True
            st.rerun()

        # Process voice if listening
        if st.session_state.listening:
            with st.spinner("🎧 Listening... Speak now"):
                text = voice_processor.listen_once(timeout=5, phrase_limit=10)

            st.session_state.listening = False

            if text:
                st.session_state.last_command = text
                st.success(f"Heard: \"{text}\"")
                # Process command

                process_command(text)
                st.rerun()
            else:
                st.warning("Didn't catch that. Try again or type below.")
                st.rerun()

    st.markdown("---")

    # Text Input
    st.markdown("### ⌨️ Or Type Your Command")

    # Command input with enter to submit
    with st.form("command_form", clear_on_submit=True):
        col1, col2 = st.columns([5, 1])
        with col1:
            user_input = st.text_input(
                "Command",
                placeholder="e.g., \"Show me average sales by region\" or \"Make a bar chart of products\"",
                label_visibility="collapsed",
                key="text_input"
            )
        with col2:
            submitted = st.form_submit_button("Send", use_container_width=True, type="primary")

        if submitted and user_input:
            process_command(user_input)
            st.rerun()

    # Chat History
    st.markdown("### 💬 Conversation")

    if st.session_state.messages:
        st.markdown('<div class="chat-container" role="log" aria-live="polite">', unsafe_allow_html=True)

        for msg in st.session_state.messages:
            role = msg['role']
            content = msg['content']
            msg_type = msg.get('type', 'text')

            if role == 'user':
                st.markdown(f"""
                <div class="chat-message user">
                    <div class="avatar">👤</div>
                    <div class="content">{content}</div>
                </div>
                """, unsafe_allow_html=True)
            else:
                st.markdown(f"""
                <div class="chat-message assistant">
                    <div class="avatar">🤖</div>
                    <div class="content">{content}</div>
                </div>
                """, unsafe_allow_html=True)

                # Show chart if present
                if msg_type == 'chart' and 'chart_data' in msg:
                    chart_fig = create_chart(msg['chart_type'], msg['chart_data'],
                                             title=msg.get('title', ''),
                                             x_label=msg.get('x_label', ''),
                                             y_label=msg.get('y_label', ''))
                    st.plotly_chart(chart_fig, use_container_width=True, key=f"chat_chart_{msg.get('timestamp', '')}")

                # Show table if present
                if msg_type == 'table' and 'table_data' in msg:
                    st.dataframe(msg['table_data'], use_container_width=True, hide_index=True)

                # Show metric if present
                if msg_type == 'metric' and 'metric_data' in msg:
                    mdata = msg['metric_data']
                    if 'average' in mdata:
                        st.metric(f"Average of {mdata['column']}", format_number(mdata['average']))
                    elif 'sum' in mdata:
                        st.metric(f"Sum of {mdata['column']}", format_number(mdata['sum']))
                    elif 'min' in mdata:
                        st.metric(f"Min of {mdata['column']}", format_number(mdata['min']))
                    elif 'max' in mdata:
                        st.metric(f"Max of {mdata['column']}", format_number(mdata['max']))
                    elif 'count' in mdata:
                        st.metric("Row Count", f"{mdata['count']:,}")

        st.markdown('</div>', unsafe_allow_html=True)
    else:
        st.info("👋 Start by asking a question! Try: \"Show me the data\" or \"How many rows?\"")

    # Clear chat button
    if st.session_state.messages:
        if st.button("🗑️ Clear Conversation", use_container_width=True):
            st.session_state.messages = []
            st.rerun()

# ============ TAB 2: DATA VIEW ============
with tab2:
    st.markdown("### 📊 Data Explorer")

    # Data metrics row
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Total Rows", f"{len(df):,}")
    with col2:
        st.metric("Columns", len(df.columns))
    with col3:
        st.metric("Missing Values", f"{df.isnull().sum().sum():,}")
    with col4:
        st.metric("Memory", f"{df.memory_usage(deep=True).sum() / 1024 / 1024:.1f} MB")

    # Data table with pagination
    st.markdown("#### Data Preview")

    col1, col2, col3 = st.columns([2, 1, 1])
    with col1:
        n_rows = st.selectbox("Rows to show", [10, 25, 50, 100, "All"], index=0)
    with col2:
        show_cols = st.multiselect("Columns", df.columns.tolist(), default=df.columns.tolist()[:10])
    with col3:
        if st.button("📥 Download Current View"):
            csv = df[show_cols].to_csv(index=False)
            st.download_button(
                "Download CSV",
                csv,
                f"data_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                "text/csv",
                use_container_width=True
            )

    # Display table
    display_df = df[show_cols] if show_cols else df
    if n_rows != "All":
        display_df = display_df.head(n_rows)

    st.dataframe(
        display_df,
        use_container_width=True,
        hide_index=True,
        height=500
    )

    # Column statistics
    with st.expander("📈 Column Statistics"):
        numeric_df = df.select_dtypes(include=['number'])
        if len(numeric_df.columns) > 0:
            st.dataframe(numeric_df.describe().T, use_container_width=True)
        else:
            st.info("No numeric columns for statistics")

# ============ TAB 3: VISUALIZATIONS ============
with tab3:
    st.markdown("### 📈 Quick Visualizations")

    numeric_cols = df.select_dtypes(include=['number']).columns.tolist()
    cat_cols = df.select_dtypes(include=['object']).columns.tolist()
    all_cols = df.columns.tolist()

    if not numeric_cols and not cat_cols:
        st.warning("No suitable columns for visualization")
    else:
        viz_col1, viz_col2 = st.columns([1, 3])

        with viz_col1:
            st.markdown("#### Chart Builder")

            chart_type = st.selectbox(
                "Chart Type",
                ["Bar Chart", "Line Chart", "Pie Chart", "Scatter Plot", "Histogram", "Box Plot"],
                help="Choose visualization type"
            )

            if chart_type in ["Bar Chart", "Line Chart"]:
                x_col = st.selectbox("X Axis (Category)", cat_cols + numeric_cols,
                                     index=0 if cat_cols else 0)
                y_col = st.selectbox("Y Axis (Value)", numeric_cols,
                                     index=0 if numeric_cols else 0)
                agg_func = st.selectbox("Aggregation", ["Mean", "Sum", "Count", "Min", "Max"])

            elif chart_type == "Pie Chart":
                pie_col = st.selectbox("Category", cat_cols, index=0 if cat_cols else 0)
                value_col = st.selectbox("Values (optional)", ["Count"] + numeric_cols)

            elif chart_type == "Scatter Plot":
                x_col = st.selectbox("X Axis", numeric_cols, index=0)
                y_col = st.selectbox("Y Axis", numeric_cols, index=1 if len(numeric_cols) > 1 else 0)
                color_col = st.selectbox("Color By (optional)", ["None"] + cat_cols)

            elif chart_type == "Histogram":
                hist_col = st.selectbox("Column", numeric_cols, index=0)
                bins = st.slider("Bins", 5, 50, 20)

            elif chart_type == "Box Plot":
                box_col = st.selectbox("Value Column", numeric_cols, index=0)
                group_col = st.selectbox("Group By (optional)", ["None"] + cat_cols)

            if st.button("🎨 Generate Chart", use_container_width=True, type="primary"):
                generate_quick_chart(chart_type, locals())

        with viz_col2:
            st.markdown("#### Chart Preview")
            if 'current_chart' in st.session_state:
                st.plotly_chart(st.session_state.current_chart, use_container_width=True)
            else:
                st.info("Configure chart options and click Generate Chart")

# ============ TAB 4: SETTINGS ============
with tab4:
    st.markdown("### ⚙️ Application Settings")

    # Export Section
    st.markdown("#### 📤 Export Data")
    col1, col2 = st.columns(2)
    with col1:
        export_format = st.selectbox("Format", ["CSV", "Excel", "JSON"])
    with col2:
        if st.button("Export Current Data", use_container_width=True):
            export_data(export_format)

    # About Section
    st.markdown("---")
    st.markdown("#### ℹ️ About")
    st.markdown(f"""
    **{APP_TITLE} v1.0**

    A voice-enabled natural language data assistant that makes data analysis accessible to everyone.

    **Features:**
    - 🎤 Voice commands with speech recognition
    - 🗣️ Text-to-speech responses
    - 📊 Auto-generated visualizations
    - 🧠 Natural language query processing
    - ♿ Accessibility-first design
    - 🔒 Local processing (privacy)

    **Tech Stack:**
    - Streamlit for UI
    - Pandas for data processing
    - Plotly for interactive charts
    - SpeechRecognition & pyttsx3 for voice

    **Accessibility:**
    - WCAG 2.1 AA compliant colors
    - Screen reader compatible
    - Keyboard navigable
    - High contrast mode
    - Large text option
    - Reduced motion support
    """)



