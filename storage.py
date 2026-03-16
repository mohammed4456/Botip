# ============================================================
#  storage.py — نظام التخزين بالملفات (بدل قاعدة البيانات)
#  يتعامل مع: users.txt, banned.txt, spam.json, steps.json, stats.json
# ============================================================

import os
import json
import time
from config import *

# ════════════════════════════════════════════════════════════
#  § 1 — تهيئة الملفات عند أول تشغيل
# ════════════════════════════════════════════════════════════

def init_storage():
    """إنشاء المجلدات والملفات عند أول تشغيل"""
    os.makedirs(DATA_DIR, exist_ok=True)

    for f in [USERS_FILE, BANNED_FILE]:
        if not os.path.exists(f):
            open(f, 'w').close()

    for f in [SPAM_FILE, STEPS_FILE, STATS_FILE]:
        if not os.path.exists(f):
            with open(f, 'w') as fp:
                json.dump({}, fp)

# ════════════════════════════════════════════════════════════
#  § 2 — إدارة المستخدمين (users.txt)
# ════════════════════════════════════════════════════════════

def get_users() -> list:
    """قراءة جميع المستخدمين"""
    try:
        with open(USERS_FILE, 'r') as f:
            lines = f.read().strip().split('\n')
        return list(set([l.strip() for l in lines if l.strip()]))
    except:
        return []

def save_user(user_id: int) -> bool:
    """حفظ مستخدم جديد — يعيد True إذا كان جديداً"""
    users = get_users()
    if str(user_id) in users:
        return False
    with open(USERS_FILE, 'a') as f:
        f.write(f"{user_id}\n")
    update_stat('new_today')
    return True

def count_users() -> int:
    """عدد المستخدمين الكلي"""
    return len(get_users())

def user_exists(user_id: int) -> bool:
    return str(user_id) in get_users()

# ════════════════════════════════════════════════════════════
#  § 3 — نظام الحظر (banned.txt)
# ════════════════════════════════════════════════════════════

def get_banned() -> list:
    """قراءة قائمة المحظورين"""
    try:
        with open(BANNED_FILE, 'r') as f:
            lines = f.read().strip().split('\n')
        return list(set([l.strip() for l in lines if l.strip()]))
    except:
        return []

def ban_user(user_id: int) -> bool:
    """حظر مستخدم"""
    banned = get_banned()
    if str(user_id) in banned:
        return False
    with open(BANNED_FILE, 'a') as f:
        f.write(f"{user_id}\n")
    return True

def unban_user(user_id: int) -> bool:
    """فك حظر مستخدم"""
    banned = get_banned()
    if str(user_id) not in banned:
        return False
    banned.remove(str(user_id))
    with open(BANNED_FILE, 'w') as f:
        f.write('\n'.join(banned) + ('\n' if banned else ''))
    return True

def is_banned(user_id: int) -> bool:
    return str(user_id) in get_banned()

# ════════════════════════════════════════════════════════════
#  § 4 — Anti-Spam
# ════════════════════════════════════════════════════════════

def read_spam() -> dict:
    try:
        with open(SPAM_FILE, 'r') as f:
            return json.load(f)
    except:
        return {}

def write_spam(data: dict):
    with open(SPAM_FILE, 'w') as f:
        json.dump(data, f, indent=2)

def check_spam(user_id: int) -> bool:
    """
    يعيد True إذا الطلب مسموح
    يعيد False إذا تجاوز الحد (سبام)
    """
    data = read_spam()
    now  = time.time()
    key  = str(user_id)

    if key not in data:
        data[key] = {'count': 1, 'time': now}
        write_spam(data)
        return True

    entry = data[key]

    # انتهت الفترة → إعادة ضبط
    if now - entry['time'] > SPAM_SECONDS:
        data[key] = {'count': 1, 'time': now}
        write_spam(data)
        return True

    # تجاوز الحد
    if entry['count'] >= SPAM_LIMIT:
        return False

    data[key]['count'] += 1
    write_spam(data)
    return True

# ════════════════════════════════════════════════════════════
#  § 5 — نظام الخطوات (Steps)
# ════════════════════════════════════════════════════════════

def read_steps() -> dict:
    try:
        with open(STEPS_FILE, 'r') as f:
            return json.load(f)
    except:
        return {}

def write_steps(data: dict):
    with open(STEPS_FILE, 'w') as f:
        json.dump(data, f, indent=2)

def set_step(user_id: int, step: str, extra: dict = {}):
    """تعيين خطوة للمستخدم"""
    steps = read_steps()
    steps[str(user_id)] = {
        'step': step,
        'data': extra,
        'time': time.time()
    }
    write_steps(steps)

def get_step(user_id: int) -> dict:
    """قراءة الخطوة الحالية"""
    steps = read_steps()
    return steps.get(str(user_id))

def clear_step(user_id: int):
    """حذف خطوة المستخدم"""
    steps = read_steps()
    steps.pop(str(user_id), None)
    write_steps(steps)

# ════════════════════════════════════════════════════════════
#  § 6 — الإحصائيات
# ════════════════════════════════════════════════════════════

def read_stats() -> dict:
    try:
        with open(STATS_FILE, 'r') as f:
            data = json.load(f)
    except:
        data = {}

    from datetime import date
    defaults = {
        'total_requests': 0,
        'new_today':      0,
        'ip_lookups':     0,
        'dns_lookups':    0,
        'whois_lookups':  0,
        'ping_count':     0,
        'domain_count':   0,
        'last_reset':     str(date.today()),
    }
    for k, v in defaults.items():
        if k not in data:
            data[k] = v
    return data

def update_stat(key: str, amount: int = 1):
    """تحديث إحصائية معينة"""
    from datetime import date
    stats = read_stats()

    # إعادة ضبط إحصائية اليوم
    if stats.get('last_reset') != str(date.today()):
        stats['new_today'] = 0
        stats['last_reset'] = str(date.today())

    stats[key] = stats.get(key, 0) + amount
    with open(STATS_FILE, 'w') as f:
        json.dump(stats, f, indent=2)
