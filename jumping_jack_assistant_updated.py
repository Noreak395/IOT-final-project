
import network
import time
import urequests
import json

from machine import Pin, I2C, time_pulse_us
from time import sleep, sleep_us, ticks_ms, ticks_diff
from dht import DHT11
from i2c_lcd import I2cLcd
from umqtt.simple import MQTTClient


# ==========================================
# 1. CONFIGURATION
# ==========================================

# Wi-Fi and Telegram
WIFI_SSID = "HONOR 400 Pro"
WIFI_PASSWORD = "123456789  "

BOT_TOKEN = "9218083757:AAH2dVkY_E6aO39yOk9jOv7Pn3P0a4khNX8"
CHAT_ID = None

# MQTT Configuration
MQTT_BROKER = "broker.hivemq.com"
MQTT_PORT = 1883
MQTT_TOPIC = b"aupp/jumpingjack/sensors"
MQTT_CLIENT_ID = b"esp32_jumpingjack_01"

MQTT_INTERVAL = 1000
MQTT_RECONNECT_INTERVAL = 10000

# Sensor pins
TRIG_PIN = 27
ECHO_PIN = 26
DHT_PIN = 33
BUZZER_PIN = 32

# LCD pins
SDA_PIN = 21
SCL_PIN = 22
LCD_ADDRESS = 0x27

# Jumping jack thresholds
OPEN_THRESHOLD = 35
CLOSED_THRESHOLD = 30
STATE_CONFIRM_MS = 400

# Temperature thresholds
FAN_ON_TEMP = 30
FAN_OFF_TEMP = 29

# Active buzzer duration
BUZZER_DURATION_MS = 50

# Timing intervals
TELEGRAM_INTERVAL = 10000
TEMPERATURE_INTERVAL = 2000
DISPLAY_INTERVAL = 500
DISTANCE_PRINT_INTERVAL = 1000


# ==========================================
# 2. HARDWARE INITIALIZATION
# ==========================================

trig = Pin(TRIG_PIN, Pin.OUT)
echo = Pin(ECHO_PIN, Pin.IN)

dht_sensor = DHT11(Pin(DHT_PIN))

buzzer = Pin(BUZZER_PIN, Pin.OUT)
buzzer.value(0)

i2c = I2C(
    0,
    scl=Pin(SCL_PIN),
    sda=Pin(SDA_PIN),
    freq=400000
)

lcd = I2cLcd(i2c, LCD_ADDRESS, 2, 16)


# ==========================================
# 3. GLOBAL VARIABLES
# ==========================================

reps = 0
workout_active = True

temperature = None
humidity = None
distance = None

fan_on = False

movement_state = "CLOSED"
candidate_state = None
candidate_since = 0

last_temp_read = 0
last_distance_print = 0
last_telegram_check = 0
last_lcd_update = 0
last_mqtt_publish = 0
last_mqtt_reconnect = 0

telegram_offset = 0
mqtt_client = None


# ==========================================
# 4. WIFI CONNECTION
# ==========================================

def connect_wifi():

    wlan = network.WLAN(network.STA_IF)
    wlan.active(True)

    if wlan.isconnected():
        print("Wi-Fi already connected:", wlan.ifconfig()[0])
        return True

    print("Connecting to Wi-Fi...")

    wlan.connect(WIFI_SSID, WIFI_PASSWORD)

    start = time.time()

    while not wlan.isconnected():

        if time.time() - start > 30:
            print("Wi-Fi connection failed.")
            return False

        sleep(1)

    print("Wi-Fi connected!")
    print("IP address:", wlan.ifconfig()[0])

    return True


# ==========================================
# 5. MQTT FUNCTIONS
# ==========================================

def connect_mqtt():

    global mqtt_client

    try:

        if mqtt_client is not None:
            try:
                mqtt_client.disconnect()
            except Exception:
                pass

        mqtt_client = MQTTClient(
            client_id=MQTT_CLIENT_ID,
            server=MQTT_BROKER,
            port=MQTT_PORT,
            keepalive=60
        )

        mqtt_client.connect()

        print("MQTT connected to", MQTT_BROKER)

        return True

    except Exception as e:

        print("MQTT connection failed:", repr(e))

        mqtt_client = None

        return False


def publish_sensor_data():

    global mqtt_client
    global last_mqtt_publish
    global last_mqtt_reconnect

    now = ticks_ms()

    if ticks_diff(now, last_mqtt_publish) < MQTT_INTERVAL:
        return

    last_mqtt_publish = now

    # Reconnect if MQTT is disconnected
    if mqtt_client is None:

        if ticks_diff(now, last_mqtt_reconnect) >= MQTT_RECONNECT_INTERVAL:

            last_mqtt_reconnect = now

            if not network.WLAN(network.STA_IF).isconnected():
                return

            connect_mqtt()

        return

    # Prepare sensor data
    payload = {
        "reps": reps,
        "temperature": temperature,
        "humidity": humidity,
        "distance": distance,
        "movement_state": movement_state,
        "fan_status": "ON" if fan_on else "OFF",
        "workout_active": workout_active
    }

    try:

        message = json.dumps(payload).encode()

        mqtt_client.publish(
            MQTT_TOPIC,
            message
        )

        print("MQTT published:", payload)

    except Exception as e:

        print("MQTT publish failed:", repr(e))

        try:
            mqtt_client.disconnect()
        except Exception:
            pass

        mqtt_client = None
        last_mqtt_reconnect = now


