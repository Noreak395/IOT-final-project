# IoT Gym Workout Assistant

An IoT-based gym workout monitoring system that combines RFID access identification, workout monitoring, environmental sensing, and real-time data visualization.

The system uses ESP32 microcontrollers, an RFID reader, a temperature and humidity sensor, an LCD display, and an ESP32-CAM camera. It integrates Node-RED, InfluxDB, Grafana, and Telegram Bot to support data processing, storage, visualization, and notifications.

---

## 1. Project Overview

The IoT Gym Workout Assistant is designed to improve gym workout monitoring through IoT technology.

The system provides the following functionalities:

- **RFID Access Identification:** Uses an RFID RC522 reader and RFID cards to identify gym users.
- **Workout Monitoring:** Uses an ESP32-CAM with an OV2640 camera for workout monitoring.
- **Environmental Monitoring:** Uses a DHT11 sensor to measure temperature and humidity.
- **LCD Display:** Displays system information using a 16×2 LCD.
- **Data Processing:** Uses Node-RED to process and integrate system data.
- **Data Storage:** Uses InfluxDB to store monitoring data.
- **Data Visualization:** Uses Grafana to display monitoring information through dashboards.
- **Notifications:** Uses a Telegram Bot to provide system notifications.

## 2. Group Members

| Name | Student ID | Contribution |
|---|---|---|
| [Member 1] | [Student ID] | [Contribution] |
| [Member 2] | [Student ID] | [Contribution] |
| [Member 3] | [Student ID] | [Contribution] |
| [Member 4] | [Student ID] | [Contribution] |

## 3. Hardware Components

| Component | Description |
|---|---|
| ESP32 Development Board | Main microcontroller for sensor integration and system control |
| ESP32-CAM (AI Thinker) | Camera-based workout monitoring |
| OV2640 Camera Module | Captures images and video for workout monitoring |
| RFID RC522 Reader | Reads RFID cards for user identification |
| RFID Card | Used for gym access identification |
| DHT11 Sensor | Measures temperature and humidity |
| LCD 16×2 Display | Displays system information |
| PCF8574T I2C Adapter | Enables I2C communication with the LCD |

## 4. Software and Technologies

| Software / Platform | Purpose |
|---|---|
| MicroPython | ESP32 programming |
| Arduino IDE | ESP32-CAM programming |
| Node-RED | IoT data processing and integration |
| InfluxDB 1.13.2 | Time-series data storage |
| Grafana | Data visualization and dashboards |
| Telegram Bot | Notifications and communication |
| Thonny IDE | MicroPython development and uploading |
| GitHub | Source code management and project documentation |

## 5. System Architecture

The project consists of two main hardware units:

**Main ESP32 Unit**
- RFID RC522 for card identification.
- DHT11 for temperature and humidity monitoring.
- LCD 16×2 for displaying system information.

**ESP32-CAM Unit**
- AI Thinker ESP32-CAM.
- OV2640 camera for workout monitoring.

The microcontrollers communicate with the supporting IoT software through Wi-Fi, according to the implemented communication flows.

Node-RED handles data integration, InfluxDB stores monitoring data, Grafana visualizes the information, and Telegram Bot provides notifications.

### Block Diagram

![System Block Diagram](diagrams/block-diagram.png)

## 6. Hardware Wiring and Pin Connections

### 6.1 RFID RC522 Reader

The RFID RC522 communicates with the ESP32 through SPI.

| RC522 Pin | ESP32 GPIO |
|---|---|
| SDA / SS | GPIO 27 |
| SCK | GPIO 18 |
| MOSI | GPIO 23 |
| MISO | GPIO 19 |
| RST | GPIO 33 |
| VCC | 3.3V |
| GND | GND |

### 6.2 DHT11 Temperature and Humidity Sensor

| DHT11 Pin | ESP32 Connection |
|---|---|
| DATA | GPIO 4 |
| VCC | 3.3V |
| GND | GND |

### 6.3 LCD 16×2 with PCF8574T I2C Adapter

| LCD Pin | ESP32 Connection |
|---|---|
| SDA | GPIO 21 |
| SCL | GPIO 22 |
| VCC | 3.3V or suitable regulated supply |
| GND | GND |

**I2C Configuration:**
- I2C Address: `0x27`
- Adapter: PCF8574T
- SDA: GPIO 21
- SCL: GPIO 22

**Important:** If the LCD backpack uses 5V pull-ups on SDA and SCL, use a bidirectional I2C level shifter to protect the ESP32.

### 6.4 ESP32-CAM

| Component | Connection |
|---|---|
| Board | AI Thinker ESP32-CAM |
| Camera | OV2640 |
| Programming | USB-to-Serial programming interface |
| Computer Port | COM port (example: COM3) |

The OV2640 camera connects directly to the ESP32-CAM through its dedicated camera interface. Its camera pin connections are already integrated into the board.

### Wiring Diagram

![Hardware Wiring Diagram](diagrams/wiring-diagram.png)

## 7. ESP32 GPIO Summary

| ESP32 GPIO | Connected Component |
|---|---|
| GPIO 4 | DHT11 DATA |
| GPIO 18 | RFID SCK |
| GPIO 19 | RFID MISO |
| GPIO 21 | LCD SDA |
| GPIO 22 | LCD SCL |
| GPIO 23 | RFID MOSI |
| GPIO 27 | RFID SDA / SS |
| GPIO 33 | RFID RST |

### Power Connections

