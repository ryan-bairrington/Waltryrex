#!/usr/bin/env python
"""DataFlow Studio - Visual Streamlit Interface (Pandas Version)

A visual interface for DataFlow Engine using Pandas (no Polars needed!).

Run with:
    streamlit run app.py

Then open http://localhost:8501 in your browser
"""

import streamlit as st
import pandas as pd
from pandas_operations import load_data, save_data
import io
from datetime import datetime

# Configure Streamlit page
st.set_page_config(
    page_title="🐶 DataFlow Studio",
    page_icon="🐶",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        color: #1f77b4;
        margin-bottom: 1rem;
    }
    .step-container {
        background-color: #f0f2f6;
        padding: 1.5rem;
        border-radius: 0.5rem;
        margin: 1rem 0;
        border-left: 4px solid #1f77b4;
    }
    .result-container {
        background-color: #e8f4f8;
        padding: 1.5rem;
        border-radius: 0.5rem;
        margin: 1rem 0;
        border-left: 4px solid #00a86b;
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if "data" not in st.session_state:
    st.session_state.data = None

if "result" not in st.session_state:
    st.session_state.result = None


def render_header():
    """Render the main header."""
    col1, col2 = st.columns([3, 1])
    with col1:
        st.markdown("# 🐶 DataFlow Studio")
        st.markdown("*Visual interface for DataFlow Engine (Pandas-powered)*")
    with col2:
        st.info(
            "MVP v0.1\n\nFilter operations\n\nPandas version!",
            icon="ℹ️"
        )


def render_file_upload():
    """Render file upload section."""
    st.markdown("## 📤 Step 1: Upload Data")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        uploaded_file = st.file_uploader(
            "Choose a CSV or JSON file",
            type=["csv", "json"],
            help="Upload your data file (CSV or JSON format)"
        )
    
    if uploaded_file is not None:
        # Save uploaded file to temp location
        import tempfile
        import os
        
        # Create a temporary file
        temp_dir = tempfile.gettempdir()
        temp_path = os.path.join(temp_dir, uploaded_file.name)
        
        with open(temp_path, "wb") as f:
            f.write(uploaded_file.getbuffer())
        
        try:
            # Load data
            st.session_state.data = load_data(temp_path)
            
            with col2:
                st.success("✅ File loaded!")
            
            # Show data info
            st.markdown("### Data Overview")
            data_info = st.session_state.data.profile()
            
            col1, col2, col3, col4 = st.columns(4)
            with col1:
                st.metric("Rows", f"{data_info['rows']:,}")
            with col2:
                st.metric("Columns", data_info['columns'])
            with col3:
                st.metric("Memory", f"{data_info['memory_usage']:.2f} MB")
            with col4:
                nulls = sum(data_info['nulls_per_column'].values())
                st.metric("Null Values", nulls)
            
            # Show first few rows
            with st.expander("👀 Preview Data (first 10 rows)"):
                st.dataframe(st.session_state.data.df.head(10), use_container_width=True)
            
            # Show column info
            with st.expander("📋 Column Information"):
                col_info = pd.DataFrame({
                    "Column": data_info['column_names'],
                    "Type": [str(dt) for dt in data_info['data_types'].values()],
                    "Nulls": [data_info['nulls_per_column'][col] for col in data_info['column_names']]
                })
                st.dataframe(col_info, use_container_width=True)
            
            return True
        
        except Exception as e:
            st.error(f"❌ Error loading file: {str(e)}")
            return False
    
    return False


def render_filter_operation():
    """Render filter operation UI."""
    if st.session_state.data is None:
        return False
    
    st.markdown("## 🔍 Step 2: Add Filter Operation")
    
    with st.form("filter_form"):
        col1, col2, col3, col4 = st.columns([2, 1.5, 1.5, 1])
        
        with col1:
            column = st.selectbox(
                "Column to filter:",
                st.session_state.data.df.columns,
                help="Select the column you want to filter"
            )
        
        with col2:
            operator = st.selectbox(
                "Operator:",
                [">", "<", "==", "!=", ">=", "<="],
                help="Choose comparison operator"
            )
        
        with col3:
            value = st.text_input(
                "Value:",
                "100",
                help="Enter the comparison value"
            )
        
        with col4:
            st.markdown("<br>", unsafe_allow_html=True)
            apply_button = st.form_submit_button("✨ Apply Filter", use_container_width=True)
        
        if apply_button:
            try:
                # Build filter expression for Pandas
                try:
                    numeric_value = float(value)
                    filter_expr = f"`{column}` {operator} {numeric_value}"
                except ValueError:
                    # If not a number, treat as string
                    filter_expr = f'`{column}` {operator} "{value}"'
                
                # Apply filter
                st.session_state.result = st.session_state.data.filter(filter_expr)
                
                # Show success message
                st.success(
                    f"✅ Filter applied! {len(st.session_state.result.df):,} rows "
                    f"(was {len(st.session_state.data.df):,})"
                )
                
                return True
            
            except Exception as e:
                st.error(f"❌ Filter error: {str(e)}")
                return False
    
    return False


def render_results():
    """Render results section."""
    if st.session_state.result is None:
        return
    
    st.markdown("## 📊 Step 3: Results")
    
    # Show results table
    st.subheader("Filtered Data")
    st.dataframe(
        st.session_state.result.df,
        use_container_width=True,
        height=400
    )
    
    # Show statistics
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric(
            "Rows After Filter",
            f"{len(st.session_state.result.df):,}"
        )
    with col2:
        reduction = (
            (len(st.session_state.data.df) - len(st.session_state.result.df)) 
            / len(st.session_state.data.df) * 100
        )
        st.metric("Rows Filtered Out", f"{reduction:.1f}%")
    with col3:
        st.metric("Columns", len(st.session_state.result.df.columns))
    
    # Download options
    st.markdown("### 💾 Download Results")
    col1, col2, col3 = st.columns(3)
    
    with col1:
        # CSV download
        csv_buffer = io.StringIO()
        st.session_state.result.df.to_csv(csv_buffer, index=False)
        st.download_button(
            label="📥 CSV",
            data=csv_buffer.getvalue(),
            file_name="filtered_data.csv",
            mime="text/csv"
        )
    
    with col2:
        # JSON download
        json_buffer = io.StringIO()
        st.session_state.result.df.to_json(json_buffer, orient='records', indent=2)
        st.download_button(
            label="📥 JSON",
            data=json_buffer.getvalue(),
            file_name="filtered_data.json",
            mime="application/json"
        )
    
    with col3:
        st.info(
            "💡 Parquet & Excel export need additional packages.\n\nCSV works great!",
            icon="ℹ️"
        )


def render_sidebar():
    """Render sidebar with info and options."""
    with st.sidebar:
        st.markdown("## 📖 Info")
        st.markdown("""
        **DataFlow Studio MVP v0.1**
        **Pandas Edition!**
        
        A visual interface for DataFlow Engine.
        No Polars needed - uses Pandas!
        
        ### Current Features:
        - 📤 File upload (CSV, JSON)
        - 🔍 Filter by column
        - 💾 Download results
        - 📊 Data preview
        - 📈 Statistics
        
        ### Coming Soon:
        - ➕ More operations
        - 🔄 Multiple filters
        - 🎯 Aggregation
        - 🔀 Pivot tables
        """)
        
        st.markdown("---")
        st.markdown("## 🐶 DataFlow Engine")
        st.markdown("""
        Fast, lightweight data ETL tool.
        
        - Works with Pandas (always installed!)
        - Open source
        - No licensing costs
        - Made for data analysis
        """)
        
        st.markdown("---")
        st.markdown(
            "<div style='text-align: center; color: gray; font-size: 0.8rem;'>"
            f"Built with ❤️ by Rico 🐶<br>Pandas Edition<br>Last updated: {datetime.now().strftime('%Y-%m-%d %H:%M')}"
            "</div>",
            unsafe_allow_html=True
        )


def main():
    """Main app."""
    render_sidebar()
    render_header()
    
    st.markdown("---")
    
    # Step 1: Upload
    file_loaded = render_file_upload()
    
    st.markdown("---")
    
    # Step 2: Filter
    if file_loaded:
        render_filter_operation()
        st.markdown("---")
        
        # Step 3: Results
        render_results()
    
    # Footer
    st.markdown("---")
    st.markdown("""
    <div style='text-align: center; color: gray; font-size: 0.9rem;'>
    🐶 DataFlow Studio - Pandas Edition MVP v0.1 | 
    Built with Python & Streamlit
    </div>
    """, unsafe_allow_html=True)


if __name__ == "__main__":
    main()
