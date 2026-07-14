# ربات تلگرام نمایش آب‌وهوا

این پروژه یک ربات تلگرام ساده و قابل ارائه برای دانشگاه است که نام یک شهر را از کاربر می‌گیرد، مختصات آن را از Nominatim دریافت می‌کند و سپس آب‌وهوای فعلی را از Open-Meteo نمایش می‌دهد.

اگر قصد استقرار روی Cloudflare Workers را دارید، از فایل‌های [worker.js](worker.js)، [wrangler.toml](wrangler.toml) و [README-cloudflare.md](README-cloudflare.md) استفاده کنید. نسخه Python برای اجرا به‌صورت لوکال یا روی هاست‌های سازگار با Python نگه داشته شده است.

## فناوری‌ها

- Python
- python-telegram-bot
- requests
- Telegram Bot API
- Nominatim API
- Open-Meteo API
- Render

## ساختار پروژه

- `app.py` برنامه اصلی ربات
- `geocoder.py` تبدیل نام شهر به مختصات
- `weather.py` دریافت اطلاعات آب‌وهوا
- `config.py` تنظیمات و آدرس سرویس‌ها
- `requirements.txt` وابستگی‌ها
- `Procfile` دستور اجرای برنامه در Render
- `render.yaml` تنظیمات استقرار

## اجرا به صورت محلی

1. یک Bot Token از BotFather بگیرید.
2. فایل `.env` را بسازید و مقدار `BOT_TOKEN` را داخل آن بگذارید.
3. وابستگی‌ها را نصب کنید:

```bash
pip install -r requirements.txt
```

4. برنامه را اجرا کنید:

```bash
python app.py
```

## استقرار در Render

- نوع سرویس در این پروژه `worker` در نظر گرفته شده است.
- `BOT_TOKEN` را در Environment Variables تنظیم کنید.
- Render به صورت دائمی برنامه را اجرا می‌کند و ربات آنلاین می‌ماند.

## نمونه استفاده

کاربر:

```text
Tehran
```

پاسخ ربات:

```text
🌍 شهر: Tehran
📍 مختصات: ...
🌡 دما: 33.0°C
💧 رطوبت: 18%
💨 سرعت باد: 15.0 km/h
☁ وضعیت: آسمان صاف
```
