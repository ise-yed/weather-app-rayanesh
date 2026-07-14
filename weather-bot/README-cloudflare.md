# Telegram Weather Bot on Cloudflare Workers

This version is designed for Cloudflare Workers and uses a Telegram webhook instead of polling.

## Why the old deploy failed

The previous project was a Python long-running bot. Cloudflare Workers cannot run that architecture directly, and `wrangler deploy` was not finding a Worker entry file or config, so it tried to treat the project like static content.

## Files

- `worker.js` Worker entrypoint
- `wrangler.toml` Worker config

## Environment variables

Set these in Cloudflare:

- `BOT_TOKEN` Telegram bot token
- `WEBHOOK_SECRET` optional shared secret for webhook verification
- `USER_AGENT` optional header for Nominatim

## Deploy

1. Install Wrangler if needed:

```bash
npx wrangler --version
```

2. Deploy:

```bash
npx wrangler deploy
```

3. Copy the Worker URL from the deploy output.

4. Set Telegram webhook:

```bash
curl "https://api.telegram.org/bot<YOUR_BOT_TOKEN>/setWebhook?url=<YOUR_WORKER_URL>"
```

If you set `WEBHOOK_SECRET`, include it when setting the webhook and verify it in your Worker logic.

## Usage

Send a city name like `Tehran` to the bot in Telegram. The Worker will:

- geocode the city using Nominatim
- fetch weather from Open-Meteo
- reply with temperature, humidity, wind speed, and weather description
