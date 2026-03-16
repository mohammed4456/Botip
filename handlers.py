# ============================================================
#  handlers.py — معالجة الرسائل والـ Callbacks
# ============================================================

from datetime import datetime
from api import send_message, edit_message, answer_callback, delete_message, get_chat_member, broadcast
from storage import *
from keyboards import *
from config import *
from tools.ip_tool     import lookup_ip
from tools.dns_tool    import dns_lookup
from tools.whois_tool  import whois_lookup
from tools.domain_tool import domain_to_ip
from tools.ping_tool   import ping_target

# ════════════════════════════════════════════════════════════
#  § 1 — نصوص القوائم
# ════════════════════════════════════════════════════════════

def welcome_text(first_name: str) -> str:
    return (
        f"👋 أهلاً <b>{first_name}</b>!\n\n"
        f"مرحباً بك في {BOT_NAME}\n"
        f"بوت متخصص في أدوات الشبكة والإنترنت.\n\n"
        f"👥 المستخدمون: <b>{count_users()}</b>\n"
        f"🏷️ الإصدار: {VERSION}\n\n"
        f"اختر من القائمة أدناه:"
    )

def help_text() -> str:
    return (
        "❓ <b>المساعدة</b>\n"
        "━━━━━━━━━━━━━━━━\n\n"
        "<b>الأوامر:</b>\n"
        "/start — القائمة الرئيسية\n"
        "/tools — أدوات الشبكة\n"
        "/info  — معلومات البوت\n"
        "/help  — المساعدة\n"
        "/cancel — إلغاء العملية\n\n"
        "<b>اختصارات:</b>\n"
        "/ip [عنوان] — فحص IP\n"
        "/dns [نطاق] — DNS Lookup\n"
        "/ping [هدف] — Ping\n"
        "/whois [نطاق] — Whois\n\n"
        "<b>أمثلة:</b>\n"
        "<code>/ip 8.8.8.8</code>\n"
        "<code>/dns google.com</code>\n"
        "<code>/ping 1.1.1.1</code>"
    )

def info_text() -> str:
    stats = read_stats()
    return (
        f"ℹ️ <b>معلومات البوت</b>\n"
        f"━━━━━━━━━━━━━━━━\n"
        f"🤖 <b>الاسم:</b> {BOT_NAME}\n"
        f"📌 <b>الإصدار:</b> {VERSION}\n"
        f"👥 <b>المستخدمون:</b> {count_users()}\n\n"
        f"🛠️ <b>الأدوات المتاحة:</b>\n"
        f"🌍 فحص IP\n"
        f"🔍 DNS Lookup\n"
        f"📋 Whois\n"
        f"🔄 Domain → IP\n"
        f"📡 Ping\n\n"
        f"⏱️ {datetime.now().strftime('%H:%M:%S %d/%m/%Y')}"
    )

def stats_text() -> str:
    stats = read_stats()
    return (
        f"📊 <b>إحصائيات البوت</b>\n"
        f"━━━━━━━━━━━━━━━━\n"
        f"👥 المستخدمون: <b>{count_users()}</b>\n"
        f"🆕 جديد اليوم: <b>{stats.get('new_today', 0)}</b>\n"
        f"🚫 المحظورون: <b>{len(get_banned())}</b>\n\n"
        f"📈 <b>إحصائيات الأدوات:</b>\n"
        f"🌍 IP: {stats.get('ip_lookups', 0)}\n"
        f"🔍 DNS: {stats.get('dns_lookups', 0)}\n"
        f"📋 Whois: {stats.get('whois_lookups', 0)}\n"
        f"🔄 Domain: {stats.get('domain_count', 0)}\n"
        f"📡 Ping: {stats.get('ping_count', 0)}\n"
        f"━━━━━━━━━━━━━━━━\n"
        f"⏱️ {datetime.now().strftime('%H:%M:%S %d/%m/%Y')}"
    )

