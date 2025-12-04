# راهنمای اجرای خودکار ربات تلگرام

این راهنما به شما کمک می‌کند ربات تلگرام را به صورت دائمی و خودکار اجرا کنید.

## روش 1: استفاده از Windows Task Scheduler (پیشنهادی)

این روش ربات را به صورت خودکار هنگام راه‌اندازی ویندوز شروع می‌کند.

### مراحل:

1. **Task Scheduler را باز کنید:**
   - کلید `Win + R` را فشار دهید
   - `taskschd.msc` را تایپ کنید و Enter بزنید

2. **Task جدید ایجاد کنید:**
   - روی "Create Basic Task" کلیک کنید
   - نام: "Telegram Calendar Bot"
   - توضیحات: "Startet den Telegram Bot automatisch"

3. **Trigger تنظیم کنید:**
   - "When the computer starts" را انتخاب کنید

4. **Action تنظیم کنید:**
   - "Start a program" را انتخاب کنید
   - Program/script: مسیر کامل به `pythonw.exe` (مثلاً: `C:\Python312\pythonw.exe`)
   - Add arguments: `bot_telegram.py`
   - Start in: مسیر پروژه (مثلاً: `C:\Users\mirae\google-calendar-voice-agent`)

5. **تنظیمات اضافی:**
   - در تب "Settings":
     - ✅ "Run task as soon as possible after a scheduled start is missed"
     - ✅ "If the task fails, restart every: 1 minute"
     - Maximum restart attempts: 3

6. **ذخیره کنید**

---

## روش 2: استفاده از NSSM (Windows Service)

این روش ربات را به عنوان یک Windows Service نصب می‌کند.

### نصب NSSM:

1. از [NSSM Website](https://nssm.cc/download) دانلود کنید
2. فایل را extract کنید
3. `nssm.exe` را در یک پوشه مناسب قرار دهید (مثلاً `C:\nssm`)

### نصب Service:

```batch
# در Command Prompt (als Administrator)
cd C:\nssm
nssm install TelegramBot "C:\Python312\pythonw.exe" "C:\Users\mirae\google-calendar-voice-agent\bot_telegram.py"
nssm set TelegramBot AppDirectory "C:\Users\mirae\google-calendar-voice-agent"
nssm set TelegramBot Description "Telegram Calendar Bot Service"
nssm start TelegramBot
```

### مدیریت Service:

```batch
# Service starten
nssm start TelegramBot

# Service stoppen
nssm stop TelegramBot

# Service entfernen
nssm remove TelegramBot confirm
```

---

## روش 3: استفاده از PM2 (اگر Node.js نصب باشد)

PM2 یک Process Manager است که می‌تواند Python scripts را هم مدیریت کند.

### نصب PM2:

```bash
npm install -g pm2
```

### نصب PM2 برای Python:

```bash
pip install pm2
```

### استفاده:

```bash
# Bot starten
pm2 start bot_telegram.py --name telegram-bot --interpreter python

# Bot automatisch beim Start starten
pm2 startup
pm2 save

# Bot stoppen
pm2 stop telegram-bot

# Status anzeigen
pm2 status

# Logs anzeigen
pm2 logs telegram-bot
```

---

## روش 4: استفاده از Batch Scripts (ساده‌ترین)

### شروع Bot:

فایل `start_bot_background.bat` را اجرا کنید (دوبار کلیک کنید)

### توقف Bot:

فایل `stop_bot.bat` را اجرا کنید

### اضافه کردن به Startup:

1. کلید `Win + R` را فشار دهید
2. `shell:startup` را تایپ کنید و Enter بزنید
3. یک Shortcut از `start_bot_background.bat` در این پوشه ایجاد کنید

---

## روش 5: استفاده از systemd (Linux)

اگر از Linux استفاده می‌کنید:

### ایجاد Service File:

```bash
sudo nano /etc/systemd/system/telegram-bot.service
```

### محتوای فایل:

```ini
[Unit]
Description=Telegram Calendar Bot
After=network.target

[Service]
Type=simple
User=your_username
WorkingDirectory=/path/to/google-calendar-voice-agent
ExecStart=/usr/bin/python3 /path/to/google-calendar-voice-agent/bot_telegram.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

### فعال‌سازی:

```bash
sudo systemctl daemon-reload
sudo systemctl enable telegram-bot
sudo systemctl start telegram-bot
sudo systemctl status telegram-bot
```

---

## بررسی وضعیت Bot

### Windows:

```batch
# Pruefen ob Bot laeuft
tasklist | findstr python

# Logs anzeigen (wenn als Service)
# Logs befinden sich normalerweise in:
# C:\Windows\System32\LogFiles
```

### Linux:

```bash
# Status anzeigen
sudo systemctl status telegram-bot

# Logs anzeigen
sudo journalctl -u telegram-bot -f
```

---

## عیب‌یابی

### Bot startet nicht automatisch:

1. بررسی کنید که مسیرها درست هستند
2. بررسی کنید که Python در PATH است
3. بررسی کنید که فایل `.env` موجود است
4. Logs را بررسی کنید

### Bot stoppt nach einiger Zeit:

1. بررسی کنید که `TELEGRAM_BOT_TOKEN` درست است
2. بررسی کنید که اینترنت متصل است
3. بررسی کنید که API Keys معتبر هستند
4. Logs را بررسی کنید

### Bot antwortet nicht:

1. بررسی کنید که Bot läuft (tasklist)
2. بررسی کنید که Token درست است
3. در Telegram Bot starten (`/start`)
4. Logs را بررسی کنید

---

## پیشنهاد

برای استفاده شخصی، **روش 1 (Task Scheduler)** ساده‌ترین و قابل اعتمادترین روش است.

برای استفاده در production، **روش 2 (NSSM)** یا **روش 3 (PM2)** بهتر است.

---

## نکات مهم

1. **امنیت**: مطمئن شوید که فایل `.env` محافظت شده است
2. **Logs**: Logs را به صورت منظم بررسی کنید
3. **Backup**: از تنظیمات و Token خود backup بگیرید
4. **Updates**: Bot را به صورت منظم به‌روزرسانی کنید

