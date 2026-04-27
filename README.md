# StreamLine: Hybrid Edge-Cloud Medical Triage Framework

**StreamLine** is a medical IoT prototype designed to balance **real-time responsiveness** and **global intelligence**. It implements a hybrid architecture where life-critical alerts are handled at the Edge (local device), while complex triage and trend analysis are performed in the Cloud (AWS EC2).

## Key Features

  * **Local Anomaly Detection:** Real-time heart rate monitoring with instant alerts (Low Latency).

  * **Cloud-Native Triage:** Automated patient prioritization using simulated LLM logic.

  * **Secure Data Pipeline:** Mutual TLS (mTLS) encryption using X.509 certificates via MQTT over Port 8883.

  * **De-identified Privacy:** Patient data is anonymised before transmission to maintain high data privacy standards.

  * **Centralized Clinician Dashboard:** A real-time, auto-refreshing web interface with Streamlit for medical staff to monitor global triage alerts.

## Technical Architecture

1.  **Edge Node (Local Machine):** Simulates a medical sensor. Detects immediate crises (e.g., HR \> 150) locally to ensure safety during network outages.

2.  **AWS IoT Core:** Acts as the secure message broker for encrypted telemetry.

3.  **Cloud Brain (AWS EC2):** A Python-based intelligence hub hosted on an Ubuntu instance that subscribes to telemetry, performs triage, and publishes results.

4. **Clinician Dashboard (Streamlit):** A graphical UI that listens for the Cloud Brain's broadcast and dynamically updates patient statuses.

## Prototype Evidence

### 1\. Edge Layer Responsiveness

The Edge node detects a heart rate spike and issues a local critical alert without waiting for a cloud response.

![Prototype Evidence #1 (Edge Layer)](https://raw.githubusercontent.com/ritzbizkit/StreamLine-Medical-IoT/main/Prototype%20Evidence%20%231%20(Edge%20Layer).png)


### 2\. Cloud Intelligence (Triage)

The EC2 server receives the raw data and "upgrades" it into an actionable Triage Level recommendation.

![Prototype Evidence #2 (Cloud Intelligence)](https://raw.githubusercontent.com/ritzbizkit/StreamLine-Medical-IoT/main/Prototype%20Evidence%20%232%20(Cloud%20Intelligence).png)


### 3\. AWS Infrastructure Verification

Verification of the running EC2 instance providing the centralized clinical decision support.

![Infrastructure Proof](https://github.com/ritzbizkit/StreamLine-Medical-IoT/blob/main/Infrastructure%20Proof.png?raw=true)


### 4\. Clinician Dashboard

The Clinician Dashboard lets medical personnel view the real-time triage data being collected from edge devices.

![Dashboard Proof](https://github.com/zzford/CSE398-StreamLine/blob/main/Clinician%20Dashboard.png)


## Implementation Details

  * **Protocol:** MQTT (WSS/mTLS)

  * **Cloud Provider:** AWS (IoT Core, EC2)

  * **Security:** X.509 Certificates (Root CA, Device Cert, Private Key)

  * **UI Framework:** Streamlit

  * **Language:** Python 3.9+

## How to Deploy and Run

### Phase 1: Local Setup
1. Clone this repository
2. Install the required Python dependencies:
  ```bash
  pip install AWSIoTPythonSDK streamlit pandas
```
Generate AWS IoT Core Certificates (Device Cert, Private Key, AmazonRootCA1) and place them in the project root directory. Ensure a permissive IoT policy is attached.

Update the ENDPOINT variable in edge_sensor.py, cloud_triage.py, and app.py to match your AWS IoT Data Endpoint.

### Phase 2: Cloud Brain Deployment (AWS EC2)
Provision a free-tier Ubuntu t2.micro EC2 instance on AWS.

Use scp to securely transfer the required files to the cloud server:
  ```
  scp -i your-key.pem cloud_triage.py AmazonRootCA1.pem certificate.pem.crt private.pem.key ubuntu@<YOUR_EC2_IP>:~
  ```

SSH into the EC2 instance and install the AWS SDK:
  ```
  ssh -i your-key.pem ubuntu@<YOUR_EC2_IP>
sudo apt update && sudo apt install python3-pip -y
pip3 install AWSIoTPythonSDK --break-system-packages
  ```

Start the Cloud Brain on the Server:
  ```
  python3 cloud_triage.py
  ```

### Phase 3: Run the Pipeline
With the Cloud Brain actively listening on EC2, open two local terminal windows:
Terminal 1 (Start the Clinician Dashboard):
  ```
  python -m streamlit run app.py
  ```
Terminal 2 (Start the Edge Sensor):
  ```
  python edge_sensor.py
  ```

NOTE: The Edge Sensor will blast secure data to AWS, the Cloud Brain will triage it, and the Dashboard will instantly populate with real-time alerts!

## Academic Project Statement

This project was developed as a technical prototype to demonstrate the efficacy of distributed medical systems. It showcases the integration of IoT security, edge computing, and cloud-based analytics.