def admin_panel_text() -> str:
    stats = read_stats()
    return (
        f"🛠️ <b>لوحة التحكم الإدارية</b>\n"
        f"━━━━━━━━━━━━━━━━\n"
        f"👥 المستخدمون: <b>{count_users()}</b>\n"
        f"🆕 جديد اليوم: <b>{stats.get('new_today', 0)}</b>\n"
        f"🚫 المحظورون: <b>{len(get_banned())}</b>\n"
        f"━━━━━━━━━━━━━━━━\n"
        f"⏱️ {datetime.now().strftime('%H:%M:%S %d/%m/%Y')}"
    )

# ════════════════════════════════════════════════════════════
#  § 2 — معالجة الرسائل
# ════════════════════════════════════════════════════════════

def handle_message(chat_id: int, user_id: int, text: str, first_name: str):
    """المعالج الرئيسي للرسائل"""

    # فحص الخطوة الحالية
    step = get_step(user_id)
    if step:
        handle_user_step(chat_id, user_id, text, step)
        return

    # الأوامر الأساسية
    if text == '/start':
        send_message(chat_id, welcome_text(first_name), main_menu())

    elif text == '/help':
        send_message(chat_id, help_text(), back_main())

    elif text == '/tools':
        send_message(chat_id, "🔧 <b>أدوات الشبكة</b>\n\nاختر الأداة:", tools_menu())

    elif text == '/info':
        send_message(chat_id, info_text(), back_main())

    elif text == '/cancel':
        clear_step(user_id)
        send_message(chat_id, "✅ تم الإلغاء.", main_menu())

    elif text.startswith('/ip '):
        ip = text[4:].strip()
        r  = lookup_ip(ip)
        send_message(chat_id, r['data'], back_and_retry('ip'))

    elif text.startswith('/dns '):
        domain = text[5:].strip()
        r = dns_lookup(domain)
        send_message(chat_id, r['data'], back_and_retry('dns'))

    elif text.startswith('/ping '):
        target = text[6:].strip()
        r = ping_target(target)
        send_message(chat_id, r['data'], back_and_retry('ping'))

    elif text.startswith('/whois '):
        domain = text[7:].strip()
        r = whois_lookup(domain)
        send_message(chat_id, r['data'], back_and_retry('whois'))

    else:
        send_message(chat_id,
            "👋 لم أفهم رسالتك.\nاستخدم /start للبدء:",
            main_menu()
        )

# ════════════════════════════════════════════════════════════
#  § 3 — معالجة الخطوات
# ════════════════════════════════════════════════════════════