- **3.3V:** RFID RC522 and DHT11.
- **GND:** Common ground for connected components.
- **LCD:** Use a suitable regulated supply according to the adapter requirements.
- **ESP32-CAM:** Use a suitable 5V power supply.

## 8. Installation and Setup

### 8.1 Hardware Setup

1. Connect the ESP32 Development Board to the RFID RC522.
2. Connect the DHT11 sensor to GPIO 4.
3. Connect the LCD 16×2 using the PCF8574T I2C adapter.
4. Connect the OV2640 camera to the ESP32-CAM.
5. Verify all power and ground connections.
6. Connect the boards to the computer for programming.

### 8.2 ESP32 Setup

1. Install Thonny IDE.
2. Configure the ESP32 with MicroPython firmware.
3. Install or upload the required MicroPython libraries.
4. Configure the Wi-Fi credentials in the project configuration.
5. Upload the ESP32 source code.
6. Run the main program and verify the connected components.

### 8.3 ESP32-CAM Setup

1. Install Arduino IDE.
2. Configure the ESP32 board support package.
3. Select the AI Thinker ESP32-CAM board.
4. Connect the ESP32-CAM using a compatible USB-to-Serial programming interface.
5. Upload the camera program.
6. Configure the Wi-Fi connection if required.
7. Verify that the camera initializes and the video stream works.

### 8.4 Node-RED Setup

1. Install and start Node-RED.
2. Open the Node-RED editor in a web browser.
3. Import the provided flow JSON file, if included.
4. Configure the required connections and credentials.
5. Deploy the flow.
6. Verify that incoming system data is processed correctly.

### 8.5 InfluxDB Setup

1. Install InfluxDB version 1.13.2.
2. Start the InfluxDB service.
3. Create the required database.
4. Configure the database connection in Node-RED.
5. Verify that monitoring data is being stored.

### 8.6 Grafana Setup

1. Install and start Grafana.
2. Open the Grafana dashboard.
3. Add InfluxDB as a data source.
4. Configure the database connection.
5. Create or import the project dashboard.
6. Verify that the monitoring data is displayed correctly.

### 8.7 Telegram Bot Setup

1. Create a Telegram Bot using BotFather.
2. Obtain the bot token.
3. Configure the bot credentials in the project.
4. Configure the notification workflow.
5. Test the bot by triggering the implemented notification events.

**Security Note:** Do not upload Wi-Fi passwords, Telegram Bot tokens, or other private credentials to GitHub. Use configuration files excluded through `.gitignore` or environment variables.

## 9. How to Run the System

1. Power on the ESP32 Development Board.
2. Power on the ESP32-CAM.
3. Wait for both boards to initialize.
4. Scan an RFID card using the RC522 reader.
5. Check the LCD for the corresponding system information.
6. Verify that the DHT11 provides temperature and humidity readings.
7. Start the camera-based workout monitoring process.
8. Start Node-RED and deploy the required flows.
9. Verify that InfluxDB receives the monitoring data.
10. Open Grafana to view the available dashboard information.
11. Check Telegram for system notifications.

## 10. Project Repository Structure

```text
IoT-Gym-Workout-Assistant/
│
├── README.md
│
├── ESP32/
│   └── main.py
│
├── ESP32-CAM/
│   └── camera.py
│
├── Python/
│   └── workout_detection.py
│
├── Node-RED/
│   └── flows.json
│
├── diagrams/
│   ├── block-diagram.png
│   └── wiring-diagram.png
│
├── images/
│   └── project-setup.png
│
├── presentation/
│   └── final-presentation.pptx
│
└── demo/
    └── demo-video-link.txt
```

The folder structure may be adjusted to match the actual source files included in the repository.

## 11. Problems and Solutions

| Problem | Solution |
|---|---|
| RFID reader communication problems | Checked SPI wiring, GPIO assignments, and power connections |
| LCD display issues | Checked I2C address, wiring, and display configuration |
| ESP32-CAM initialization errors | Checked camera configuration, board selection, and camera connection |
| Wi-Fi connection problems | Checked Wi-Fi credentials and connection status |
| Node-RED communication errors | Checked MQTT or other configured communication connections |
| Sensor reading issues | Checked sensor wiring and MicroPython library configuration |

## 12. Limitations and Future Improvements

Possible future improvements include:

- Adding more sensors for detailed workout monitoring.
- Improving workout repetition detection accuracy.
- Adding individual user workout history.
- Improving the Grafana dashboard.
- Implementing additional gym management features.
- Improving system reliability and communication between devices.

## 13. Demonstration

**Project Demonstration Video:**

Part1
[https://youtube.com/shorts/y1hZ666SLuc?si=tBFYnl9WWbziZslA]

Part2
[https://youtube.com/shorts/DEYzgWc4sBw?si=yx3d2ZollEutwcFM]

The demonstration should show the hardware setup, RFID identification, environmental monitoring, camera-based workout monitoring, dashboard visualization, and Telegram notifications.

## 14. References

- [MicroPython Documentation](https://docs.micropython.org/)
- [ESP32 Documentation](https://docs.espressif.com/projects/esp-idf/en/stable/esp32/)
- [Node-RED Documentation](https://nodered.org/docs/)
- [InfluxDB Documentation](https://docs.influxdata.com/)
- [Grafana Documentation](https://grafana.com/docs/)
- [Arduino Documentation](https://docs.arduino.cc/)

---

**Project:** IoT Gym Workout Assistant

**Course:** Introduction to Internet of Things (IoT)

**Repository:** [Insert GitHub Repository URL]

**Academic Institution:** American University of Phnom Penh
