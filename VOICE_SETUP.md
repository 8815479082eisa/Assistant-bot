# راهنمای فعال‌سازی تماس صوتی

برای فعال‌سازی تماس صوتی، دو گزینه دارید:

## گزینه 1: نسخه صوتی ساده (bot_voice_simple.py) - ⭐ پیشنهادی

این نسخه از OpenAI Whisper برای speech-to-text و Cartesia برای text-to-speech استفاده می‌کند.

### نصب وابستگی‌ها:

**1. نصب PyAudio (برای ضبط صدا):**

**Windows:**
```bash
pip install pipwin
pipwin install pyaudio
```

**Linux:**
```bash
sudo apt-get install portaudio19-dev
pip install pyaudio
```

**Mac:**
```bash
brew install portaudio
pip install pyaudio
```

**2. نصب سایر وابستگی‌ها:**
```bash
pip install requests pygame
```

### تنظیمات:

اطمینان حاصل کنید که در فایل `.env` این کلیدها را دارید:
```env
OPENAI_API_KEY=your_key
CARTESIA_API_KEY=your_key  # برای text-to-speech
GOOGLE_CLIENT_ID=your_client_id
GOOGLE_CLIENT_SECRET=your_secret
GOOGLE_REFRESH_TOKEN=your_token
```

### نحوه اجرا:
```bash
python bot_voice_simple.py
```

### استفاده:
1. برنامه را اجرا کنید
2. وقتی برنامه آماده شد، 5 ثانیه صحبت کنید
3. برنامه صدای شما را پردازش می‌کند و پاسخ می‌دهد
4. پاسخ به صورت صوتی پخش می‌شود
5. برای خروج، `Ctrl+C` را فشار دهید

---

## گزینه 2: نسخه با Daily.co (bot.py)

این نسخه از Daily.co برای WebRTC استفاده می‌کند (نیاز به پرداخت 15 یورو دارد).

### تنظیمات:

1. یک حساب Daily.co ایجاد کنید
2. API Key دریافت کنید
3. در فایل `.env` اضافه کنید:
```env
DAILY_API_KEY=your_daily_api_key
```

### نحوه اجرا:
```bash
poetry run python server.py
```

سپس به `http://localhost:7860` بروید.

---

## مقایسه

| ویژگی | bot_voice_simple.py | bot.py (Daily) |
|-------|---------------------|----------------|
| نیاز به Daily.co | ❌ خیر | ✅ بله |
| نیاز به پرداخت | ❌ خیر | ✅ بله (15 یورو) |
| کیفیت صدا | ⭐⭐⭐ خوب | ⭐⭐⭐⭐ عالی |
| راه‌اندازی | ⭐⭐ آسان | ⚠️ نیاز به پرداخت |
| مناسب برای تست | ✅ بله | ⚠️ نیاز به پرداخت |

---

## عیب‌یابی

### مشکل: "PyAudio not found"
- دستورات نصب را دوباره اجرا کنید
- در Windows، ممکن است نیاز به Visual C++ Build Tools داشته باشید

### مشکل: "pygame not found"
```bash
pip install pygame
```

### مشکل: صدا پخش نمی‌شود
- مطمئن شوید که `CARTESIA_API_KEY` در `.env` تنظیم شده است
- بررسی کنید که اسپیکر شما کار می‌کند

### مشکل: میکروفون کار نمی‌کند
- بررسی کنید که میکروفون به سیستم متصل است
- در Windows، تنظیمات Privacy > Microphone را بررسی کنید

---

## نکات مهم

1. **زبان:** به صورت پیش‌فرض زبان انگلیسی است. برای تغییر به آلمانی، در `bot_voice_simple.py` خط 177 را تغییر دهید:
   ```python
   language="de"  # به جای "en"
   ```

2. **مدت زمان ضبط:** به صورت پیش‌فرض 5 ثانیه است. می‌توانید در خط 108 تغییر دهید.

3. **کیفیت صدا:** برای کیفیت بهتر، می‌توانید از Daily.co استفاده کنید (نیاز به پرداخت دارد).