def handle_user_step(chat_id: int, user_id: int, text: str, step: dict):
    """معالجة خطوات المستخدم"""

    if text == '/cancel':
        clear_step(user_id)
        send_message(chat_id, "❌ تم الإلغاء.", main_menu())
        return

    step_name = step.get('step')

    if step_name == 'awaiting_ip':
        clear_step(user_id)
        r = lookup_ip(text)
        send_message(chat_id, r['data'], back_and_retry('ip'))

    elif step_name == 'awaiting_dns':
        clear_step(user_id)
        r = dns_lookup(text)
        send_message(chat_id, r['data'], back_and_retry('dns'))

    elif step_name == 'awaiting_whois':
        clear_step(user_id)
        r = whois_lookup(text)
        send_message(chat_id, r['data'], back_and_retry('whois'))

    elif step_name == 'awaiting_domain':
        clear_step(user_id)
        r = domain_to_ip(text)
        send_message(chat_id, r['data'], back_and_retry('domain'))

    elif step_name == 'awaiting_ping':
        clear_step(user_id)
        r = ping_target(text)
        send_message(chat_id, r['data'], back_and_retry('ping'))

    # ─── خطوات الأدمن ────────────────────────────────────
    elif step_name == 'admin_broadcast':
        clear_step(user_id)
        total = count_users()
        send_message(chat_id, f"📤 جاري الإرسال لـ {total} مستخدم...")
        result = broadcast(text)
        send_message(chat_id,
            f"✅ <b>اكتمل البث!</b>\n\n"
            f"✉️ تم الإرسال: {result['sent']}\n"
            f"❌ فشل: {result['failed']}"
        )

    elif step_name == 'admin_ban_id':
        clear_step(user_id)
        if not text.isdigit():
            send_message(chat_id, "❌ آيدي غير صالح.")
            return
        tid = int(text)
        if ban_user(tid):
            send_message(chat_id, f"✅ تم حظر المستخدم <code>{tid}</code>")
            send_message(tid, "🚫 تم حظرك من استخدام البوت.")
        else:
            send_message(chat_id, f"⚠️ المستخدم <code>{tid}</code> محظور مسبقاً.")

    elif step_name == 'admin_unban_id':
        clear_step(user_id)
        if not text.isdigit():
            send_message(chat_id, "❌ آيدي غير صالح.")
            return
        tid = int(text)
        if unban_user(tid):
            send_message(chat_id, f"✅ تم رفع حظر <code>{tid}</code>")
            send_message(tid, "✅ تم رفع حظرك! يمكنك استخدام البوت الآن.")
        else:
            send_message(chat_id, f"⚠️ المستخدم <code>{tid}</code> غير محظور.")

    elif step_name == 'admin_send_id':
        if not text.isdigit():
            send_message(chat_id, "❌ آيدي غير صالح، أرسل الآيدي فقط:")
            return
        set_step(user_id, 'admin_send_msg', {'target': int(text)})
        send_message(chat_id, f"✏️ أرسل الآن الرسالة للمستخدم <code>{text}</code>:")

    elif step_name == 'admin_send_msg':
        target = step.get('data', {}).get('target', 0)
        clear_step(user_id)
        if not target:
            send_message(chat_id, "❌ حدث خطأ.")
            return
        result = send_message(target, f"📩 <b>رسالة من الإدارة:</b>\n\n{text}")
        if result:
            send_message(chat_id, f"✅ تم الإرسال للمستخدم <code>{target}</code>")
        else:
            send_message(chat_id, f"❌ فشل الإرسال للمستخدم <code>{target}</code>")

    else:
        clear_step(user_id)
        send_message(chat_id, "⚠️ خطوة غير معروفة، تم الإلغاء.")

# ════════════════════════════════════════════════════════════
#  § 4 — معالجة Callback Queries
# ════════════════════════════════════════════════════════════

