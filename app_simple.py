import streamlit as st

st.set_page_config(page_title="DataFlow Studio", page_icon="🐶")

st.title("🐶 DataFlow Studio")
st.write("If you see this, the app is working!")

# Test imports
try:
    import pandas as pd
    st.success("✅ Pandas loaded!")
except Exception as e:
    st.error(f"❌ Pandas error: {e}")

try:
    from pandas_operations import load_data
    st.success("✅ pandas_operations loaded!")
except Exception as e:
    st.error(f"❌ pandas_operations error: {e}")

st.write("---")
st.write("If both checks passed, the issue is in the render functions.")
st.write("If one failed, we found the problem!")
