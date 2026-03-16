"""
تشغيل هذا الملف مرة واحدة لتفعيل الـ Webhook
python set_webhook.py https://your-app.up.railway.app
"""
import sys
import requests
from config import BOT_TOKEN

if len(sys.argv) < 2:
    print("الاستخدام: python set_webhook.py https://your-domain.com")
    sys.exit(1)

url = sys.argv[1].rstrip('/')
webhook_url = f"{url}/{BOT_TOKEN}"

r = requests.post(
    f"https://api.telegram.org/bot{BOT_TOKEN}/setWebhook",
    json={
        'url': webhook_url,
        'allowed_updates': ['message', 'callback_query'],
        'drop_pending_updates': True,
    }
)
print(r.json())
