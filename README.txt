موقع برق - Flask
=================
التشغيل على ويندوز: دبل كليك على run.bat
التشغيل على لينكس/ماك: ./run.sh
ثم افتح: http://127.0.0.1:5000

حسابات الإدارة (غيّر كلمات السر في config.py قبل النشر):
  abu_barq  / barq123   (الحاكم - يقدر يحذف)
  abu_fahad / fahad123  (نائب)
  abu_hamad / hamad123  (نائب)

إشعارات ديسكورد (اختياري): حط رابط Webhook في DISCORD_WEBHOOK داخل config.py
النشر على استضافة (Render / Railway / ...): الأمر  gunicorn app:app

فيديو الشرح: ضع رابطه في HOWTO_VIDEO داخل config.py
رابط ديسكورد برق: DISCORD_INVITE في config.py (الحالي https://discord.gg/cxx)

الجديد: صفحة إنجازات (تضيفها من لوحة الإدارة)، برق متحرك، إشعارات Embed.
على Render حط متغيرات البيئة: SECRET_KEY و DISCORD_WEBHOOK و PASS_BARQ و PASS_FAHAD و PASS_HAMAD
تنبيه: لا ترفع رابط الويبهوك ولا كلمات السر على GitHub.
