import streamlit as st
import time
import json
import pandas as pd
from collections import deque
from AWSIoTPythonSDK.MQTTLib import AWSIoTMQTTClient

# ==========================================
# 1. CONFIGURATION
# ==========================================
st.set_page_config(page_title="StreamLine Dashboard", page_icon="🏥", layout="wide")

# ---> PASTE YOUR ENDPOINT HERE <---
ENDPOINT = "a1yjegjbg9s4n1-ats.iot.us-east-1.amazonaws.com" 
CLIENT_ID = "StreamLine_Clinician_Dashboard_UI"
TRIAGE_TOPIC = "health/triage"

PATH_TO_ROOT_CA = "AmazonRootCA1.pem"
PATH_TO_CERT = "certificate.pem.crt"
PATH_TO_PRIVATE_KEY = "private.pem.key"

# ==========================================
# 2. THREAD-SAFE STATE MANAGEMENT
# ==========================================
# @st.cache_resource keeps this variable alive in memory across UI refreshes
@st.cache_resource
def get_message_queue():
    # A deque with maxlen=50 automatically deletes the oldest alert when a 51st arrives
    return deque(maxlen=50)

alerts_queue = get_message_queue()

def on_triage_received(client, userdata, message):
    """Callback running in AWS Background Thread."""
    payload = json.loads(message.payload)
    # Thread-safe append (DO NOT use st.session_state here!)
    alerts_queue.appendleft(payload)

# ==========================================
# 3. MQTT INITIALIZATION (Run Once)
# ==========================================
@st.cache_resource
def init_mqtt():
    client = AWSIoTMQTTClient(CLIENT_ID)
    client.configureEndpoint(ENDPOINT, 8883)
    client.configureCredentials(PATH_TO_ROOT_CA, PATH_TO_PRIVATE_KEY, PATH_TO_CERT)
    client.configureMQTTOperationTimeout(10)
    
    client.connect()
    client.subscribe(TRIAGE_TOPIC, 1, on_triage_received)
    return client

# Try to connect
try:
    mqtt_client = init_mqtt()
    st.toast("✅ Connected to AWS Cloud Brain")
except Exception as e:
    st.error(f"Failed to connect to AWS: {e}")

# ==========================================
# 4. USER INTERFACE
# ==========================================
st.title("🏥 StreamLine Clinician Dashboard")
st.markdown("Real-time automated patient triaging based on high-frequency edge sensor data.")
st.markdown("---")

# Display the alerts
if len(alerts_queue) == 0:
    st.info("Waiting for incoming patient triage reports...")
else:
    # Convert deque to a normal list for display
    alerts_list = list(alerts_queue)
    latest = alerts_list[0]
    
    # Create visual columns for the latest alert
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric(label="Latest Patient ID", value=latest.get("patient_id", "PT-Unknown"))
    with col2:
        level = latest.get("triage_level", 5)
        color = "red" if level <= 2 else "orange" if level == 3 else "green"
        st.markdown(f"### Triage Level: :{color}[{level}]")
    with col3:
        st.metric(label="Status", value=latest.get("status", "UNKNOWN"))
    with col4:
        # CALCULATE LATENCY: Current Time - Original Edge Timestamp
        edge_time = latest.get("timestamp", time.time())
        latency_ms = (time.time() - edge_time) * 1000 # Convert to milliseconds
        st.metric(label="End-to-End Latency", value=f"{latency_ms:.0f} ms")
        
    st.warning(f"**Recommendation:** {latest.get('recommendation', 'N/A')}")
    st.markdown("---")
    
    # Display the full history of alerts in a table
    st.subheader("Triage History Log")
    df = pd.DataFrame(alerts_list)
    if 'timestamp' in df.columns:
        df['timestamp'] = pd.to_datetime(df['timestamp'], unit='s').dt.strftime('%H:%M:%S')
    st.dataframe(df, use_container_width=True)

# ==========================================
# 5. AUTO-REFRESH LOOP
# ==========================================
# Wait 1.5 seconds, then refresh the UI to check for new messages in the queue
time.sleep(1.5)
st.rerun()