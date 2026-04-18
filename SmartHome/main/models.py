from django.db import models

class ArduinoData(models.Model):
    """
    Модель для хранения сырых данных, полученных от платы Arduino.
    Предполагается, что данные приходят в виде строки (например, JSON или CSV),
    которая затем может быть распарсена в логике приложения.
    """
    value = models.CharField(max_length=255)
    # Хранит значение, полученное от Arduino (температура, влажность и т.д.)
    # Ограничено 255 символами (временно)
    timestamp = models.DateTimeField(auto_now_add=True)

class UserData(models.Model):
    """
    Модель для хранения данных пользователей.
    Содержит основную информацию о пользователе: имя, логин, email и хэш пароля.
    """
    id = models.AutoField(primary_key=True) # Уникальный идентификатор пользователя. Создаётся автоматически.
    name = models.TextField()
    login = models.TextField()
    email = models.EmailField(max_length=255)
    password_hash = models.CharField(max_length=255) # Хранит хэш пароля (никогда не хранится сам пароль!).

class DeviceData(models.Model):
    """
    Модель для описания устройств (например, контроллеров Arduino),
    привязанных к пользователям.
    """

    uuid = models.UUIDField() # Уникальный идентификатор устройства. UUID обеспечивает глобальную уникальность,
    user = models.ForeignKey('UserData', on_delete=models.CASCADE, related_name='devices') # Идентификатор владельца устройства. Пока реализовано как IntegerField.
    api_key = models.CharField(max_length=255)
    # Ключ API для аутентификации устройства при отправке данных.
    # Должен быть секретным и проверяться сервером.
    status = models.BooleanField(default=False) # Текущий статус устройства: включено/выключено.
    last_seen = models.DateTimeField()

class SensorConfig(models.Model):
    """
    Модель для хранения конфигурации датчиков, подключённых к устройству.
    Позволяет настраивать, какие пины используются, тип датчика и интервал опроса.
    """
    device_id = models.IntegerField() # Ссылка на устройство (по ID).
    pin = models.IntegerField() # Номер пина на микроконтроллере, к которому подключён датчик.
    timestamp = models.DateTimeField(auto_now_add=True)
    type = models.CharField(max_length=255) # Тип датчика (например, 'DHT11', 'PIR', 'MQ-2' и т.д.).
    interval = models.IntegerField() # Интервал опроса датчика в секундах.
    name = models.CharField(max_length=255) # Имя датчика
    unit = models.CharField(max_length=255) # Единицы измерения значения.

class TelemetryData(models.Model):
    """
    Модель для хранения телеметрии с устройств — показаний датчиков во времени.
    Это временные ряды: каждая запись — одно измерение с отметкой времени.
    """
    device = models.ForeignKey('DeviceData', on_delete=models.CASCADE) # Устройство, с которого пришли данные.
    timestamp = models.DateTimeField(auto_now_add=True)
    value = models.CharField(max_length=255)
    # Значение, считанное с датчика. Хранится как строка для гибкости
    # (может быть числом, JSON, или состоянием "ON/OFF").

class CommandsQueue(models.Model):
    """
    Модульная очередь команд:
     - команды управления устройтсвам;
    """
    device_uuid=models.ForeignKey('DeviceData', on_delete=models.CASCADE)
    command = models.CharField(max_length=255)
    timestamp = models.DateTimeField(auto_now_add=True)
    is_executed = models.BooleanField(default=False)

class RoomsData(models.Model):
    '''Метаданные помещений'''
    name = models.TextField()
    floor = models.IntegerField()

class AutomatonRules(models.Model):
    """
    Моделирование автоматического правила (для минимизации неточности работы датчиков)
    """
    trigger_device = models.ForeignKey('DeviceData', on_delete=models.CASCADE, related_name='triggered_rules')
    target_device = models.ForeignKey('DeviceData', on_delete=models.CASCADE, related_name='target_rules')
    name = models.TextField()
    operator = models.CharField(max_length=32)
    threshold = models.IntegerField()
    action_command = models.TextField()
    is_active = models.BooleanField()


class ActionsLog(models.Model):
    user = models.ForeignKey(UserData, on_delete=models.CASCADE)
    timestamp = models.DateTimeField(auto_now_add=True)
    command = models.TextField()
