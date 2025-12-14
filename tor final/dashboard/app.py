"""
KANDARI - Investigator Dashboard
Professional Streamlit dashboard for TOR network investigation
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import requests
import time
from typing import Dict, Any, List
import os

# API Configuration
API_BASE_URL = "http://localhost:8000"


# Custom CSS for BLACK background theme with BRIGHT WHITE text
st.markdown("""
<style>
    /* PURE BLACK BACKGROUND for entire app */
    .stApp {
        background-color: #000000 !important;
    }
    
    /* Main content area - BLACK with WHITE TEXT */
    .main .block-container {
        background-color: #000000 !important;
        color: #ffffff;
    }
    
    /* Sidebar - BLACK */
    [data-testid="stSidebar"] {
        background-color: #000000 !important;
        border-right: 1px solid #60a5fa;
    }
    
    /* ALL TEXT - PURE WHITE for maximum visibility */
    p, span, div, label, .stMarkdown {
        color: #ffffff !important;
    }
    
    /* Headers - BRIGHT BLUE */
    .main-header {
        font-size: 2.5rem;
        font-weight: 700;
        color: #60a5fa;
        text-align: center;
        padding: 1rem 0;
        border-bottom: 3px solid #60a5fa;
        margin-bottom: 2rem;
        background: #000000;
    }
    
    h1, h2, h3, h4, h5, h6 {
        color: #60a5fa !important;
    }
    
    /* Metric cards - BRIGHT COLORS on BLACK */
    [data-testid="stMetricValue"] {
        color: #60a5fa !important;
        font-size: 2rem;
        font-weight: bold;
    }
    
    [data-testid="stMetricLabel"] {
        color: #e0e0e0 !important;
        font-size: 1rem;
    }
    
    /* Buttons - BRIGHT BLUE */
    .stButton>button {
        width: 100%;
        background-color: #60a5fa;
        color: #000000;
        font-weight: bold;
        border-radius: 5px;
        padding: 0.5rem 1rem;
        border: none;
    }
    
    .stButton>button:hover {
        background-color: #3b82f6;
        border: none;
    }
    
    /* Input fields - DARK with WHITE TEXT */
    .stTextInput>div>div>input,
    .stSelectbox>div>div>select,
    .stDateInput>div>div>input,
    .stTimeInput>div>div>input {
        background-color: #1a1a1a !important;
        color: #ffffff !important;
        border: 1px solid #60a5fa;
    }
    
    /* Tables - BLACK background with WHITE TEXT */
    .dataframe {
        background-color: #1a1a1a !important;
        color: #ffffff !important;
    }
    
    .dataframe th {
        background-color: #2d2d2d !important;
        color: #ffffff !important;
    }
    
    .dataframe td {
        color: #ffffff !important;
    }
    
    /* Success/Error messages - BRIGHT on BLACK */
    .stSuccess {
        background-color: #1a3d1a;
        color: #4ade80 !important;
    }
    
    .stError {
        background-color: #3d1a1a;
        color: #f87171 !important;
    }
    
    .stInfo {
        background-color: #1a2a3d;
        color: #60a5fa !important;
    }
    
    .stWarning {
        background-color: #3d2a1a;
        color: #fbbf24 !important;
    }
    
    /* Expander - BLACK with WHITE TEXT */
    .streamlit-expanderHeader {
        background-color: #1a1a1a !important;
        color: #ffffff !important;
    }
    
    /* Radio buttons and checkboxes - WHITE TEXT */
    .stRadio > label, .stCheckbox > label {
        color: #ffffff !important;
    }
    
    /* Caption text */
    .caption {
        color: #d0d0d0 !important;
    }
    
    /* Plotly charts - BLACK background */
    .js-plotly-plot {
        background-color: #000000 !important;
    }