# ==========================================
# 6. BUZZER
# ==========================================

def start_beep():

    buzzer.value(1)

    sleep(BUZZER_DURATION_MS / 1000)

    buzzer.value(0)


# ==========================================
# 7. ULTRASONIC SENSOR
# ==========================================

def read_distance():

    trig.value(0)
    sleep_us(2)

    trig.value(1)
    sleep_us(10)

    trig.value(0)

    duration = time_pulse_us(echo, 1, 15000)

    if duration < 0:
        return None

    measured = duration * 0.0343 / 2

    # Ignore distant background readings
    if 2 <= measured <= 80:
        return measured

    return None


def update_movement_state(new_distance, now):

    global movement_state
    global candidate_state
    global candidate_since
    global reps

    next_state = None

    # Detect feet opening
    if movement_state == "CLOSED":

        if new_distance > OPEN_THRESHOLD:
            next_state = "OPEN"

    # Detect feet closing
    elif movement_state == "OPEN":

        if new_distance < CLOSED_THRESHOLD:
            next_state = "CLOSED"

    if next_state is None:

        candidate_state = None
        return

    # Start stability timer
    if candidate_state != next_state:

        candidate_state = next_state
        candidate_since = now

        return

    # Confirm stable transition
    if ticks_diff(now, candidate_since) >= STATE_CONFIRM_MS:

        movement_state = next_state
        candidate_state = None

        if movement_state == "OPEN":

            print("FEET OPENED")

        else:

            reps += 1

            print("FEET CLOSED")
            print("JUMPING JACK COUNT:", reps)


def check_jumping_jack():

    global distance
    global last_distance_print

    new_distance = read_distance()

    if new_distance is None:

        distance = None
        return

    distance = new_distance

    now = ticks_ms()

    if ticks_diff(now, last_distance_print) >= DISTANCE_PRINT_INTERVAL:

        print(
            "Distance: {:.2f} cm | State: {}".format(
                distance,
                movement_state
            )
        )

        last_distance_print = now

    if workout_active:

        update_movement_state(new_distance, now)


# ==========================================
# 8. TEMPERATURE SENSOR
# ==========================================

def check_temperature():

    global temperature
    global humidity
    global fan_on
    global last_temp_read

    now = ticks_ms()

    if ticks_diff(now, last_temp_read) < TEMPERATURE_INTERVAL:
        return

    last_temp_read = now

    try:

        dht_sensor.measure()

        new_temperature = dht_sensor.temperature()
        new_humidity = dht_sensor.humidity()

        temperature = new_temperature
        humidity = new_humidity

        print("------------------------------")
        print("Temperature:", temperature, "C")
        print("Humidity:", humidity, "%")
        print("Ultrasonic state:", movement_state)
        print("------------------------------")

        distance_text = (
            "{:.2f} cm".format(distance)
            if distance is not None
            else "N/A"
        )

        # Fan ON
        if temperature >= FAN_ON_TEMP and not fan_on:

            fan_on = True

            print("Fan status: ON")

            start_beep()

            send_message(
                "Temperature is high!\n"
                "Temperature: {} C\n"
                "Humidity: {} %\n"
                "Ultrasonic state: {}\n"
                "Distance: {}\n"
                "Simulated fan: ON".format(
                    temperature,
                    humidity,
                    movement_state,
                    distance_text
                )
            )

        # Fan OFF
        elif temperature <= FAN_OFF_TEMP and fan_on:

            fan_on = False

            print("Fan status: OFF")

            start_beep()

            send_message(
                "Temperature has decreased.\n"
                "Temperature: {} C\n"
                "Humidity: {} %\n"
                "Ultrasonic state: {}\n"
                "Distance: {}\n"
                "Simulated fan: OFF".format(
                    temperature,
                    humidity,
                    movement_state,
                    distance_text
                )
            )

    except Exception as e:

        print("DHT11 error:", repr(e))


# ==========================================
# 9. LCD DISPLAY
# ==========================================

def update_display():

    global last_lcd_update

    now = ticks_ms()

    if ticks_diff(now, last_lcd_update) < DISPLAY_INTERVAL:
        return

    last_lcd_update = now

    lcd.move_to(0, 0)

    lcd.putstr("Reps: {:03d}      ".format(reps))

    lcd.move_to(0, 1)

    if temperature is None:

        lcd.putstr("Temp: -- C      ")

    else:

        lcd.putstr("Temp: {} C      ".format(temperature))


# ==========================================
# 10. TELEGRAM FUNCTIONS
# ==========================================

