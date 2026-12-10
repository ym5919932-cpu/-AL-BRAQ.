# -*- coding: utf-8 -*-
import os

SITE_NAME = "برق"
SECRET_KEY = os.environ.get("SECRET_KEY") or os.urandom(32).hex()
DB_PATH = os.environ.get("DB_PATH", "barq.db")

# رابط Webhook من ديسكورد (اختياري) لإشعارات الطلبات
DISCORD_WEBHOOK = os.environ.get("DISCORD_WEBHOOK", "https://discord.com/api/webhooks/1580551052388728862/wksko4p3-zntxs3O2cd45QHl_kW8pVND3zAnDB885pmMP0l-QLUwPvwnfjj5wkE2rrJz")

# الإدارة: اسم الدخول -> (الاسم الظاهر، الرتبة، كلمة السر)
# غيّر كلمات السر قبل النشر!
STAFF = {
    "abu_barq":  {"name": "أبو برق",  "role": "الحاكم",       "password": os.environ.get("PASS_BARQ",  "barq123")},
    "abu_fahad": {"name": "أبو فهد", "role": "نائب الحاكم", "password": os.environ.get("PASS_FAHAD", "fahad123")},
    "abu_hamad": {"name": "أبو حمد", "role": "نائب الحاكم", "password": os.environ.get("PASS_HAMAD", "hamad123")},
}

# رابط ديسكورد برق (الاختصار cxx) - يظهر للمتقدم بعد إرسال الطلب
DISCORD_INVITE = os.environ.get("DISCORD_INVITE", "https://discord.gg/cxx")

# فيديو شرح الدخول: ضع رابط التضمين من يوتيوب (مثال: https://www.youtube.com/embed/XXXXXXXX)
# أو رابط ملف mp4 مباشر، أو اتركه فارغاً وسيظهر مكان الفيديو فاضي
HOWTO_VIDEO = os.environ.get("HOWTO_VIDEO", "https://www.tiktok.com/@mt_518_rt/video/7713815083402480916?is_from_webapp=1&sender_device=pc&web_id=7649102734814266888")