</style>
""", unsafe_allow_html=True)

# Helper Functions
@st.cache_data(ttl=300)
def get_network_topology(limit=1000, role_filter=None):
    """Get live network topology from API."""
    try:
        payload = {"limit": limit}
        if role_filter and role_filter != "All":
            payload["role_filter"] = role_filter
        
        response = requests.post(
            f"{API_BASE_URL}/topology/live",
            json=payload,
            timeout=30
        )
        response.raise_for_status()
        return response.json()
    except Exception as e:
        st.error(f"Failed to fetch topology: {e}")
        return None


@st.cache_data(ttl=300)
def get_ml_scores(limit=1000):
    """Get ML anomaly scores from API."""
    try:
        response = requests.post(
            f"{API_BASE_URL}/ml/scores",
            json={"limit": limit},
            timeout=30
        )
        response.raise_for_status()
        return response.json()
    except Exception as e:
        st.error(f"Failed to fetch ML scores: {e}")
        return None


def run_trace_analysis(timestamp, exit_node, identifier_type="fingerprint"):
    """Run trace analysis via API."""
    try:
        payload = {
            "incident_timestamp": timestamp.isoformat(),
            "exit_node_identifier": exit_node,
            "identifier_type": identifier_type,
            "top_k": 20,
            "use_ml_scores": True
        }
        
        response = requests.post(
            f"{API_BASE_URL}/trace/run",
            json=payload,
            timeout=60
        )
        response.raise_for_status()
        return response.json()
    except Exception as e:
        st.error(f"Trace analysis failed: {e}")
        return None


@st.cache_data(ttl=300)
def get_network_statistics():
    """Get network statistics from API."""
    try:
        response = requests.get(
            f"{API_BASE_URL}/statistics/network",
            timeout=30
        )
        response.raise_for_status()
        return response.json()
    except Exception as e:
        st.error(f"Failed to fetch statistics: {e}")
        return None


# Main Dashboard
def main():
    # Header
    st.markdown('<h1 class="main-header">KANDARI - TOR Network Monitor & Trace</h1>', unsafe_allow_html=True)
    st.markdown("**Professional Investigation Tool for Law Enforcement**")
    
    # Sidebar
    with st.sidebar:
        # Logo
        logo_path = "assets/kandari_logo.png"
        if os.path.exists(logo_path):
            st.image(logo_path, use_column_width=True)
        else:
            st.markdown("### KANDARI")
            st.markdown("TOR Network Monitor")
        
        st.markdown("---")
        
        st.markdown("### Dashboard Controls")
        
        # Auto-refresh toggle
        auto_refresh = st.checkbox("Auto-refresh (30s)", value=False)
        
        # Refresh button
        if st.button("Refresh Now"):
            st.cache_data.clear()
            st.rerun()
        
        st.markdown("---")
        st.markdown("### View Options")
        
        view_mode = st.radio(
            "Select View",
            ["Overview", "Incident Investigation", "Network Analytics"],
            index=0
        )
        
        st.markdown("---")
        st.markdown("### System Status")
        
        # Check API health
        try:
            health = requests.get(f"{API_BASE_URL}/", timeout=5).json()
            if health.get('status') == 'healthy':
                st.success("API Online")
                st.info(f"Database: {'Connected' if health['services']['database'] else 'Disconnected'}")
                st.info(f"ML Model: {'Loaded' if health['services']['ml_model'] else 'Not Loaded'}")
            else:
                st.error("API Offline")
        except:
            st.error("API Unreachable")
        
        st.markdown("---")
        st.markdown("### Legal Notice")
        st.caption("This tool is for authorized law enforcement use only. All analysis is for network monitoring and does NOT deanonymize TOR users.")
    
    # Main content based on view mode
    if view_mode == "Overview":
        show_overview()
    elif view_mode == "Incident Investigation":
        show_incident_investigation()
    elif view_mode == "Network Analytics":
        show_network_analytics()
    
    # Auto-refresh logic
    if auto_refresh:
        time.sleep(30)
        st.rerun()


# Overview Page
def show_overview():
    st.markdown("## Network Overview")
    
    stats_data = get_network_statistics()
    
    if stats_data:
        stats = stats_data['statistics']
        
        # Key metrics
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Total Relays", f"{stats['total_relays']:,}")
        with col2:
            st.metric("Exit Nodes", f"{stats['exit_nodes']:,}")
        with col3:
            st.metric("Guard Nodes", f"{stats['guard_nodes']:,}")
        with col4:
            st.metric("Countries", stats['countries'])
        
        st.markdown("---")
        
        topology = get_network_topology(limit=1000)
        
        if topology and topology['nodes']:
            col1, col2 = st.columns([2, 1])
            
            with col1:
                st.markdown("### Global TOR Node Distribution")
                show_global_map(topology['nodes'])
            
            with col2:
                st.markdown("### Top Countries")
                show_country_distribution(stats['top_countries'])
        
        st.markdown("---")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("### Node Role Distribution")
            show_role_distribution(stats)
        
        with col2:
            st.markdown("### Total Bandwidth")
            bandwidth_gb = stats['total_bandwidth'] / (1024**3)
            st.metric("Network Capacity", f"{bandwidth_gb:.2f} GB/s")
            
            avg_uptime_days = stats['avg_uptime'] / (24 * 3600)
            st.metric("Average Uptime", f"{avg_uptime_days:.1f} days")


def show_global_map(nodes):
    """Display global map of TOR nodes."""
    df = pd.DataFrame(nodes)
    country_counts = df['country'].value_counts().reset_index()
    country_counts.columns = ['country', 'count']
    
    fig = go.Figure(data=go.Choropleth(
        locations=country_counts['country'],
        z=country_counts['count'],
        locationmode='ISO-3',
        colorscale='Blues',
        colorbar_title="Node Count",
        hovertemplate='<b>%{location}</b><br>Nodes: %{z}<extra></extra>'
    ))
    
    fig.update_layout(
        geo=dict(
            showframe=False,
            showcoastlines=True,
            projection_type='natural earth',
            bgcolor='#0e1117'
        ),
        paper_bgcolor='#0e1117',
        plot_bgcolor='#0e1117',
        height=400,
        margin=dict(l=0, r=0, t=0, b=0)
    )
    
    st.plotly_chart(fig, use_container_width=True)


def show_country_distribution(top_countries):
    """Show top countries bar chart."""
    df = pd.DataFrame(list(top_countries.items()), columns=['Country', 'Count'])
    df = df.sort_values('Count', ascending=True)
    
    fig = px.bar(
        df,
        x='Count',
        y='Country',
        orientation='h',
        color='Count',
        color_continuous_scale='Blues'
    )
    
    fig.update_layout(
        showlegend=False,
        height=300,
        margin=dict(l=0, r=0, t=0, b=0),
        paper_bgcolor='#0e1117',
        plot_bgcolor='#0e1117',
        font=dict(color='#fafafa')
    )
    
    st.plotly_chart(fig, use_container_width=True)


def show_role_distribution(stats):
    """Show node role distribution pie chart."""
    roles = {
        'Exit Nodes': stats['exit_nodes'],
        'Guard Nodes': stats['guard_nodes'],
        'Middle Nodes': stats['middle_nodes']
    }
    
    fig = px.pie(
        values=list(roles.values()),
        names=list(roles.keys()),
        color_discrete_sequence=px.colors.sequential.Blues_r
    )
    
    fig.update_layout(
        height=300,
        margin=dict(l=0, r=0, t=0, b=0),
        paper_bgcolor='#0e1117',
        font=dict(color='#fafafa')
    )
    
    st.plotly_chart(fig, use_container_width=True)


# Incident Investigation Page
def show_incident_investigation():
    st.markdown("## 🔍 Incident Investigation")
    st.markdown("Analyze TOR paths for incident investigation with advanced correlation")
    
    # Info box
    st.info("💡 **Tip:** Use IP address 192.168.0.0 for testing with sample data")
    
    with st.form("incident_form"):
        st.markdown("### 📋 Incident Details")
        
        col1, col2 = st.columns(2)
        
        with col1:
            incident_date = st.date_input(
                "Incident Date",
                value=datetime.now().date(),
                help="Select the date when the incident occurred"
            )
            incident_time = st.time_input(
                "Incident Time",
                value=datetime.now().time(),
                help="Select the time when the incident occurred"
            )
        
        with col2:
            identifier_type = st.selectbox(
                "Identifier Type",
                ["ip", "fingerprint", "nickname"],
                help="Type of identifier you're using"
            )
            exit_node = st.text_input(
                "Exit Node Identifier",
                placeholder="e.g., 192.168.0.0 or relay fingerprint",
                help="Enter the exit node IP, fingerprint, or nickname"
            )
        
        submit = st.form_submit_button("🔎 Run Trace Analysis", use_container_width=True)
    
    if submit:
        if not exit_node:
            st.error("❌ Please enter an exit node identifier")
        else:
            incident_timestamp = datetime.combine(incident_date, incident_time)
            
            with st.spinner("🔄 Analyzing TOR paths... This may take a moment."):
                result = run_trace_analysis(incident_timestamp, exit_node, identifier_type)
            
            if result and result.get('success'):
                st.success(f"✅ Analysis complete! Found {result['total_paths_analyzed']} possible paths")
                show_trace_results(result)
            elif result and result.get('error'):
                error_msg = result.get('error', 'Unknown error')
                
                # Enhanced error messages
                if 'No relay data available' in error_msg:
                    st.error("❌ No relay data available in database")
                    st.warning("⚠️ **Solution:** Run `python add_sample_data.py` to populate the database with 100 sample relays")
                    with st.expander("📖 How to fix this"):
                        st.code("python add_sample_data.py", language="bash")
                        st.markdown("This will add 100 sample TOR relays to your database for testing.")
                elif 'not found' in error_msg.lower():
                    st.error(f"❌ Exit node '{exit_node}' not found in database")
                    st.info("💡 Try using a sample IP like: 192.168.0.0")
                else:
                    st.error(f"❌ Analysis failed: {error_msg}")
            else:
                st.error("❌ Analysis failed: No response from server")
                st.warning("⚠️ Check if the API server is running on port 8000")


def show_trace_results(result):
    """Display trace analysis results."""
    st.markdown("---")
    st.markdown("### Analysis Results")
    
    col1, col2, col3, col4 = st.columns(4)
    
    pattern = result.get('pattern_analysis', {})
    
    with col1:
        st.metric("Total Paths", result['total_paths_analyzed'])
    with col2:
        st.metric("High Confidence", pattern.get('high_confidence_paths', 0))
    with col3:
        st.metric("Medium Confidence", pattern.get('medium_confidence_paths', 0))
    with col4:
        avg_conf = pattern.get('avg_confidence_score', 0)
        st.metric("Avg Confidence", f"{avg_conf:.3f}")
    
    st.markdown("---")
    st.markdown("### Top Probable Paths")
    
    for i, path in enumerate(result['top_paths'][:10], 1):
        confidence = path['confidence_score']
        
        if confidence > 0.7:
            confidence_label = "HIGH"
        elif confidence > 0.4:
            confidence_label = "MEDIUM"
        else:
            confidence_label = "LOW"
        
        with st.expander(f"Path #{i} - Confidence: {confidence:.4f} ({confidence_label})", expanded=(i <= 3)):
            col1, col2 = st.columns(2)
            
            with col1:
                st.markdown("**Guard Node**")
                guard = path['guard_node']
                st.write(f"- Nickname: {guard['nickname']}")
                if 'contact' in guard and guard['contact']:
                    st.write(f"- Owner: {guard['contact']}")
                st.write(f"- Country: {guard['country']}")
                st.write(f"- Bandwidth: {guard['bandwidth']:,} bytes/s")
                st.write(f"- Uptime: {guard['uptime'] / 3600:.1f} hours")
            
            with col2:
                st.markdown("**Middle Node**")
                middle = path['middle_node']
                st.write(f"- Nickname: {middle['nickname']}")
                if 'contact' in middle and middle['contact']:
                    st.write(f"- Owner: {middle['contact']}")
                st.write(f"- Country: {middle['country']}")
                st.write(f"- Bandwidth: {middle['bandwidth']:,} bytes/s")
                st.write(f"- Uptime: {middle['uptime'] / 3600:.1f} hours")
            
            st.markdown("**Score Breakdown:**")
            breakdown = path['score_breakdown']
            
            score_df = pd.DataFrame({
                'Factor': ['Stability', 'Bandwidth', 'Geography', 'Flags', 'ML Confidence', 'Selection'],
                'Score': [
                    breakdown['stability_score'],
                    breakdown['bandwidth_score'],
                    breakdown['geographic_diversity'],
                    breakdown['flag_quality'],
                    breakdown['ml_confidence'],
                    breakdown['selection_probability']
                ]
            })
            
            fig = px.bar(
                score_df,
                x='Score',
                y='Factor',
                orientation='h',
                color='Score',
                color_continuous_scale='RdYlGn',
                range_color=[0, 1]
            )
            fig.update_layout(
                height=250,
                margin=dict(l=0, r=0, t=0, b=0),
                paper_bgcolor='#0e1117',
                plot_bgcolor='#0e1117',
                font=dict(color='#fafafa')
            )
            st.plotly_chart(fig, use_container_width=True)


# Network Analytics Page
def show_network_analytics():
    st.markdown("## Network Analytics")
    st.markdown("Detailed network statistics and trends")
    
    topology = get_network_topology(limit=2000)
    
    if topology and topology['nodes']:
        df = pd.DataFrame(topology['nodes'])
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("### Bandwidth Distribution")
            show_bandwidth_distribution(df)
        
        with col2:
            st.markdown("### Uptime Distribution")
            show_uptime_distribution(df)
        
        st.markdown("---")
        st.markdown("### Geographic Analysis")
        show_geographic_analysis(df)
        
        st.markdown("---")
        st.markdown("### Node Details")
        show_node_table(df)


def show_bandwidth_distribution(df):
    """Show bandwidth distribution."""
    fig = px.histogram(
        df,
        x='bandwidth',
        nbins=50,
        color='role',
        labels={'bandwidth': 'Bandwidth (bytes/s)'}
    )
    
    fig.update_layout(
        height=300,
        margin=dict(l=0, r=0, t=0, b=0),
        paper_bgcolor='#0e1117',
        plot_bgcolor='#0e1117',
        font=dict(color='#fafafa')
    )
    
    st.plotly_chart(fig, use_container_width=True)


def show_uptime_distribution(df):
    """Show uptime distribution."""
    df['uptime_days'] = df['uptime'] / (24 * 3600)
    
    fig = px.histogram(
        df,
        x='uptime_days',
        nbins=50,
        labels={'uptime_days': 'Uptime (days)'}
    )
    
    fig.update_layout(
        height=300,
        margin=dict(l=0, r=0, t=0, b=0),
        paper_bgcolor='#0e1117',
        plot_bgcolor='#0e1117',
        font=dict(color='#fafafa')
    )
    
    st.plotly_chart(fig, use_container_width=True)


def show_geographic_analysis(df):
    """Show geographic analysis."""
    country_stats = df.groupby('country').agg({
        'bandwidth': 'sum',
        'fingerprint': 'count'
    }).reset_index()
    country_stats.columns = ['Country', 'Total Bandwidth', 'Node Count']
    country_stats = country_stats.sort_values('Node Count', ascending=False).head(15)
    
    fig = px.bar(
        country_stats,
        x='Country',
        y='Node Count',
        color='Total Bandwidth',
        color_continuous_scale='Blues'
    )
    
    fig.update_layout(
        height=400,
        margin=dict(l=0, r=0, t=20, b=0),
        paper_bgcolor='#0e1117',
        plot_bgcolor='#0e1117',
        font=dict(color='#fafafa')
    )
    
    st.plotly_chart(fig, use_container_width=True)


def show_node_table(df):
    """Show detailed node table."""
    display_df = df[['nickname', 'fingerprint', 'country', 'role', 'bandwidth', 'uptime']].copy()
    display_df['fingerprint'] = display_df['fingerprint'].str[:16] + '...'
    display_df['bandwidth'] = display_df['bandwidth'].apply(lambda x: f"{x:,}")
    display_df['uptime'] = display_df['uptime'].apply(lambda x: f"{x/3600:.1f}h")
    display_df.columns = ['Nickname', 'Fingerprint', 'Country', 'Role', 'Bandwidth', 'Uptime']
    
    st.dataframe(
        display_df.head(50),
        use_container_width=True,
        hide_index=True
    )


if __name__ == "__main__":
    main()
