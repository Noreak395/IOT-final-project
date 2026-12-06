# IoT Gym Workout Assistant

An IoT-based gym monitoring system that combines RFID user identification, camera-based workout monitoring, environmental sensing, and real-time data visualization.

The project uses ESP32 microcontrollers, an RFID reader, a DHT11 sensor, an LCD display, and an ESP32-CAM with an OV2640 camera. It integrates Node-RED, InfluxDB, Grafana, and Telegram Bot to support data processing, storage, visualization, and notifications.

---

## 1. Project Overview

The IoT Gym Workout Assistant aims to improve gym monitoring through IoT technology.

### Main Features

- **RFID Identification:** Uses an RFID RC522 reader and RFID cards to identify gym users.
- **Workout Monitoring:** Uses an ESP32-CAM and OV2640 camera for camera-based workout monitoring.
- **Exercise Detection:** Uses Python, OpenCV, and MediaPipe for workout movement detection.
- **Environmental Monitoring:** Uses a DHT11 sensor to measure temperature and humidity.
- **LCD Display:** Displays system information through a 16×2 LCD.
- **Data Processing:** Uses Node-RED for IoT data processing and integration.
- **Data Storage:** Uses InfluxDB 1.13.2 for time-series data storage.
- **Data Visualization:** Uses Grafana to visualize workout and sensor information.
- **Notifications:** Uses a Telegram Bot for system notifications.

## 2. Group Members

| Name | Student ID | Contribution |
|---|---|---|
| [Kuy Techchhay] | [2024431] | [implement code to the esp32 and telegram bot] |
| [Hak Sokchamroeun] | [2024502] | [implemet code with techchhay and connect to Grafana ] |
| [Meachkruy Norac] | [2024395] | [help with wiring the esp32 and doing the presentation] |


## 3. Hardware Components

| Component | Purpose |
|---|---|
| ESP32 Development Board | Main microcontroller |
| ESP32-CAM (AI Thinker) | Camera-based workout monitoring |
| OV2640 Camera Module | Captures video for workout monitoring |
| RFID RC522 Reader | RFID card identification |
| RFID Card | User identification |
| DHT11 Sensor | Temperature and humidity monitoring |
| LCD 16×2 | Displays system information |
| PCF8574T I2C Adapter | Connects the LCD through I2C |

## 4. Software and Technologies

| Software / Technology | Purpose |
|---|---|
| MicroPython | ESP32 programming |
| Arduino IDE | ESP32-CAM programming |
| Python | Workout detection and camera processing |
| OpenCV | Camera and video processing |
| MediaPipe | Pose detection and movement tracking |
| MQTT | Message communication |
| Node-RED | IoT data processing and integration |
| InfluxDB 1.13.2 | Time-series database |
| Grafana | Data visualization |
| Telegram Bot | Notifications |
| Thonny IDE | MicroPython development |
| GitHub | Source code management |

## 5. System Architecture

The system consists of two main hardware units.

### 5.1 Main ESP32 Unit

The main ESP32 Development Board connects to:

- RFID RC522 for user identification.
- DHT11 for temperature and humidity monitoring.
- LCD 16×2 for displaying system information.

### 5.2 ESP32-CAM Unit

The camera monitoring unit consists of:

- AI Thinker ESP32-CAM.
- OV2640 camera module.
- Camera streaming and workout monitoring software.

### 5.3 IoT Software Integration

The software platforms support the system's data workflow:

1. ESP32 devices collect and transmit system information.
2. Node-RED processes and integrates incoming data.
3. InfluxDB stores time-series monitoring information.
4. Grafana displays the available data through dashboards.
5. Telegram Bot provides notifications.

### Block Diagram

![IoT Gym Workout Assistant Block Diagram](Block%20Diagram.png)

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

The OV2640 camera connects directly to the ESP32-CAM through its dedicated camera interface.

### Wiring Diagram

![IoT Gym Workout Assistant Wiring Diagram](Wiring%20diagram.png)

### Project Hardware Setup

![Project Hardware Components](Components%20setup.jpg)

## 7. ESP32 GPIO Summary

| GPIO | Connected Component |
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

## 8. Repository Files

The repository contains the following project files:

