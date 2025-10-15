import requests
import json

# --- Конфигурация ---
# URL вебхука, предоставленный Albato
WEBHOOK_URL = "https://h.albato.ru/wh/38/1lfjfvg/FhzpRqX3wh5XgdGDLF8Rrr_8tJkRxlTM-HHok7KJTB8/"

# Данные лида для отправки
LEAD_DATA = {
    "name": "Юрий Закиров",
    "phone": "79254499550"
}

# --- Основная логика ---
def send_lead_to_webhook(url: str, data: dict):
    """
    Отправляет данные лида на указанный вебхук.

    :param url: URL-адрес вебхука.
    :param data: Словарь с данными лида.
    """
    try:
        # Устанавливаем заголовок, указывающий, что мы отправляем JSON
        headers = {
            'Content-Type': 'application/json'
        }
        
        # Отправляем POST-запрос. Данные кодируются в JSON.
        response = requests.post(url, data=json.dumps(data), headers=headers, timeout=10)
        
        # Проверяем статус ответа
        response.raise_for_status()  # Вызовет исключение для статусов 4xx/5xx
        
        print(f"✅ Успешно отправлено! Статус-код: {response.status_code}")
        # Попытаемся вывести ответ, если он есть
        try:
            print(f"Ответ сервера: {response.json()}")
        except json.JSONDecodeError:
            print(f"Ответ сервера (не JSON): {response.text}")

    except requests.exceptions.RequestException as e:
        print(f"❌ Ошибка при отправке запроса: {e}")
    except Exception as e:
        print(f"❌ Произошла непредвиденная ошибка: {e}")

# --- Запуск скрипта ---
if __name__ == "__main__":
    print(f"Отправка данных на вебхук: {WEBHOOK_URL}")
    print(f"Данные: {json.dumps(LEAD_DATA, ensure_ascii=False, indent=2)}")
    send_lead_to_webhook(WEBHOOK_URL, LEAD_DATA)
