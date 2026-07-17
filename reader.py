from telethon import TelegramClient,events
from telegram import Bot, InputMediaPhoto
import os 
from dotenv import load_dotenv

load_dotenv("C:/Users/bonas/OneDrive/Desktop/reader.py/.env")

print("TEST:", os.getcwd())
print("API:", os.getenv("API_ID"))
print(os.getenv("API_ID"))

api_id = int(os.getenv("API_ID"))
api_hash = os.getenv("API_HASH")

TOKEN = os.getenv("TOKEN")

SOURCE_CHANNEL = "tiagoxfinds"
MY_CHANNEL = "@bestuniversalfinds"

client = TelegramClient("reader_session", api_id, api_hash)

import re
from telegram.constants import ParseMode

MY_REF = "201391372"


def format_post(text):
    if not text:
        return ""
    
    text = "💯 BEST UNIVERSAL FINDS 💯\n\n" + text

    # Cambia il referral MuleBuy
    text = text.replace("ref=200205434", f"ref={MY_REF}")

    # Elimina qualsiasi riga con Google Spreadsheet
    lines = []
    for line in text.split("\n"):
        if "docs.google.com" in line:
            continue
        if "Best SpreadSheet" in line:
            continue
        lines.append(line)

    text = "\n".join(lines)

    text = text.replace("**", "")

    return text

async def main():
    bot = Bot(TOKEN)

    messages = await client.get_messages(SOURCE_CHANNEL, limit=20)

    # prende l'ultimo post con contenuto
    post = None
    for m in messages:
        if m.media or m.text:
            post = m
            break

    if not post:
        print("Nessun post trovato")
        return

    # CASO ALBUM (più foto)
    if post.grouped_id:

        album = []

        for m in messages:
            if m.grouped_id == post.grouped_id:
                album.append(m)

        album.reverse()

        media = []
        files = []

        for photo in album:
            file = await client.download_media(photo.media)
            files.append(file)

            media.append(
                InputMediaPhoto(
                    media=open(file, "rb"),
                    caption=format_post(photo.text) if photo.text else None, parse_mode=ParseMode.MARKDOWN
                )
            )

        await bot.send_media_group(
            chat_id=MY_CHANNEL,
            media=media
        )

        # cancella i file temporanei
        for file in files:
            os.remove(file)

    # CASO FOTO SINGOLA
    elif post.media:

        file = await client.download_media(post.media)

        await bot.send_photo(
            chat_id=MY_CHANNEL,
            photo=open(file, "rb"),
            caption=("💯 BEST UNIVERSAL FINDS 💯\n\n" + format_post(post.text)) if photo.text else None, parse_mode=ParseMode.MARKDOWN
        )

        os.remove(file)

    # CASO SOLO TESTO
    else:

        await bot.send_message(
            chat_id=MY_CHANNEL,
            text=format_post(post.text),parse_mode=ParseMode.MARKDOWN
        )


    print("Post copiato correttamente!")

@client.on(events.NewMessage(chats=SOURCE_CHANNEL))
async def new_post(event):
    print("Nuovo post trovato!")

    await main()
with client:
    print("Bot in ascolto...")
    client.run_until_disconnected()
