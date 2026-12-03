# Render deployment

Use the existing Docker web service. Render supplies PORT; the application opens
its HTTP endpoint only after the Telegram session and database startup checks.

Set API_ID, API_HASH, BOT_TOKEN, ADMINS, CHANNELS, LOG_CHANNEL and DATABASE_URI
(or POSTGRES_URI) in the Render service environment. A MongoDB DATABASE_URL can
also be used if DATABASE_URI is unset. Optionally set DATABASE_NAME and the
PM_SEARCH_GROUP_LINK for your own Telegram group. The bot must have the required
permissions on the channels you configure. Do not commit these values or put
them in Docker build arguments.

The default deployment does not ping the upstream service or use its file
channels. Only index or share media you own or have permission to distribute.

The Dockerfile installs requirements.lock. Regenerate and test the lock against
Python 3.10 on Linux when changing requirements.txt, e.g.:

    uv pip compile --python-version 3.10 requirements.txt -o requirements.lock
    uv pip sync requirements.lock
    uv pip check
    python tests/render_smoke.py

The smoke test uses dummy values and mocks external services. After a live
deploy, send /start to your own bot and test searching an authorized sample
in a group linked to the bot.
