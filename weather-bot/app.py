import asyncio
import logging

from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes, MessageHandler, filters

from config import BOT_TOKEN
from geocoder import GeocodingError, get_coordinates
from weather import WeatherError, get_current_weather

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text(
        "سلام! نام یک شهر را ارسال کنید تا آب‌وهوای فعلی آن را نمایش بدهم.\n"
        "مثال: Tehran"
    )


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text(
        "فقط نام شهر را بفرستید.\n"
        "مثال: Shiraz\n"
        "همچنین می‌توانید از دستور /weather تهران استفاده کنید."
    )


async def weather_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    city = " ".join(context.args).strip()
    if not city:
        await update.message.reply_text("نام شهر را بعد از /weather بنویسید.")
        return
    await send_weather(update, city)


async def handle_city(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not update.message or not update.message.text:
        return
    city = update.message.text.strip()
    if city.startswith("/"):
        return
    await send_weather(update, city)


async def send_weather(update: Update, city: str) -> None:
    status_message = await update.message.reply_text("در حال دریافت اطلاعات... لطفاً صبر کنید.")

    try:
        location = await asyncio.to_thread(get_coordinates, city)
        weather = await asyncio.to_thread(get_current_weather, location.latitude, location.longitude)
    except GeocodingError as exc:
        await status_message.edit_text(f"خطا در یافتن شهر: {exc}")
        return
    except WeatherError as exc:
        await status_message.edit_text(f"خطا در دریافت آب‌وهوا: {exc}")
        return
    except Exception:
        logger.exception("Unexpected error while handling city %s", city)
        await status_message.edit_text("خطای غیرمنتظره رخ داد. لطفاً دوباره تلاش کنید.")
        return

    result = (
        f"🌍 شهر: {location.name}\n"
        f"📍 مختصات: {location.latitude:.2f}, {location.longitude:.2f}\n"
        f"🌡 دما: {weather.temperature:.1f}°C\n"
        f"💧 رطوبت: {weather.humidity:.0f}%\n"
        f"💨 سرعت باد: {weather.wind_speed:.1f} km/h\n"
        f"☁ وضعیت: {weather.description}"
    )
    await status_message.edit_text(result)


def main() -> None:
    if not BOT_TOKEN:
        raise SystemExit("BOT_TOKEN تنظیم نشده است.")

    application = ApplicationBuilder().token(BOT_TOKEN).build()
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(CommandHandler("weather", weather_command))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_city))

    logger.info("Bot is starting...")
    
    application.run_polling()


if __name__ == "__main__":
    main()