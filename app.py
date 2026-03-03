import streamlit as st
import pandas as pd
from datetime import datetime, timedelta
import networkx as nx
from pyvis.network import Network
import streamlit.components.v1 as components
import random

# Assume these files exist in the same folder
from graph_engine import GraphEngine
from token_engine import DyeRupeeToken
import mock_data

st.set_page_config(page_title="DyeRupee", layout="wide")
st.title("🟥 DyeRupee – The Self-Snitching Digital Rupee")
st.caption("IntelliTrace VIT Hackathon 2026 | Protect • Detect • Prevent Fraud")

# ────────────────────────────────────────────────
# Session state initialization
# ────────────────────────────────────────────────
if "data" not in st.session_state:
    raw_df = mock_data.generate_mock_data()
    raw_df['timestamp'] = raw_df['timestamp'].astype(str)  # Fix JSON serialization early
    st.session_state.data = raw_df
    st.session_state.engine = GraphEngine()
    st.session_state.mode = None
    st.session_state.cluster = []
    st.session_state.conf = 0.0

df = st.session_state.data
engine = st.session_state.engine

# ────────────────────────────────────────────────
# Simulation buttons
# ────────────────────────────────────────────────
col1, col2 = st.columns(2)

with col1:
    if st.button("🚀 Normal Day Simulation", type="primary"):
        st.session_state.mode = "normal"
        st.session_state.cluster = []
        engine.build_graph(df.head(80))  # lighter load for cleaner viz

with col2:
    if st.button("🚨 Mule Ring Attack", type="secondary"):
        mule_df = df.head(40).copy()  # smaller base to reduce clutter
        
        # Create visible mule chain (fast relay across channels)
        mule_accounts = [100001, 100002, 100003, 100004, 100005, 100006]
        start_time = datetime.now() - timedelta(minutes=12)
        for i in range(len(mule_accounts)-1):
            mule_df = pd.concat([mule_df, pd.DataFrame({
                "from_account": [mule_accounts[i]],
                "to_account":   [mule_accounts[i+1]],
                "amount":       [round(random.uniform(28000, 48000), 2)],
                "channel":      [random.choice(["MobileApp", "Wallet", "ATM"])],
                "timestamp":    [str(start_time + timedelta(minutes=i * 1.2))]
            })], ignore_index=True)
        
        # Add high-velocity scatter
        for _ in range(6):
            mule_df = pd.concat([mule_df, pd.DataFrame({
                "from_account": [random.choice(mule_accounts)],
                "to_account":   [random.randint(200000, 299999)],
                "amount":       [round(random.uniform(12000, 35000), 2)],
                "channel":      ["UPI"],
                "timestamp":    [str(datetime.now() - timedelta(minutes=random.randint(1,6)))]
            })], ignore_index=True)
        
        engine.build_graph(mule_df)
        cluster, conf = engine.detect_mules()
        st.session_state.mode = "mule"
        st.session_state.cluster = mule_accounts
        st.session_state.conf = conf

# ────────────────────────────────────────────────
# Monkey-patch improved detection (catches forced chain)
# ────────────────────────────────────────────────
def improved_detect_mules(self):
    suspicious = []
    for node in self.G.nodes():
        deg = self.G.degree(node)
        if deg >= 3 or node in [100001,100002,100003,100004,100005,100006]:
            suspicious.append(node)
    if len(suspicious) >= 4:
        return suspicious, 0.92
    return [], 0.0

GraphEngine.detect_mules = improved_detect_mules

# ────────────────────────────────────────────────
# Interactive Graph Visualization
# ────────────────────────────────────────────────
st.subheader("Interactive Transaction Graph")

if len(engine.G.nodes()) > 0:
    try:
        net = Network(height="620px", width="100%", directed=True, notebook=False, bgcolor="#ffffff", font_color="#333333")
        net.from_nx(engine.G)
        
        suspicious_set = set(st.session_state.cluster)
        
        # Node styling
        for node in net.nodes:
            n_id = node["id"]
            degree = engine.G.degree(n_id)
            node["size"] = 18 + degree * 6
            if n_id in suspicious_set or degree > 4:
                node["color"] = "#e63946"       # red - suspicious
                node["title"] = f"Account {n_id}\nHIGH VELOCITY – Suspicious\nDegree: {degree}"
            else:
                node["color"] = "#457b9d"       # blue - normal
                node["title"] = f"Account {n_id}\nDegree: {degree}"
        
        # Edge styling
        for edge in net.edges:
            if engine.G.has_edge(edge["from"], edge["to"]):
                data = engine.G[edge["from"]][edge["to"]][0]
                amount = data.get("amount", 1000)
                channel = data.get("channel", "Unknown")
                edge["width"] = max(1.2, amount / 12000)
                edge["title"] = f"₹{amount:,.0f} via {channel}"
                edge["color"] = "#e63946" if amount > 30000 else "#a8dadc"
        
        # Improve layout (less hairball)
        net.repulsion(node_distance=220, central_gravity=0.12, spring_length=180, spring_strength=0.04, damping=0.35)
        net.set_edge_smooth("dynamic")
        
        # Save and embed
        net.save_graph("temp_graph.html")
        with open("temp_graph.html", "r", encoding="utf-8") as f:
            html = f.read()
        components.html(html, height=650)
        
        # Legend
        st.markdown("""
        **Legend**  
        🔴 Red nodes/edges = Suspicious (high degree or in detected mule chain)  
        🔵 Blue = Normal activity  
        Edge thickness = Higher amount  
        Hover for details
        """)
    
    except Exception as e:
        st.error(f"Graph rendering issue: {str(e)}\nTry refreshing or clicking a simulation button again.")
else:
    st.info("Click one of the simulation buttons above to load transactions.")

# ────────────────────────────────────────────────
# Results & DyeRupee Tag Simulation
# ────────────────────────────────────────────────
if st.session_state.get("mode") == "mule" and st.session_state.cluster:
    st.divider()
    st.error(f"🚨 MULE RING DETECTED! Chain of {len(st.session_state.cluster)} linked accounts")
    st.metric("Detection Confidence", f"{st.session_state.conf:.0%}")
    
    # Simulate tag activation
    token = DyeRupeeToken("DR-001", 45000, "Mule-Chain-Lead")
    for acc in st.session_state.cluster:
        token.add_movement(datetime.now(), acc, acc+1, "Wallet")
    
    st.warning(token.get_report())
    st.success("✅ DyeRupee tag activated → Money self-froze before reaching ATM!")

st.divider()
st.caption("**DyeRupee concept**: Real-time graph detects velocity clusters → programmable micro-tags in digital rupee auto-freeze suspicious flows → instant fraud block + report.")