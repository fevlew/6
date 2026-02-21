"""
💾 ХРАНИЛИЩЕ ДАННЫХ С СОХРАНЕНИЕМ В ФАЙЛ
"""
import json
import os
from datetime import datetime, timedelta
from typing import Optional
from app.config import config

DATA_FILE = "database/users_data.json"
users_db: dict = {}


def _datetime_to_str(dt: Optional[datetime]) -> Optional[str]:
    if dt is None:
        return None
    return dt.isoformat()


def _str_to_datetime(s: Optional[str]) -> Optional[datetime]:
    if s is None:
        return None
    try:
        return datetime.fromisoformat(s)
    except:
        return None


def load_data():
    global users_db
    
    if not os.path.exists(DATA_FILE):
        print("💾 Файл данных не найден, создаю новый...")
        users_db = {}
        save_data()
        return
    
    try:
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            raw_data = json.load(f)
        
        users_db = {}
        for user_id_str, user_data in raw_data.items():
            user_id = int(user_id_str)
            user_data["last_daily"] = _str_to_datetime(user_data.get("last_daily"))
            user_data["created_at"] = _str_to_datetime(user_data.get("created_at")) or datetime.now()
            user_data["vip_until"] = _str_to_datetime(user_data.get("vip_until"))
            
            if user_data.get("vip_until") and user_data["vip_until"] < datetime.now():
                user_data["is_vip"] = False
                user_data["vip_until"] = None
            
            users_db[user_id] = user_data
        
        print(f"✅ Загружено {len(users_db)} пользователей")
        
    except Exception as e:
        print(f"❌ Ошибка загрузки данных: {e}")
        users_db = {}


def save_data():
    global users_db
    
    try:
        os.makedirs(os.path.dirname(DATA_FILE), exist_ok=True)
        
        save_dict = {}
        for user_id, user_data in users_db.items():
            save_dict[str(user_id)] = {
                "coins": user_data.get("coins", config.welcome_bonus),
                "total_games": user_data.get("total_games", 0),
                "total_wins": user_data.get("total_wins", 0),
                "total_wagered": user_data.get("total_wagered", 0),
                "total_won": user_data.get("total_won", 0),
                "is_vip": user_data.get("is_vip", False),
                "vip_until": _datetime_to_str(user_data.get("vip_until")),
                "is_banned": user_data.get("is_banned", False),
                "last_daily": _datetime_to_str(user_data.get("last_daily")),
                "referrals": user_data.get("referrals", 0),
                "created_at": _datetime_to_str(user_data.get("created_at")),
            }
        
        with open(DATA_FILE, "w", encoding="utf-8") as f:
            json.dump(save_dict, f, ensure_ascii=False, indent=2)
        
    except Exception as e:
        print(f"❌ Ошибка сохранения: {e}")


def get_user(user_id: int) -> dict:
    if user_id not in users_db:
        users_db[user_id] = {
            "coins": config.welcome_bonus,
            "total_games": 0,
            "total_wins": 0,
            "total_wagered": 0,
            "total_won": 0,
            "is_vip": False,
            "vip_until": None,
            "is_banned": False,
            "last_daily": None,
            "referrals": 0,
            "created_at": datetime.now()
        }
        save_data()
    
    user = users_db[user_id]
    
    if user.get("vip_until") and user["vip_until"] < datetime.now():
        user["is_vip"] = False
        user["vip_until"] = None
        save_data()
    
    return user


def check_vip(user: dict) -> bool:
    if not user.get("is_vip"):
        return False
    if user.get("vip_until") is None:
        return user.get("is_vip", False)
    return user["vip_until"] > datetime.now()


def get_vip_remaining(user: dict) -> str:
    if not user.get("is_vip") or not user.get("vip_until"):
        return "Нет VIP"
    
    remaining = user["vip_until"] - datetime.now()
    
    if remaining.days > 365 * 10:
        return "♾️ Навсегда"
    elif remaining.days > 0:
        return f"{remaining.days} дн."
    elif remaining.seconds > 3600:
        return f"{remaining.seconds // 3600} ч."
    else:
        return f"{remaining.seconds // 60} мин."


def add_vip(user: dict, days: int):
    user["is_vip"] = True
    
    if user.get("vip_until") and user["vip_until"] > datetime.now():
        user["vip_until"] = user["vip_until"] + timedelta(days=days)
    else:
        user["vip_until"] = datetime.now() + timedelta(days=days)
    
    save_data()


def can_claim_daily(user: dict) -> bool:
    if user["last_daily"] is None:
        return True
    return datetime.now() - user["last_daily"] >= timedelta(days=1)


def format_balance(coins: int) -> str:
    if coins >= 1_000_000:
        return f"{coins / 1_000_000:.1f}M"
    elif coins >= 1_000:
        return f"{coins / 1_000:.1f}K"
    return str(coins)


load_data()