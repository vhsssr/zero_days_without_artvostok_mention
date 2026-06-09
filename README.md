# Telegram Bot: Zero Days Without artVostok Mention

This bot tracks mentions of "artVostok" and allows admins to trigger a mass notification when a mention occurs.

## Requirements
- Python 3.8+
- `aiogram`
- `python-dotenv`

## Setup
1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
2. Create/edit the `.env` file in the root directory:
   - `TOKEN`: Your Telegram Bot API Token.
   - `ADMIN_IDS`: A comma-separated list of Telegram User IDs who can trigger the reset.

   Example `.env`:
   ```env
   TOKEN=12345678:ABCDefGhIjKlMnOpQrStUvWxYz
   ADMIN_IDS=123456789,987654321
   ```

## Usage
1. Run the bot:
   ```bash
   python bot.py
   ```
2. Users can register by sending `/start` to the bot.
3. Admins can trigger a mass message by sending `/reset`.

## Message Format
When an admin triggers `/reset`, all subscribers receive:
`0 дней без упоминания artVostok. Предыдущее упоминание было [ДАТА]. Чат прожил без этого [ДНИ] дней.`