def send_message(message):

    if CHAT_ID is None:
        return

    url = "https://api.telegram.org/bot{}/sendMessage".format(
        BOT_TOKEN
    )

    payload = {
        "chat_id": CHAT_ID,
        "text": message
    }

    response = None

    try:

        response = urequests.post(
            url,
            data=json.dumps(payload),
            headers={"Content-Type": "application/json"}
        )

    except Exception as e:

        print("Telegram send error:", repr(e))

    finally:

        if response is not None:
            response.close()


def handle_command(command, chat_id):

    global CHAT_ID
    global reps
    global workout_active
    global movement_state
    global candidate_state
    global candidate_since

    # Register first Telegram user
    if CHAT_ID is None and command == "/start":

        CHAT_ID = chat_id

        send_message(
            "Jumping Jack Assistant connected!\n"
            "Use /help to see commands."
        )

        print("Telegram user registered:", CHAT_ID)

        return

    # Accept only registered user
    if str(chat_id) != str(CHAT_ID):
        return

    if command == "/start":

        send_message("Workout assistant is online.")

    elif command == "/help":

        send_message(
            "Available commands:\n"
            "/status - Sensor information\n"
            "/reps - Show rep count\n"
            "/temp - Temperature and humidity\n"
            "/startworkout - Start counting\n"
            "/stopworkout - Stop counting\n"
            "/reset - Reset rep counter\n"
            "/fan - Show fan status"
        )

    elif command == "/status":

        distance_text = (
            "{:.2f} cm".format(distance)
            if distance is not None
            else "N/A"
        )

        send_message(
            "Workout: {}\n"
            "Reps: {}\n"
            "Ultrasonic state: {}\n"
            "Distance: {}\n"
            "Temperature: {} C\n"
            "Humidity: {} %\n"
            "Simulated fan: {}".format(
                "Active" if workout_active else "Stopped",
                reps,
                movement_state,
                distance_text,
                temperature if temperature is not None else "N/A",
                humidity if humidity is not None else "N/A",
                "ON" if fan_on else "OFF"
            )
        )

    elif command == "/reps":

        send_message(
            "Total jumping jacks: {}".format(reps)
        )

    elif command == "/temp":

        send_message(
            "Temperature: {} C\n"
            "Humidity: {} %\n"
            "Ultrasonic state: {}".format(
                temperature if temperature is not None else "N/A",
                humidity if humidity is not None else "N/A",
                movement_state
            )
        )

    elif command == "/startworkout":

        workout_active = True
        candidate_state = None

        send_message("Workout started!")

    elif command == "/stopworkout":

        workout_active = False
        candidate_state = None

        send_message("Workout stopped.")

    elif command == "/reset":

        reps = 0
        movement_state = "CLOSED"
        candidate_state = None
        candidate_since = 0

        send_message("Rep counter reset to zero.")

    elif command == "/fan":

        send_message(
            "Simulated fan status: {}".format(
                "ON" if fan_on else "OFF"
            )
        )


def check_telegram():

    global telegram_offset

    if not network.WLAN(network.STA_IF).isconnected():
        return

    url = (
        "https://api.telegram.org/bot{}/getUpdates"
        "?offset={}&timeout=0"
    ).format(
        BOT_TOKEN,
        telegram_offset
    )

    response = None

    try:

        response = urequests.get(url)

        data = response.json()

        if not data.get("ok"):

            print("Telegram API error:", data)

            return

        for update in data.get("result", []):

            telegram_offset = update["update_id"] + 1

            message = update.get("message")

            if message is None:
                continue

            command = message.get("text", "")
            chat_id = message["chat"]["id"]

            if command:

                print("Telegram command:", command)

                handle_command(command.strip(), chat_id)

    except Exception as e:

        print("Telegram error:", repr(e))

    finally:

        if response is not None:
            response.close()


# ==========================================
# 11. MAIN PROGRAM
# ==========================================

print("================================")
print("Jumping Jack Workout Assistant")
print("================================")

lcd.clear()
lcd.putstr("Starting System")

sleep(1)

wifi_connected = connect_wifi()

if wifi_connected:

    print("Telegram connection ready.")

    connect_mqtt()

else:

    print("Running without Wi-Fi.")

lcd.clear()
lcd.putstr("System Ready")

sleep(1)

lcd.clear()

print("Starting sensor monitoring...")


# ==========================================
# 12. MAIN LOOP
# ==========================================

while True:

    try:

        # Prioritize ultrasonic detection
        check_jumping_jack()

        # Temperature and humidity
        check_temperature()

        # Publish MQTT data
        if wifi_connected:
            publish_sensor_data()

        # Telegram polling
        now = ticks_ms()

        if ticks_diff(now, last_telegram_check) >= TELEGRAM_INTERVAL:

            if wifi_connected:
                check_telegram()

            last_telegram_check = now

        # LCD update
        update_display()

        sleep(0.01)

    except Exception as e:

        print("Main loop error:", repr(e))

        sleep(0.1)
