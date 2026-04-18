import serial #pip install pyserial
import requests #pip install requests
import time

# --- НАСТРОЙКИ ---
PORT = 'COM4'
URL = 'http://127.0.0.1:8000/receive_data/'

web_client = requests.Session()
last_sent_line = ""

print("--- МОСТИК ЗАПУЩЕН ---")

try:
    ser = serial.Serial(PORT, 9600, timeout=1)
    time.sleep(2)  # Пауза для Искры

    while True:
        if ser.in_waiting > 0:
            raw_data = ser.readline()
            try:
                line = raw_data.decode('utf-8', errors='ignore').strip()


                if line and line != last_sent_line:
                    print(f"Лог: {line}")

                    try:
                        web_client.post(URL, data={'data': line}, timeout=2)
                        last_sent_line = line
                    except Exception as e:
                        print(f"Ошибка сервера: {e}")

            except Exception as e:
                print(f"Ошибка чтения: {e}")

        time.sleep(0.1)

except Exception as e:
    print(f"Ошибка порта: {e}")