| File | Description |
|---|---|
| `Camera.ino` | ESP32-CAM camera program |
| `camera.py` | Python camera processing |
| `camera_check.py` | Camera checking script |
| `camera_test.py` | Camera testing script |
| `jumping_jack_assistant_updated.py` | Jumping Jack Workout Assistant |
| `mqtt_test.py` | MQTT communication testing |
| `test.py` | Additional testing script |
| `workout_mqtt.py` | MQTT-based workout monitoring |
| `Block Diagram.png` | System block diagram |
| `Wiring diagram.png` | Hardware wiring diagram |
| `Components setup.jpg` | Physical hardware setup |

## 9. Installation and Setup

### 9.1 ESP32 Setup

1. Install Thonny IDE.
2. Configure the ESP32 with MicroPython firmware.
3. Install or upload the required MicroPython libraries.
4. Configure Wi-Fi credentials where required.
5. Upload the ESP32 source code.
6. Run the main program and verify the connected components.

### 9.2 ESP32-CAM Setup

1. Install Arduino IDE.
2. Install the ESP32 board support package.
3. Select the AI Thinker ESP32-CAM board.
4. Connect the ESP32-CAM through a compatible USB-to-Serial programming interface.
5. Upload `Camera.ino`.
6. Configure the Wi-Fi connection.
7. Verify that the camera initializes and the video stream works.

### 9.3 Python and Workout Detection Setup

1. Install Python.
2. Install the required packages for camera processing and pose detection, including OpenCV and MediaPipe.
3. Connect the computer to the same network as the ESP32-CAM if the camera stream is accessed over Wi-Fi.
4. Configure the camera stream address in the Python program.
5. Run the appropriate workout detection script.
6. Verify that camera input and movement detection work.

### 9.4 Node-RED Setup

1. Install and start Node-RED.
2. Open the Node-RED editor in a web browser.
3. Configure the required communication nodes and credentials.
4. Configure the data-processing workflow.
5. Deploy the flow.
6. Verify that incoming system data is processed correctly.

### 9.5 InfluxDB Setup

1. Install InfluxDB 1.13.2.
2. Start the InfluxDB service.
3. Create the required database.
4. Configure the database connection in Node-RED.
5. Verify that monitoring data is stored correctly.

### 9.6 Grafana Setup

1. Install and start Grafana.
2. Open the Grafana dashboard.
3. Add InfluxDB as a data source.
4. Configure the database connection.
5. Create the required dashboard panels.
6. Verify that monitoring data is displayed correctly.

### 9.7 Telegram Bot Setup

1. Create a Telegram Bot using BotFather.
2. Obtain the bot token.
3. Configure the bot credentials in the project.
4. Configure the notification workflow.
5. Test the bot using the implemented commands and notification events.

**Security Note:** Never publish Wi-Fi passwords, Telegram Bot tokens, or other private credentials in a public GitHub repository. Use a private configuration file or environment variables.

## 10. How to Run the System

1. Connect and power on the ESP32 Development Board.
2. Power on the ESP32-CAM.
3. Wait for both devices to initialize.
4. Scan an RFID card using the RC522 reader.
5. Check the LCD for system information.
6. Verify the DHT11 temperature and humidity readings.
7. Start the ESP32-CAM video stream.
8. Run the Python workout monitoring program where required.
9. Start Node-RED and deploy the configured workflow.
10. Verify that InfluxDB receives the monitoring data.
11. Open Grafana to view the available dashboard.
12. Check Telegram for notifications.

## 11. Problems and Solutions

| Problem | Solution |
|---|---|
| RFID reader communication issues | Checked SPI wiring, GPIO assignments, and power connections |
| LCD display problems | Checked I2C address, wiring, and display configuration |
| ESP32-CAM initialization errors | Checked camera configuration, board selection, and camera connection |
| Wi-Fi connection problems | Checked Wi-Fi credentials and network connection |
| Camera stream problems | Checked camera stream address and network connectivity |
| MQTT communication errors | Checked broker address and MQTT configuration |
| Sensor reading issues | Checked sensor wiring and library configuration |

## 12. Limitations and Future Improvements

Possible future improvements include:

- Improving workout repetition detection accuracy.
- Adding more exercise detection features.
- Keeping individual workout histories.
- Improving the Grafana dashboard.
- Adding more environmental sensors.
- Improving communication reliability between devices.
- Expanding gym user management features.

## 13. Demonstration Videos

The following videos demonstrate the project:

- **Part 1:** https://youtube.com/shorts/y1hZ666SLuc
- **Part 2:** https://youtube.com/shorts/DEYzgWc4sBw

## 14. Presentation

The repository includes the project presentation files:

- `IoT Gym Workout Assistant.pptx`
