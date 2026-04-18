import os
import django
import paho.mqtt.client as mqtt

# Настройка окружения Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'main.settings')
django.setup()

from main.models import ArduinoData


def on_connect(client, userdata, flags, rc, properties=None):
    if rc == 0:
        print("[OK] Соединение с брокером установлено!")

        # 1. Данные от ESP/Arduino
        client.subscribe("home/sensors")
        # 2. Команды, отправленные с сайта
        client.subscribe("home/commands")

        print("[...] Подписан на 'home/sensors' и 'home/commands'")
    else:
        print(f"[!] Ошибка подключения, код: {rc}")


def on_message(client, userdata, msg):
    try:
        topic = msg.topic
        payload = msg.payload.decode('utf-8')

        if topic == "home/commands":
            display_text = f"WEB_CMD: {payload}"
            print(f"[OUT] Отправлено на ESP: {payload}")
        else:
            display_text = payload
            print(f"[IN] Получено от ESP: {payload}")

        ArduinoData.objects.create(value=display_text)
        print(f"[DB] Записано: {display_text}")

    except Exception as e:
        print(f"[ERR] Ошибка при обработке: {e}")


client = mqtt.Client(callback_api_version=mqtt.CallbackAPIVersion.VERSION2)
client.on_connect = on_connect
client.on_message = on_message

try:
    print("[...] Запуск мониторинга системы...")
    client.connect("127.0.0.1", 1883, 60)
    client.loop_forever()
except Exception as e:
    print(f"[!] Критическая ошибка: {e}")