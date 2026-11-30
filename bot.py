import os
import random
import telebot
from dotenv import load_dotenv
from music_data import music, artists, similar_artists

# Завантаження токена
load_dotenv()
TOKEN = os.getenv("BOT_TOKEN")

bot = telebot.TeleBot(TOKEN)


# Команда старту
@bot.message_handler(commands=['start'])
def start(message):
    bot.send_message(
    message.chat.id,
    "Привіт! Я Soundscape 🎵\n"
    "Твій музичний помічник!\n\n"
    "Напиши /help, щоб побачити мої команди."
    )


# Список команд
@bot.message_handler(commands=['help'])
def help(message):
    bot.send_message(
    message.chat.id,
    "🎧 Команди Soundscape:\n\n"
    "/recommend — випадкова музична рекомендація\n"
    "/genre — пошук за жанром\n"
    "/mood — пошук за настроєм\n"
    "/artist — інформація про виконавця\n"
    "/similar — схожі виконавці"
    )


# Випадкова рекомендація
@bot.message_handler(commands=['recommend'])
def recommend(message):
    song = random.choice(music)

    bot.send_message(
    message.chat.id,
    "🎵 Рекомендую послухати:\n\n"
    + song["title"] + " — " + song["artist"] + "\n"
    + "Жанр: " + song["genre"] + "\n"
    + "Настрій: " + song["mood"] + "\n"
    + "Альбом: " + song["album"]
    )


# Пошук за жанром
@bot.message_handler(commands=['genre'])
def genre(message):
    search = message.text.replace("/genre", "").strip().lower()

    if not search:
        bot.send_message(
        message.chat.id,
        "Напиши жанр після команди. Наприклад: /genre Інді-рок"
        )
        return

    found = []

    for song in music:
        if search in song["genre"].lower():
            found.append(song["title"] + " — " + song["artist"])

        if found:
            bot.send_message(
            message.chat.id,
            "🎸 Знайдені пісні:\n\n" + "\n".join(found)
            )
        else:
            bot.send_message(
            message.chat.id,
            "Пісень цього жанру поки немає."
            )


# Пошук за настроєм
@bot.message_handler(commands=['mood'])
def mood(message):
    search = message.text.replace("/mood", "").strip().lower()

    if not search:
        bot.send_message(
        message.chat.id,
        "Напиши настрій. Наприклад: /mood Спокійний"
        )
        return

    found = []

    for song in music:
        if search in song["mood"].lower():
            found.append(song["title"] + " — " + song["artist"])

        if found:
            bot.send_message(
            message.chat.id,
            "🎧 Музика під твій настрій:\n\n" + "\n".join(found)
            )
        else:
            bot.send_message(
            message.chat.id,
            "Пісень для такого настрою поки немає."
            )


# Інформація про виконавця
@bot.message_handler(commands=['artist'])
def artist(message):
    search = message.text.replace("/artist", "").strip().lower()

    if not search:
        bot.send_message(
        message.chat.id,
        "Напиши ім'я виконавця. Наприклад: /artist Radiohead"
        )
        return

    for name in artists:
        if search == name.lower():
            bot.send_message(
            message.chat.id,
            "🎤 " + name + "\n\n" + artists[name]
            )
            return

    bot.send_message(
    message.chat.id,
    "Не знайшов такого виконавця."
    )


# Пошук схожих виконавців
@bot.message_handler(commands=['similar'])
def similar(message):
    search = message.text.replace("/similar", "").strip().lower()

    if not search:
        bot.send_message(
        message.chat.id,
        "Напиши виконавця. Наприклад: /similar Ziferblat"
        )
        return

    for name in similar_artists:
        if search == name.lower():
            bot.send_message(
            message.chat.id,
            "🎶 Якщо тобі подобається " + name
            + ", спробуй послухати:\n\n"
            + similar_artists[name]
            )
            return

        bot.send_message(
        message.chat.id,
        "Не знайшов такого виконавця."
        )


# Запуск бота
bot.polling(none_stop=True)