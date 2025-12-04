# راهنمای راه‌اندازی ربات تلگرام

این راهنما به شما کمک می‌کند ربات تلگرام را برای Google Calendar Voice Agent راه‌اندازی کنید.

## مرحله 1: ایجاد ربات در تلگرام

1. در تلگرام به [@BotFather](https://t.me/BotFather) پیام دهید
2. دستور `/newbot` را ارسال کنید
3. یک نام برای ربات خود انتخاب کنید (مثلاً: "My Calendar Assistant")
4. یک username برای ربات انتخاب کنید (باید به `bot` ختم شود، مثلاً: `my_calendar_bot`)
5. BotFather یک **Token** به شما می‌دهد - آن را کپی کنید

مثال Token:
```
1234567890:ABCdefGHIjklMNOpqrsTUVwxyz
```

## مرحله 2: نصب وابستگی‌ها

```bash
pip install python-telegram-bot
```

یا از فایل requirements:
```bash
pip install -r requirements_simple.txt
```

## مرحله 3: تنظیم Token در .env

فایل `.env` را باز کنید و این خط را اضافه کنید:

```env
TELEGRAM_BOT_TOKEN=your_token_here
```

مثال:
```env
TELEGRAM_BOT_TOKEN=1234567890:ABCdefGHIjklMNOpqrsTUVwxyz
```

## مرحله 4: اجرای ربات

```bash
python bot_telegram.py
```

اگر همه چیز درست باشد، پیام زیر را می‌بینید:
```
🤖 Telegram Bot wird gestartet...
Druecken Sie Ctrl+C zum Beenden
```

## مرحله 5: استفاده از ربات

1. در تلگرام به ربات خود پیام دهید (username ربات را جستجو کنید)
2. دستور `/start` را ارسال کنید
3. می‌توانید:
   - **متن** ارسال کنید
   - **صدا** ارسال کنید (voice message)
   - **فایل صوتی** ارسال کنید

## دستورات موجود

- `/start` - شروع ربات و نمایش پیام خوش‌آمدگویی
- `/help` - نمایش راهنما
- `/reset` - ریست کردن گفتگو و شروع مجدد

## مثال استفاده

### ایجاد رویداد:
```
Erstelle einen Termin fuer morgen um 15 Uhr mit Anna
```

### بررسی زمان خالی:
```
Wann habe ich morgen Zeit?
```

### به‌روزرسانی رویداد:
```
Aendere den Termin morgen auf 16 Uhr
```

## ویژگی‌ها

✅ پشتیبانی از متن و صدا
✅ تبدیل خودکار صدا به متن با Whisper
✅ تبدیل پاسخ به صدا با Cartesia (اختیاری)
✅ مدیریت جلسات جداگانه برای هر کاربر
✅ تمام قابلیت‌های مدیریت تقویم

## عیب‌یابی

### مشکل: "TELEGRAM_BOT_TOKEN ist nicht gesetzt"
- مطمئن شوید که Token را در فایل `.env` اضافه کرده‌اید
- نام متغیر باید دقیقاً `TELEGRAM_BOT_TOKEN` باشد

### مشکل: "python-telegram-bot ist nicht installiert"
```bash
pip install python-telegram-bot
```

### مشکل: ربات پاسخ نمی‌دهد
- بررسی کنید که ربات را در تلگرام start کرده‌اید
- مطمئن شوید که برنامه در حال اجرا است
- لاگ‌های خطا را بررسی کنید

### مشکل: صدا کار نمی‌کند
- مطمئن شوید که `CARTESIA_API_KEY` در `.env` تنظیم شده است
- بررسی کنید که فایل صوتی به درستی دانلود می‌شود

## نکات مهم

1. **امنیت**: هرگز Token را در کد قرار ندهید - همیشه از `.env` استفاده کنید
2. **محدودیت‌ها**: Telegram API محدودیت‌هایی دارد - برای استفاده حرفه‌ای از webhook استفاده کنید
3. **مقیاس‌پذیری**: این نسخه برای استفاده شخصی مناسب است. برای استفاده تجاری، از webhook و دیتابیس استفاده کنید

## ارتقا به Webhook (اختیاری)

برای استفاده در production، می‌توانید از webhook استفاده کنید:

```python
# در bot_telegram.py
application.run_webhook(
    listen="0.0.0.0",
    port=8443,
    url_path=TELEGRAM_BOT_TOKEN,
    webhook_url=f"https://yourdomain.com/{TELEGRAM_BOT_TOKEN}"
)
```

## پشتیبانی

اگر مشکلی پیش آمد، بررسی کنید:
1. لاگ‌های برنامه
2. تنظیمات `.env`
3. اتصال اینترنت
4. اعتبار Token

