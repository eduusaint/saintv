import json
import os
from datetime import datetime, timedelta

DATA_FILE = os.path.join("data", "subscriptions.json")

def _load_data():
    if not os.path.exists("data"):
        os.makedirs("data")
    if not os.path.exists(DATA_FILE):
        return {}
    try:
        with open(DATA_FILE, "r") as f:
            return json.load(f)
    except:
        return {}

def _save_data(data):
    if not os.path.exists("data"):
        os.makedirs("data")
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=4)

def add_subscription(phone_number, duration_days, customer_name="Cliente"):
    """
    Registra uma nova assinatura ou renovação.
    """
    data = _load_data()
    
    start_date = datetime.now()
    end_date = start_date + timedelta(days=int(duration_days))
    
    data[phone_number] = {
        "name": customer_name,
        "start_date": start_date.strftime("%Y-%m-%d"),
        "end_date": end_date.strftime("%Y-%m-%d"),
        "active": True
    }
    
    _save_data(data)
    return end_date.strftime("%d/%m/%Y")

def check_expirin_soon(days_ahead=3):
    """
    Retorna lista de clientes que vencem nos próximos 'days_ahead' dias.
    """
    data = _load_data()
    expiring = []
    today = datetime.now().date()
    target_date = today + timedelta(days=days_ahead)
    
    for phone, info in data.items():
        if not info.get("active", False):
            continue
            
        try:
            end_date = datetime.strptime(info["end_date"], "%Y-%m-%d").date()
            # Se vence hoje ou até a data alvo
            if today <= end_date <= target_date:
                expiring.append({
                    "phone": phone,
                    "name": info["name"],
                    "end_date": end_date.strftime("%d/%m/%Y"),
                    "days_left": (end_date - today).days
                })
        except ValueError:
            continue
            
    return expiring

def get_client_info(phone_number):
    data = _load_data()
    return data.get(phone_number, None)
