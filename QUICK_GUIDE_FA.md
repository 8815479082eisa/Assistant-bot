# راهنمای سریع پر کردن فرم Task Scheduler

## تب General (که الان باز است):

✅ **این موارد را تغییر دهید:**

1. **Security Options:**
   - دکمه **"Run whether user is logged on or not"** را انتخاب کنید
   - ✅ تیک **"Run with highest privileges"** را بزنید

2. **Configure for:**
   - از dropdown انتخاب کنید: **"Windows 10"** یا **"Windows 11"**

---

## تب Triggers:

1. دکمه **"New..."** را کلیک کنید
2. **Begin the task:** → **"At startup"** را انتخاب کنید
3. ✅ **Enabled** را تیک بزنید
4. **OK**

---

## تب Actions:

1. دکمه **"New..."** را کلیک کنید
2. **Program/script:** 
   ```
   python
   ```
   یا اگر pythonw موجود است:
   ```
   pythonw
   ```

3. **Add arguments:**
   ```
   bot_telegram.py
   ```

4. **Start in:**
   ```
   C:\Users\mirae\google-calendar-voice-agent
   ```

5. **OK**

---

## تب Settings:

✅ این موارد را تیک بزنید:
- ✅ "If the task fails, restart every: **1 minute**"
- ✅ "Attempt to restart up to: **3** times"
- ✅ "If the running task does not end when requested, force it to stop"

---

## نهایی:

**OK** را کلیک کنید و رمز عبور را وارد کنید (اگر خواست).

---

## نکته:

اگر مسیر Python را نمی‌دانید، فایل `find_python_path.bat` را اجرا کنید.


