import requests
import csv
import json
import time

# --- Конфигурация ---
# !!! ВАЖНО: Замените 'YOUR_BITRIX24_WEBHOOK_URL' на ваш реальный URL вебхука
# Вставьте сюда ваш URL вебхука из Bitrix24:
BITRIX24_WEBHOOK_URL = "https://your-bitrix24-webhook-url"

# Путь к файлу CSV с данными лидов
CSV_FILE_PATH = "leads.csv"

# Источник лида, как указано в задании
SOURCE_ID = "9995761286"

# --- Основная логика ---

def read_leads_from_csv(file_path: str) -> list:
    """
    Читает данные лидов из файла CSV.
    Предполагается, что в файле есть колонки 'name' и 'phone'.

    :param file_path: Путь к файлу .csv.
    :return: Список словарей, где каждый словарь представляет лид.
    """
    leads = []
    try:
        with open(file_path, mode='r', encoding='utf-8') as csvfile:
            reader = csv.DictReader(csvfile)
            
            # Проверяем, есть ли нужные колонки
            if 'name' not in reader.fieldnames or 'phone' not in reader.fieldnames:
                print("❌ Ошибка: В CSV файле должны быть колонки 'name' и 'phone'.")
                return []

            for row in reader:
                # Пропускаем пустые строки
                if row.get('name') and row.get('phone'):
                    leads.append({
                        "name": row['name'],
                        "phone": row['phone']
                    })
    except FileNotFoundError:
        print(f"❌ Ошибка: Файл '{file_path}' не найден.")
    except Exception as e:
        print(f"❌ Ошибка при чтении CSV файла: {e}")
        
    return leads

def send_lead_to_bitrix24(webhook_url: str, lead_data: dict):
    """
    Отправляет один лид в Битрикс24 через вебхук.

    :param webhook_url: URL вебхука Битрикс24.
    :param lead_data: Словарь с данными лида ('name', 'phone').
    """
    # Формируем URL для метода crm.lead.add
    api_url = f"{webhook_url.rstrip('/')}/crm.lead.add.json"
    
    # Структура данных для API Битрикс24
    params = {
        'fields': {
            'TITLE': f"Новый лид - {lead_data['name']}",
            'NAME': lead_data['name'],
            'PHONE': [
                {
                    "VALUE": lead_data['phone'],
                    "VALUE_TYPE": "WORK"
                }
            ],
            'SOURCE_ID': SOURCE_ID
        },
        'params': {
            "REGISTER_SONET_EVENT": "Y" # Регистрировать событие для живой ленты
        }
    }
    
    try:
        response = requests.post(api_url, json=params, timeout=15)
        response.raise_for_status()
        
        result = response.json()
        if 'result' in result:
            print(f"✅ Лид '{lead_data['name']}' успешно создан! ID: {result['result']}")
            return True
        elif 'error_description' in result:
            print(f"❌ Ошибка от Битрикс24 для лида '{lead_data['name']}': {result['error_description']}")
            return False
        else:
            print(f"⚠️ Неизвестный ответ от Битрикс24: {result}")
            return False
            
    except requests.exceptions.RequestException as e:
        print(f"❌ Ошибка сети при отправке лида '{lead_data['name']}': {e}")
        return False
    except Exception as e:
        print(f"❌ Непредвиденная ошибка при отправке лида '{lead_data['name']}': {e}")
        return False

# --- Запуск скрипта ---
if __name__ == "__main__":
    if BITRIX24_WEBHOOK_URL == "YOUR_BITRIX24_WEBHOOK_URL":
        print("✋ Пожалуйста, отредактируйте файл и укажите ваш реальный URL вебхука в переменной BITRIX24_WEBHOOK_URL.")
    else:
        print(f"Чтение лидов из файла: {CSV_FILE_PATH}")
        leads_to_send = read_leads_from_csv(CSV_FILE_PATH)
        
        if leads_to_send:
            print(f"Найдено {len(leads_to_send)} лидов для отправки.")
            successful_sends = 0
            for lead in leads_to_send:
                if send_lead_to_bitrix24(BITRIX24_WEBHOOK_URL, lead):
                    successful_sends += 1
                # Небольшая задержка, чтобы не превышать лимиты API (2 запроса в секунду)
                time.sleep(0.5)
            
            print(f"\n🎉 Отправка завершена. Успешно отправлено: {successful_sends}/{len(leads_to_send)}.")
        else:
            print("Лиды для отправки не найдены. Проверьте файл или ошибки выше.")
