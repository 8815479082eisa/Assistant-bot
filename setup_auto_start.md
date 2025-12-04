# راهنمای نصب اجرای خودکار 24 ساعته

## مشکل: ربات در Startup کار نمی‌کند

اگر فایل batch را در Startup قرار داده‌اید اما کار نمی‌کند، از این روش استفاده کنید:

## روش 1: استفاده از Task Scheduler (پیشنهادی - 24 ساعته)

این روش ربات را:
- ✅ هنگام راه‌اندازی سیستم شروع می‌کند
- ✅ اگر crash کرد، خودکار restart می‌کند
- ✅ 24 ساعته کار می‌کند

### مراحل نصب:

1. **Task Scheduler را باز کنید:**
   - کلید `Win + R` را فشار دهید
   - `taskschd.msc` را تایپ کنید و Enter بزنید

2. **Task جدید ایجاد کنید:**
   - در سمت راست، روی "Create Task" کلیک کنید (نه Basic Task)

3. **تب General:**
   - Name: `Telegram Calendar Bot`
   - Description: `Startet den Telegram Bot automatisch`
   - ✅ Run whether user is logged on or not
   - ✅ Run with highest privileges
   - Configure for: `Windows 10` یا `Windows 11`

4. **تب Triggers:**
   - روی "New" کلیک کنید
   - Begin the task: `At startup`
   - ✅ Enabled
   - OK

5. **تب Actions:**
   - روی "New" کلیک کنید
   - Action: `Start a program`
   - Program/script: `C:\Python312\pythonw.exe` (مسیر Python شما)
   - Add arguments: `bot_telegram.py`
   - Start in: `C:\Users\mirae\google-calendar-voice-agent` (مسیر پروژه)

6. **تب Conditions:**
   - ❌ Uncheck "Start the task only if the computer is on AC power"
   - ✅ Check "Wake the computer to run this task" (اختیاری)

7. **تب Settings:**
   - ✅ Allow task to be run on demand
   - ✅ Run task as soon as possible after a scheduled start is missed
   - ✅ If the task fails, restart every: `1 minute`
   - Attempt to restart up to: `3 times`
   - ✅ If the running task does not end when requested, force it to stop

8. **ذخیره کنید:**
   - OK را کلیک کنید
   - ممکن است از شما رمز عبور بخواهد

### اضافه کردن Monitor Task (برای Auto-Restart):

یک Task دیگر برای بررسی و restart ایجاد کنید:

1. **Task جدید:**
   - Name: `Telegram Bot Monitor`

2. **Triggers:**
   - Begin the task: `On a schedule`
   - Repeat task every: `5 minutes`
   - For a duration of: `Indefinitely`

3. **Actions:**
   - Program/script: `C:\Users\mirae\google-calendar-voice-agent\check_and_restart_bot.bat`

4. **Settings:**
   - ✅ If the task fails, restart every: `1 minute`

---

## روش 2: استفاده از NSSM (Windows Service)

این روش ربات را به عنوان یک Windows Service نصب می‌کند که:
- ✅ خودکار شروع می‌شود
- ✅ خودکار restart می‌شود
- ✅ حتی بدون login هم کار می‌کند

### مراحل:

1. **NSSM را دانلود کنید:**
   - از [nssm.cc/download](https://nssm.cc/download) دانلود کنید
   - نسخه 64-bit را انتخاب کنید
   - Extract کنید (مثلاً در `C:\nssm`)

2. **Service نصب کنید:**
   - Command Prompt را **به عنوان Administrator** باز کنید
   - دستورات زیر را اجرا کنید:

```batch
cd C:\nssm\win64
nssm install TelegramBot "C:\Python312\pythonw.exe" "C:\Users\mirae\google-calendar-voice-agent\bot_telegram.py"
nssm set TelegramBot AppDirectory "C:\Users\mirae\google-calendar-voice-agent"
nssm set TelegramBot Description "Telegram Calendar Bot - 24/7 Service"
nssm set TelegramBot Start SERVICE_AUTO_START
nssm set TelegramBot AppStdout "C:\Users\mirae\google-calendar-voice-agent\bot.log"
nssm set TelegramBot AppStderr "C:\Users\mirae\google-calendar-voice-agent\bot_error.log"
nssm set TelegramBot AppRestartDelay 10000
nssm start TelegramBot
```

3. **بررسی:**
   - Services را باز کنید (`services.msc`)
   - "TelegramBot" را پیدا کنید
   - Status باید "Running" باشد

---

## روش 3: استفاده از PM2 (اگر Node.js دارید)

```bash
npm install -g pm2
pm2 start bot_telegram.py --name telegram-bot --interpreter python
pm2 startup
pm2 save
```

---

## بررسی و عیب‌یابی

### بررسی اینکه Bot läuft:

```batch
tasklist | findstr python
```

یا:

```batch
wmic process where "name='python.exe' and commandline like '%%bot_telegram.py%%'" get processid,commandline
```

### بررسی Logs:

```batch
type bot.log
type bot_error.log
```

### اگر Bot nicht läuft:

1. بررسی کنید که Python نصب شده است
2. بررسی کنید که فایل `.env` موجود است
3. بررسی کنید که `TELEGRAM_BOT_TOKEN` تنظیم شده است
4. Logs را بررسی کنید

---

## نکته مهم

**وقتی سیستم خاموش است، هیچ برنامه‌ای نمی‌تواند اجرا شود!**

اگر می‌خواهید ربات 24/7 کار کند:
- سیستم باید همیشه روشن باشد
- یا از یک سرور/رایانه همیشه روشن استفاده کنید
- یا از یک VPS/Cloud Server استفاده کنید