def handle_callback(chat_id: int, user_id: int, data: str, callback_id: str, message_id: int, first_name: str):
    """المعالج الرئيسي للـ Callbacks"""
    answer_callback(callback_id)

    # ─── القوائم ─────────────────────────────────────────
    if data == 'main_menu':
        clear_step(user_id)
        edit_message(chat_id, message_id, welcome_text(first_name), main_menu())

    elif data == 'menu_tools':
        edit_message(chat_id, message_id, "🔧 <b>أدوات الشبكة</b>\n\nاختر الأداة:", tools_menu())

    elif data == 'menu_info':
        edit_message(chat_id, message_id, info_text(), back_main())

    elif data == 'menu_help':
        edit_message(chat_id, message_id, help_text(), back_main())

    elif data == 'menu_stats':
        edit_message(chat_id, message_id, stats_text(), back_main())

    # ─── الأدوات ─────────────────────────────────────────
    elif data == 'tool_ip':
        set_step(user_id, 'awaiting_ip')
        edit_message(chat_id, message_id,
            "🌍 <b>فحص IP</b>\n\n"
            "أرسل عنوان IP المراد فحصه:\n\n"
            "مثال: <code>8.8.8.8</code>\n\n"
            "<i>أرسل /cancel للإلغاء</i>",
            cancel_btn()
        )

    elif data == 'tool_dns':
        set_step(user_id, 'awaiting_dns')
        edit_message(chat_id, message_id,
            "🔍 <b>DNS Lookup</b>\n\n"
            "أرسل النطاق:\n\n"
            "مثال: <code>google.com</code>\n\n"
            "<i>أرسل /cancel للإلغاء</i>",
            cancel_btn()
        )

    elif data == 'tool_whois':
        set_step(user_id, 'awaiting_whois')
        edit_message(chat_id, message_id,
            "📋 <b>Whois Lookup</b>\n\n"
            "أرسل النطاق:\n\n"
            "مثال: <code>google.com</code>\n\n"
            "<i>أرسل /cancel للإلغاء</i>",
            cancel_btn()
        )

    elif data == 'tool_domain':
        set_step(user_id, 'awaiting_domain')
        edit_message(chat_id, message_id,
            "🔄 <b>Domain → IP</b>\n\n"
            "أرسل النطاق:\n\n"
            "مثال: <code>telegram.org</code>\n\n"
            "<i>أرسل /cancel للإلغاء</i>",
            cancel_btn()
        )

    elif data == 'tool_ping':
        set_step(user_id, 'awaiting_ping')
        edit_message(chat_id, message_id,
            "📡 <b>Ping</b>\n\n"
            "أرسل IP أو نطاق:\n\n"
            "مثال: <code>8.8.8.8</code> أو <code>google.com</code>\n\n"
            "<i>أرسل /cancel للإلغاء</i>",
            cancel_btn()
        )

    # ─── لوحة الأدمن ─────────────────────────────────────
    elif data == 'admin_panel':
        edit_message(chat_id, message_id, admin_panel_text(), admin_panel())

    elif data == 'admin_stats':
        edit_message(chat_id, message_id, stats_text(), {
            "inline_keyboard": [[{"text": "🔙 العودة", "callback_data": "admin_panel"}]]
        })

    elif data == 'admin_broadcast':
        set_step(user_id, 'admin_broadcast')
        edit_message(chat_id, message_id,
            f"📢 <b>Broadcast</b>\n\n"
            f"أرسل الرسالة التي تريد بثّها:\n\n"
            f"👥 المستخدمون: <b>{count_users()}</b>\n\n"
            f"<i>أرسل /cancel للإلغاء</i>",
            admin_cancel()
        )

    elif data == 'admin_ban':
        set_step(user_id, 'admin_ban_id')
        edit_message(chat_id, message_id,
            "🚫 <b>حظر مستخدم</b>\n\nأرسل الآيدي الرقمي:",
            admin_cancel()
        )

    elif data == 'admin_unban':
        set_step(user_id, 'admin_unban_id')
        edit_message(chat_id, message_id,
            "✅ <b>فك حظر</b>\n\nأرسل الآيدي الرقمي:",
            admin_cancel()
        )

    elif data == 'admin_send':
        set_step(user_id, 'admin_send_id')
        edit_message(chat_id, message_id,
            "✉️ <b>رسالة خاصة</b>\n\nأرسل الآيدي الرقمي أولاً:",
            admin_cancel()
        )

    elif data == 'admin_users_list':
        users = get_users()
        count = len(users)
        last10 = users[-10:]
        text = f"👥 <b>المستخدمون ({count})</b>\n━━━━━━━━━━━━━━━━\n"
        text += "\n".join(f"  • <code>{u}</code>" for u in last10)
        edit_message(chat_id, message_id, text, {
            "inline_keyboard": [[{"text": "🔙 العودة", "callback_data": "admin_panel"}]]
        })

    elif data == 'admin_banned_list':
        banned = get_banned()
        count  = len(banned)
        text = f"🚫 <b>المحظورون ({count})</b>\n━━━━━━━━━━━━━━━━\n"
        if banned:
            text += "\n".join(f"  • <code>{u}</code>" for u in banned[:20])
        else:
            text += "✅ لا يوجد محظورون."
        edit_message(chat_id, message_id, text, {
            "inline_keyboard": [[{"text": "🔙 العودة", "callback_data": "admin_panel"}]]
        })

    elif data == 'check_subscription':
        from config import CHANNEL_USERNAME
        member = get_chat_member(CHANNEL_USERNAME, user_id)
        if member and member.get('status') in ['member', 'administrator', 'creator']:
            answer_callback(callback_id, '✅ تم التحقق! مرحباً بك.')
            delete_message(chat_id, message_id)
            send_message(chat_id, welcome_text(first_name), main_menu())
        else:
            answer_callback(callback_id, '❌ لم تشترك بعد!', True)
