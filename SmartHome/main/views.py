import paho.mqtt.client as mqtt
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.shortcuts import redirect, render
from django.views.decorators.csrf import csrf_exempt

from .forms import RegisterForm
from .models import ArduinoData


def home(request):
    return render(request, 'home.html')


@login_required
def index(request):
    history = ArduinoData.objects.order_by('-timestamp')[:50]
    return render(request, 'index.html', {'history': reversed(list(history))})


@login_required
def get_recent_logs(request):
    history = ArduinoData.objects.order_by('-timestamp')[:50]
    logs = [
        {
            'timestamp': entry.timestamp.strftime('%H:%M:%S'),
            'value': entry.value,
        }
        for entry in history
    ]
    logs.reverse()
    return JsonResponse({'logs': logs})


@csrf_exempt
def receive_data(request):
    if request.method != 'POST':
        return JsonResponse({'status': 'method_not_allowed'}, status=405)

    payload = request.POST.get('data', '').strip()
    if not payload:
        return JsonResponse({'status': 'no_data'}, status=400)

    entry = ArduinoData.objects.create(value=payload)
    return JsonResponse(
        {
            'status': 'saved',
            'id': entry.id,
            'value': entry.value,
            'timestamp': entry.timestamp.isoformat(),
        },
        status=201,
    )


@login_required
def send_command(request):
    cmd_text = request.GET.get('cmd')
    if cmd_text:
        try:
            client = mqtt.Client(callback_api_version=mqtt.CallbackAPIVersion.VERSION2)
            client.connect("127.0.0.1", 1883, 60)
            client.loop_start()

            publish_result = client.publish("home/commands", cmd_text)
            publish_result.wait_for_publish()

            client.loop_stop()
            client.disconnect()

            print(f"[MQTT] Команда '{cmd_text}' успешно отправлена в брокер")
            return JsonResponse({'status': 'sent', 'cmd': cmd_text})

        except Exception as e:
            print(f"[MQTT ERROR] Ошибка: {e}")
            return JsonResponse({'status': 'error', 'message': str(e)}, status=500)

    return JsonResponse({'status': 'no_cmd'}, status=400)


def register(request):
    if request.user.is_authenticated:
        return redirect('index')

    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('index')
    else:
        form = RegisterForm()

    return render(request, 'register.html', {'form': form})
