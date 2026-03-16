# ============================================================
#  api.py — التعامل مع Telegram API
# ============================================================

import requests
import json
from config import BOT_TOKEN

BASE_URL = f"https://api.telegram.org/bot{BOT_TOKEN}/"

def api_request(method: str, params: dict = {}) -> dict:
    """إرسال طلب إلى Telegram API"""
    try:
        r = requests.post(
            BASE_URL + method,
            json=params,
            timeout=15
        )
        data = r.json()
        if not data.get('ok'):
            print(f"[API Error] {method}: {data.get('description')}")
            return None
        return data.get('result')
    except Exception as e:
        print(f"[Request Error] {method}: {e}")
        return None

def send_message(chat_id: int, text: str, reply_markup=None, extra: dict = {}) -> dict:
    params = {
        'chat_id':    chat_id,
        'text':       text,
        'parse_mode': 'HTML',
        **extra
    }
    if reply_markup:
        params['reply_markup'] = json.dumps(reply_markup)
    return api_request('sendMessage', params)

def edit_message(chat_id: int, message_id: int, text: str, reply_markup=None) -> dict:
    params = {
        'chat_id':    chat_id,
        'message_id': message_id,
        'text':       text,
        'parse_mode': 'HTML',
    }
    if reply_markup:
        params['reply_markup'] = json.dumps(reply_markup)
    return api_request('editMessageText', params)

def answer_callback(callback_id: str, text: str = '', alert: bool = False) -> dict:
    return api_request('answerCallbackQuery', {
        'callback_query_id': callback_id,
        'text':              text,
        'show_alert':        alert,
    })

def delete_message(chat_id: int, message_id: int) -> dict:
    return api_request('deleteMessage', {
        'chat_id':    chat_id,
        'message_id': message_id,
    })

def get_chat_member(chat_id: str, user_id: int) -> dict:
    return api_request('getChatMember', {
        'chat_id': chat_id,
        'user_id': user_id,
    })

def set_webhook(url: str) -> dict:
    return api_request('setWebhook', {
        'url':             url,
        'allowed_updates': ['message', 'callback_query'],
        'drop_pending_updates': True,
    })

def broadcast(text: str) -> dict:
    """إرسال رسالة لجميع المستخدمين"""
    from storage import get_users
    import time

    users  = get_users()
    sent   = 0
    failed = 0

    for uid in users:
        uid = uid.strip()
        if not uid:
            continue
        result = send_message(int(uid), text)
        if result:
            sent += 1
        else:
            failed += 1
        time.sleep(0.05)  # 50ms تأخير

    return {'sent': sent, 'failed': failed}
