# ============================================================
#  keyboards.py — جميع أزرار Inline Keyboard
# ============================================================

def main_menu():
    return {
        "inline_keyboard": [
            [
                {"text": "🔧 أدوات الشبكة", "callback_data": "menu_tools"},
                {"text": "ℹ️ المعلومات",    "callback_data": "menu_info"},
            ],
            [
                {"text": "❓ المساعدة",     "callback_data": "menu_help"},
                {"text": "📊 إحصائيات",    "callback_data": "menu_stats"},
            ],
        ]
    }

def tools_menu():
    return {
        "inline_keyboard": [
            [
                {"text": "🌍 فحص IP",      "callback_data": "tool_ip"},
                {"text": "🔍 DNS Lookup",   "callback_data": "tool_dns"},
            ],
            [
                {"text": "📋 Whois",        "callback_data": "tool_whois"},
                {"text": "🔄 Domain → IP",  "callback_data": "tool_domain"},
            ],
            [
                {"text": "📡 Ping",         "callback_data": "tool_ping"},
            ],
            [
                {"text": "🏠 القائمة الرئيسية", "callback_data": "main_menu"},
            ],
        ]
    }

def back_main():
    return {
        "inline_keyboard": [
            [{"text": "🔙 القائمة الرئيسية", "callback_data": "main_menu"}]
        ]
    }

def back_and_retry(tool: str):
    return {
        "inline_keyboard": [
            [{"text": "🔄 مرة أخرى", "callback_data": f"tool_{tool}"}],
            [{"text": "🔙 القائمة الرئيسية", "callback_data": "main_menu"}],
        ]
    }

def cancel_btn():
    return {
        "inline_keyboard": [
            [{"text": "❌ إلغاء", "callback_data": "main_menu"}]
        ]
    }

def admin_panel():
    return {
        "inline_keyboard": [
            [
                {"text": "📊 الإحصائيات",    "callback_data": "admin_stats"},
                {"text": "👥 المستخدمون",    "callback_data": "admin_users_list"},
            ],
            [
                {"text": "📢 Broadcast",     "callback_data": "admin_broadcast"},
                {"text": "✉️ رسالة خاصة",   "callback_data": "admin_send"},
            ],
            [
                {"text": "🚫 حظر مستخدم",   "callback_data": "admin_ban"},
                {"text": "✅ فك الحظر",      "callback_data": "admin_unban"},
            ],
            [
                {"text": "📋 قائمة المحظورين", "callback_data": "admin_banned_list"},
            ],
        ]
    }

def admin_cancel():
    return {
        "inline_keyboard": [
            [{"text": "🔙 إلغاء", "callback_data": "admin_panel"}]
        ]
    }

def join_channel(channel_link: str):
    return {
        "inline_keyboard": [
            [{"text": "📢 اشترك في القناة", "url": channel_link}],
            [{"text": "✅ تحققت من الاشتراك", "callback_data": "check_subscription"}],
        ]
    }
