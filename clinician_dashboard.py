import time
import json
from AWSIoTPythonSDK.MQTTLib import AWSIoTMQTTClient

# ==========================================
# 1. CONFIGURATION
# ==========================================
# Use the same AWS IoT Endpoint from your partner's code
ENDPOINT = "a1yjegjbg9s4n1-ats.iot.us-east-1.amazonaws.com"
CLIENT_ID = "StreamLine_Clinician_Dashboard"

# Topic to listen to (published by cloud_triage.py)
TRIAGE_TOPIC = "health/triage"

# Certificate File Paths (Ensure these are in your directory)
PATH_TO_ROOT_CA = "AmazonRootCA1.pem"
PATH_TO_CERT = "certificate.pem.crt"
PATH_TO_PRIVATE_KEY = "private.pem.key"

# ==========================================
# 2. MQTT CALLBACK (UI UPDATE LOGIC)
# ==========================================
def on_triage_received(client, userdata, message):
    """
    This function triggers every time the Cloud Brain sends a new triage report.
    """
    payload = json.loads(message.payload)
    
    # Extract the data
    patient_id = payload.get("patient_id", "Unknown")
    triage_level = payload.get("triage_level")
    status = payload.get("status")
    recommendation = payload.get("recommendation")
    
    # Formatting the output for the terminal "Dashboard"
    print("\n" + "="*50)
    print(f"🚨 NEW TRIAGE ALERT: Patient {patient_id} 🚨")
    print("="*50)
    print(f"Triage Level  : {triage_level}")
    print(f"Status        : {status}")
    print(f"Recommendation: {recommendation}")
    print("="*50 + "\n")

# ==========================================
# 3. MQTT SETUP & EXECUTION
# ==========================================
dashboard_client = AWSIoTMQTTClient(CLIENT_ID)
dashboard_client.configureEndpoint(ENDPOINT, 8883)
dashboard_client.configureCredentials(PATH_TO_ROOT_CA, PATH_TO_PRIVATE_KEY, PATH_TO_CERT)
dashboard_client.configureMQTTOperationTimeout(10)

print("Connecting Clinician Dashboard to AWS IoT Core...")
try:
    dashboard_client.connect()
    print(f"Connection Successful. Subscribing to {TRIAGE_TOPIC}...")
    
    # Subscribe to the triage topic
    dashboard_client.subscribe(TRIAGE_TOPIC, 1, on_triage_received)

    print("\n--- StreamLine Clinician Dashboard is LIVE ---")
    print("Waiting for incoming patient triage reports...")
    print("Press Ctrl+C to shut down.")

    # Keep the dashboard running
    while True:
        time.sleep(1)

except KeyboardInterrupt:
    print("\nShutting down Dashboard. Goodbye!")
    dashboard_client.disconnect()
except Exception as e:
    print(f"An unexpected error occurred: {e}")