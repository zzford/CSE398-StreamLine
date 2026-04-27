import time
import json
import random
from AWSIoTPythonSDK.MQTTLib import AWSIoTMQTTClient

# Connection Settings
CLIENT_ID = "StreamLine_Edge_Node"
ENDPOINT = "a1yjegjbg9s4n1-ats.iot.us-east-1.amazonaws.com" 
CA_PATH = "AmazonRootCA1.pem"
CERT_PATH = "certificate.pem.crt"
KEY_PATH = "private.pem.key"

# Initialize MQTT Client
myMQTTClient = AWSIoTMQTTClient(CLIENT_ID)
myMQTTClient.configureEndpoint(ENDPOINT, 8883)
myMQTTClient.configureCredentials(CA_PATH, KEY_PATH, CERT_PATH)

myMQTTClient.connect()
print("Edge Node Connected to AWS Cloud...")

while True:
    # Simulate High-Frequency Vital Signs
    data = {
        "patient_id": random.choice(["PT-101", "PT-102", "PT-103", "PT-104", "PT-105", "PT-106"]),
        "heart_rate": random.randint(60, 160),
        "blood_pressure": f"{random.randint(110,140)}/{random.randint(70,90)}",
        "timestamp": time.time()  # Crucial for latency tracking
    }
    
    # CALCULATE BANDWIDTH: Get the byte size of the JSON payload
    payload_json = json.dumps(data)
    payload_size_bytes = len(payload_json.encode('utf-8'))
    
    # Local Anomaly Detection (The Edge logic)
    if data["heart_rate"] > 150:
        print(f"!!! CRITICAL ALERT: High HR at Edge: {data['heart_rate']} !!!")
        
    print(f"📡 Transmitting data... Bandwidth used: {payload_size_bytes} bytes")
    
    # Publish to the Cloud
    myMQTTClient.publish("health/vitals", payload_json, 0)
    
    time.sleep(2) # Send data every 2 seconds