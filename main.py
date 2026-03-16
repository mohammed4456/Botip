# ============================================================
#  main.py — نقطة الدخول الرئيسية
#  يشغّل Flask server ويستقبل Webhook من Telegram
# ============================================================

import os
import json
import logging
from flask import Flask, request, abort

from config  import *
from storage import init_storage, save_user, is_banned, update_stat, check_spam
from api     import answer_callback, send_message
from handlers import handle_message, handle_callback
from keyboards import main_menu, join_channel

# ─── إعداد Logging ───────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format='[%(asctime)s] %(levelname)s: %(message)s',
    datefmt='%H:%M:%S'
)
log = logging.getLogger(__name__)

# ─── تهيئة التخزين ───────────────────────────────────────
init_storage()

# ─── Flask App ───────────────────────────────────────────
app = Flask(__name__)

@app.route('/', methods=['GET'])
def index():
    return f"✅ {BOT_NAME} يعمل!", 200

@app.route(f'/{BOT_TOKEN}', methods=['POST'])
def webhook():
    """استقبال التحديثات من Telegram"""
    try:
        update = request.get_json(force=True)
    except:
        abort(400)

    if not update:
        return 'ok', 200

    try:
        process_update(update)
    except Exception as e:
        log.error(f"Error processing update: {e}")

    return 'ok', 200

def process_update(update: dict):
    """معالجة التحديث"""

    message  = update.get('message')
    callback = update.get('callback_query')

    # ─── استخراج البيانات ────────────────────────────────
    if message:
        chat_id    = message['chat']['id']
        user_id    = message['from']['id']
        text       = message.get('text', '')
        message_id = message['message_id']
        first_name = message['from'].get('first_name', 'مستخدم')

    elif callback:
        chat_id     = callback['message']['chat']['id']
        user_id     = callback['from']['id']
        data        = callback.get('data', '')
        callback_id = callback['id']
        message_id  = callback['message']['message_id']
        first_name  = callback['from'].get('first_name', 'مستخدم')

    else:
        return

    # ─── حفظ المستخدم ─────────────────────────────────────
    save_user(user_id)
    update_stat('total_requests')

    # ─── فحص الحظر ────────────────────────────────────────
    if is_banned(user_id):
        if message:
            send_message(chat_id, "🚫 أنت محظور من استخدام البوت.")
        elif callback:
            answer_callback(callback_id, '🚫 أنت محظور!', True)
        return

    # ─── Anti-Spam (على الرسائل فقط، ما عدا الأدمن) ──────
    if message and user_id != ADMIN_ID:
        if not check_spam(user_id):
            send_message(chat_id,
                f"⚡ <b>أبطئ قليلاً!</b>\n\n"
                f"انتظر {SPAM_SECONDS} ثوانٍ قبل المتابعة."
            )
            return

    # ─── فحص الاشتراك الإجباري ────────────────────────────
    if FORCE_JOIN and user_id != ADMIN_ID:
        from api import get_chat_member
        from storage import get_step

        is_check = callback and data == 'check_subscription'
        step = get_step(user_id)

        if not is_check:
            member = get_chat_member(CHANNEL_USERNAME, user_id)
            subscribed = member and member.get('status') in ['member', 'administrator', 'creator']

            if not subscribed:
                if callback:
                    answer_callback(callback_id, '❌ يجب الاشتراك أولاً!', True)
                else:
                    send_message(chat_id,
                        "🔒 <b>اشتراك إجباري</b>\n\n"
                        "يجب الاشتراك في قناتنا للمتابعة.\n\n"
                        "بعد الاشتراك اضغط <b>✅ تحقق</b>",
                        join_channel(CHANNEL_LINK)
                    )
                return

    # ─── أوامر الأدمن ─────────────────────────────────────
    if user_id == ADMIN_ID:
        if message and text == '/panel':
            from handlers import admin_panel_text
            from keyboards import admin_panel
            send_message(chat_id, admin_panel_text(), admin_panel())
            return

    # ─── معالجة الـ Callback ──────────────────────────────
    if callback:
        handle_callback(chat_id, user_id, data, callback_id, message_id, first_name)
        return

    # ─── معالجة الرسالة ───────────────────────────────────
    if message and text:
        handle_message(chat_id, user_id, text, first_name)

# ════════════════════════════════════════════════════════════
#  تشغيل السيرفر
# ════════════════════════════════════════════════════════════

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    log.info(f"🚀 {BOT_NAME} يعمل على port {port}")
    app.run(host='0.0.0.0', port=port, debug=False)
