# 💧 Smart Water Leak Detection and Monitoring System using IoT and Machine Learning

![Python](https://img.shields.io/badge/Python-3.10-blue)
![ESP32](https://img.shields.io/badge/ESP32-IoT-success)
![Streamlit](https://img.shields.io/badge/Streamlit-Dashboard-red)
![Machine Learning](https://img.shields.io/badge/Machine-Learning-orange)
![ThingSpeak](https://img.shields.io/badge/ThingSpeak-Cloud-green)
![License](https://img.shields.io/badge/License-MIT-yellow)

---

# 📖 Overview

Water leakage is one of the major causes of water loss in residential, industrial, and municipal water distribution systems. This project presents an intelligent IoT-enabled water leak detection system that continuously monitors water flow using ESP32 and flow sensors. The collected sensor data is transmitted to ThingSpeak Cloud, where it is analyzed using a Machine Learning model to detect abnormal flow patterns and predict water leaks in real time.

The system provides a live monitoring dashboard built with Streamlit, enabling users to visualize sensor readings, monitor water usage, and receive leak alerts instantly.

---

# 🚀 Features

- Real-time water flow monitoring
- ESP32-based IoT implementation
- Dual flow sensor comparison
- ThingSpeak cloud integration
- Machine Learning leak prediction
- Random Forest classification model
- Interactive Streamlit dashboard
- Live gauges and visualization
- Water usage tracking
- Automatic leak alerts
- Historical data storage
- Lightweight and scalable system

---

# 🏗 System Architecture

```
Flow Sensor 1
        │
        ▼
      ESP32
        │
Flow Sensor 2
        │
        ▼
 ThingSpeak Cloud
        │
        ▼
 Python Backend
        │
        ▼
Random Forest Model
        │
        ▼
 Streamlit Dashboard
        │
        ▼
 Leak Detection Alerts
```

---

# ⚙ Technologies Used

## Hardware

- ESP32 Development Board
- Water Flow Sensors
- Wi-Fi Module (ESP32 Built-in)
- Water Pipeline Setup

---

## Software

- Python
- Streamlit
- Scikit-learn
- Joblib
- NumPy
- Requests
- ThingSpeak API
- Arduino IDE

---

# 🧠 Machine Learning

Algorithm Used:

- Random Forest Classifier

Model Input Features:

- Flow Rate Sensor 1
- Flow Rate Sensor 2
- Total Water Consumption
- Flow Difference
- Flow Ratio
- Time Features
- Water Usage Statistics

Output:

- Normal Flow
- Leak Detected

---

# 📊 Dashboard Features

The Streamlit dashboard includes:

- Live Water Flow Gauges
- Real-time Sensor Monitoring
- Leak Prediction
- Water Consumption Analysis
- Threshold Configuration
- Automatic Data Refresh
- Cloud Data Visualization
- System Status Monitoring

---

# ☁ Cloud Integration

The project uses ThingSpeak Cloud for:

- Real-time data collection
- Cloud storage
- API communication
- Remote monitoring
- Live sensor updates

---

# 📁 Project Structure

```
Smart-Water-Leak-Detection/
│
├── app.py
├── esp32_water_main.ino
├── rf_flow_model.joblib
├── flow_data.csv
├── feeds.csv
├── requirements.txt
├── notebooks/
│   ├── Untitled.ipynb
│   ├── Untitled1.ipynb
│   └── Untitled2.ipynb
└── README.md
```

---

# 📥 Installation

Clone the repository

```bash
git clone https://github.com/yourusername/Smart-Water-Leak-Detection.git
```

Move into the project folder

```bash
cd Smart-Water-Leak-Detection
```

Install dependencies

```bash
pip install -r requirements.txt
```

Run the application

```bash
streamlit run app.py
```

---

# 🔧 Hardware Setup

1. Connect both water flow sensors to ESP32.
2. Upload the Arduino sketch.
3. Connect ESP32 to Wi-Fi.
4. Configure ThingSpeak API Key.
5. Start sending sensor data.
6. Launch the Streamlit dashboard.

---

# 📈 Workflow

1. Water flows through the pipeline.
2. Flow sensors collect measurements.
3. ESP32 processes sensor readings.
4. Data is uploaded to ThingSpeak.
5. Streamlit retrieves cloud data.
6. Random Forest predicts leak status.
7. Dashboard displays results.
8. Alert is generated if leakage is detected.

---

# 🎯 Applications

- Smart Homes
- Smart Cities
- Industrial Water Monitoring
- Municipal Water Supply
- Agriculture
- Building Management
- Water Resource Management

---

# 📊 Future Improvements

- Mobile Application
- SMS Alerts
- Email Notifications
- GPS-based Leak Location
- AI-based Predictive Maintenance
- MQTT Integration
- Edge AI Deployment
- Cloud Analytics Dashboard

---

# 👨‍💻 Author

**Sridharshan S**

B.Tech Computer Science and Engineering (Artificial Intelligence & Machine Learning)

SRM Institute of Science and Technology

---

# 📜 License

This project is licensed under the MIT License.

---

# ⭐ Support

If you found this project useful, please consider giving it a ⭐ on GitHub.
