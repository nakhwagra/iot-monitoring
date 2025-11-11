from flask import Flask, render_template, request, redirect, url_for
import mysql.connector
import paho.mqtt.client as mqtt

app = Flask(__name__)

# --- KONFIGURASI DATABASE ---
DB_CONFIG = {
    'host': 'localhost',
    'database': 'sensor_monitoring',
    'user': 'root',
    'password': ''
}

# --- KONFIGURASI MQTT ---
MQTT_BROKER = "test.mosquitto.org"
MQTT_PORT = 1883
TOPIC_PUBLISH = "sensor/relay"

# --- SETUP MQTT CLIENT ---
mqtt_client = mqtt.Client()

def on_connect(client, userdata, flags, rc):
    print("Connected to MQTT Broker:", rc)

mqtt_client.on_connect = on_connect
mqtt_client.connect(MQTT_BROKER, MQTT_PORT, 60)
mqtt_client.loop_start()


# --- ROUTE UTAMA (TAMPIL DATA) ---
@app.route('/')
def index():
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT id, sensor_name, sensor_value, monthyear, timestamp FROM sensor_data ORDER BY id DESC")
        data = cursor.fetchall()
        cursor.close()
        conn.close()
    except Exception as e:
        print("Database Error:", e)
        data = []

    return render_template('index.html', data=data)


# --- ROUTE UNTUK PUBLISH ON/OFF ---
@app.route('/publish/<status>')
def publish_status(status):
    if status.upper() in ["ON", "OFF"]:
        mqtt_client.publish(TOPIC_PUBLISH, status.upper())
        print(f"Published: {status}")
    return redirect(url_for('index'))


if __name__ == '__main__':
    app.run(debug=True)