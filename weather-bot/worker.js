const NOMINATIM_URL = "https://nominatim.openstreetmap.org/search";
const OPEN_METEO_URL = "https://api.open-meteo.com/v1/forecast";

const WEATHER_CODES = {
  0: "آسمان صاف",
  1: "عمدتاً صاف",
  2: "نیمه‌ابری",
  3: "ابری",
  45: "مه",
  48: "مه یخ‌زده",
  51: "نم‌نم باران سبک",
  53: "نم‌نم باران متوسط",
  55: "نم‌نم باران شدید",
  56: "نم‌نم یخ‌زده سبک",
  57: "نم‌نم یخ‌زده شدید",
  61: "باران خفیف",
  63: "باران متوسط",
  65: "باران شدید",
  66: "باران یخ‌زده سبک",
  67: "باران یخ‌زده شدید",
  71: "برف خفیف",
  73: "برف متوسط",
  75: "برف شدید",
  77: "دانه برف",
  80: "رگبار خفیف",
  81: "رگبار متوسط",
  82: "رگبار شدید",
  85: "رگبار برفی خفیف",
  86: "رگبار برفی شدید",
  95: "رعدوبرق",
  96: "رعدوبرق همراه تگرگ خفیف",
  99: "رعدوبرق همراه تگرگ شدید",
};

export default {
  async fetch(request, env) {
    if (request.method === "GET") {
      return new Response("weather-bot worker is running", {
        headers: { "content-type": "text/plain; charset=utf-8" },
      });
    }

    if (request.method !== "POST") {
      return new Response("Method Not Allowed", { status: 405 });
    }

    const secretToken = request.headers.get("x-telegram-bot-api-secret-token");
    if (env.WEBHOOK_SECRET && secretToken !== env.WEBHOOK_SECRET) {
      return new Response("Forbidden", { status: 403 });
    }

    const update = await request.json();
    const message = update?.message;
    const text = message?.text?.trim();
    const chatId = message?.chat?.id;

    if (!chatId || !text || text.startsWith("/")) {
      return Response.json({ ok: true });
    }

    try {
      const location = await getCoordinates(text, env);
      const weather = await getCurrentWeather(location.latitude, location.longitude);
      await sendTelegramMessage(env, chatId, formatWeather(location, weather));
    } catch (error) {
      await sendTelegramMessage(env, chatId, `خطا: ${error.message || "خطای نامشخص"}`);
    }

    return Response.json({ ok: true });
  },
};

async function getCoordinates(cityName, env) {
  const url = new URL(NOMINATIM_URL);
  url.searchParams.set("q", cityName);
  url.searchParams.set("format", "jsonv2");
  url.searchParams.set("limit", "1");

  const response = await fetch(url, {
    headers: {
      "User-Agent": env.USER_AGENT || "weather-bot/1.0 (cloudflare workers)",
    },
  });

  if (!response.ok) {
    throw new Error("خطا در ارتباط با سرویس geocoding");
  }

  const results = await response.json();
  if (!Array.isArray(results) || results.length === 0) {
    throw new Error("شهر موردنظر پیدا نشد");
  }

  const item = results[0];
  return {
    name: item.display_name || cityName,
    latitude: Number(item.lat),
    longitude: Number(item.lon),
  };
}

async function getCurrentWeather(latitude, longitude) {
  const url = new URL(OPEN_METEO_URL);
  url.searchParams.set("latitude", String(latitude));
  url.searchParams.set("longitude", String(longitude));
  url.searchParams.set("current", "temperature_2m,relative_humidity_2m,wind_speed_10m,weather_code");
  url.searchParams.set("timezone", "auto");

  const response = await fetch(url);
  if (!response.ok) {
    throw new Error("خطا در ارتباط با سرویس آب‌وهوا");
  }

  const payload = await response.json();
  const current = payload.current;
  if (!current) {
    throw new Error("اطلاعات آب‌وهوا در دسترس نیست");
  }

  const weatherCode = Number(current.weather_code ?? -1);
  return {
    temperature: Number(current.temperature_2m),
    humidity: Number(current.relative_humidity_2m),
    windSpeed: Number(current.wind_speed_10m),
    description: WEATHER_CODES[weatherCode] || "نامشخص",
  };
}

async function sendTelegramMessage(env, chatId, text) {
  if (!env.BOT_TOKEN) {
    throw new Error("BOT_TOKEN is not configured");
  }

  const response = await fetch(`https://api.telegram.org/bot${env.BOT_TOKEN}/sendMessage`, {
    method: "POST",
    headers: { "content-type": "application/json" },
    body: JSON.stringify({
      chat_id: chatId,
      text,
    }),
  });

  if (!response.ok) {
    throw new Error("ارسال پیام به تلگرام ناموفق بود");
  }
}

function formatWeather(location, weather) {
  return [
    `🌍 شهر: ${location.name}`,
    `📍 مختصات: ${location.latitude.toFixed(2)}, ${location.longitude.toFixed(2)}`,
    `🌡 دما: ${weather.temperature.toFixed(1)}°C`,
    `💧 رطوبت: ${weather.humidity.toFixed(0)}%`,
    `💨 سرعت باد: ${weather.windSpeed.toFixed(1)} km/h`,
    `☁ وضعیت: ${weather.description}`,
  ].join("\n");
}
