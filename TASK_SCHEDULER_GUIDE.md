# راهنمای کامل پر کردن Task Scheduler

## تب General (که الان باز است):

1. **Name:** `Telegram Calendar Bot` ✅ (قبلاً پر شده)

2. **Security Options:**
   - ✅ **"Run whether user is logged on or not"** را انتخاب کنید (نه "Run only when user is logged on")
   - ✅ **"Run with highest privileges"** را تیک بزنید

3. **Configure for:** 
   - از dropdown انتخاب کنید: **"Windows 10"** یا **"Windows 11"** (بسته به سیستم شما)

4. **Description (اختیاری):**
   - می‌توانید بنویسید: `Startet den Telegram Bot automatisch beim Systemstart`

---

## تب Triggers (دکمه Triggers را کلیک کنید):

1. روی دکمه **"New..."** کلیک کنید

2. **Begin the task:** از dropdown انتخاب کنید: **"At startup"**

3. ✅ **Enabled** را تیک بزنید

4. روی **OK** کلیک کنید

---

## تب Actions (دکمه Actions را کلیک کنید):

1. روی دکمه **"New..."** کلیک کنید

2. **Action:** از dropdown انتخاب کنید: **"Start a program"**

3. **Program/script:** مسیر کامل Python را وارد کنید:
   ```
   C:\Python312\pythonw.exe
   ```
   یا اگر Python در مسیر دیگری است:
   ```
   C:\Users\mirae\AppData\Local\Programs\Python\Python312\pythonw.exe
   ```
   برای پیدا کردن مسیر دقیق:
   - Command Prompt باز کنید
   - بنویسید: `where pythonw`
   - مسیر را کپی کنید

4. **Add arguments (optional):** بنویسید:
   ```
   bot_telegram.py
   ```

5. **Start in (optional):** مسیر پروژه را وارد کنید:
   ```
   C:\Users\mirae\google-calendar-voice-agent
   ```

6. روی **OK** کلیک کنید

---

## تب Conditions:

1. ❌ تیک **"Start the task only if the computer is on AC power"** را بردارید (باید خالی باشد)

2. سایر موارد را می‌توانید به همان صورت بگذارید

---

## تب Settings:

1. ✅ **"Allow task to be run on demand"** را تیک بزنید

2. ✅ **"Run task as soon as possible after a scheduled start is missed"** را تیک بزنید

3. ✅ **"If the task fails, restart every:"** را تیک بزنید
   - و مقدار را روی **1 minute** بگذارید

4. **Attempt to restart up to:** مقدار را روی **3** بگذارید

5. ✅ **"If the running task does not end when requested, force it to stop"** را تیک بزنید

6. **Stop the task if it runs longer than:** می‌توانید خالی بگذارید یا مقدار زیاد بگذارید

---

## نهایی:

1. روی دکمه **OK** کلیک کنید

2. ممکن است از شما رمز عبور Windows بخواهد - آن را وارد کنید

3. Task ایجاد می‌شود!

---

## بررسی:

1. در لیست Tasks، "Telegram Calendar Bot" را پیدا کنید
2. Status باید "Ready" باشد
3. می‌توانید با راست کلیک → Run آن را تست کنید

---

## نکته:

اگر می‌خواهید Task را تست کنید:
- راست کلیک روی Task → Run
- بعد از چند ثانیه بررسی کنید که Bot läuft:
  ```batch
  tasklist | findstr python
  ```


