
import streamlit as st
from PIL import Image

from auth import (
    is_authenticated,
    render_login,
    current_user,
    logout
)
from database import check_database_connection
# === Load Custom CSS ===
with open("styles/style.css") as f:
    st.markdown(
        f"<style>{f.read()}</style>",
        unsafe_allow_html=True
    )

# === Sidebar Branding ===
st.sidebar.title("📊 POSync")
st.sidebar.markdown("**Smart Reconciliation Dashboard**")
st.sidebar.divider()

# === Authentication Check ===
if not is_authenticated():
    render_login()
    st.stop()

# === Logged-in User Information ===
user = current_user()

display_name = user.get("full_name") or user.get("email")

st.sidebar.markdown(f"**Logged in as:** {display_name}")
st.sidebar.caption(f"Role: {user.get('role', '').title()}")
# === Supabase Database Connection Test ===
st.sidebar.divider()
st.sidebar.subheader("Database Status")

connected, message = check_database_connection()

if connected:
    st.sidebar.success(message)
else:
    st.sidebar.error("Database connection failed.")
    st.sidebar.caption(message)

# === Logout ===
if st.sidebar.button("Log out", use_container_width=True):
    logout()
    st.rerun()

st.sidebar.divider()
st.sidebar.markdown("Use the **sidebar** to navigate pages.")

# === Main Dashboard ===
st.markdown('<div class="page-container">', unsafe_allow_html=True)

# Hero Section
st.markdown("""
<div class="hero">
    <h1>Welcome to <span style="color:#f47b20;">POSync</span></h1>
    <p>Your unified dashboard for managing POS deposits, withdrawals, and reconciliation reports.</p>
</div>
""", unsafe_allow_html=True)

# Summary Cards
col1, col2, col3 = st.columns(3)

with col1:
    st.markdown(
        '<div class="card"><h3>Total Deposits</h3><p>₦0.00</p></div>',
        unsafe_allow_html=True
    )

with col2:
    st.markdown(
        '<div class="card"><h3>Total Withdrawals</h3><p>₦0.00</p></div>',
        unsafe_allow_html=True
    )

with col3:
    st.markdown(
        '<div class="card"><h3>Outstanding Transfers</h3><p>₦0.00</p></div>',
        unsafe_allow_html=True
    )

# Banner or Logo
st.image("assets/placeholder.jpeg", use_container_width=True)

st.markdown('</div>', unsafe_allow_html=True)
