
import os
import random
import telebot
from telebot import types
from dotenv import load_dotenv
from music_data import music, artists, similar_artists

# Завантаження токена
load_dotenv()
TOKEN = os.getenv("BOT_TOKEN")

bot = telebot.TeleBot(TOKEN)


# Створення головного меню
def main_menu():
    keyboard = types.InlineKeyboardMarkup()

    keyboard.add(
        types.InlineKeyboardButton(
            "🎲 Рекомендація", callback_data="recommend"
        ),
        types.InlineKeyboardButton(
            "🎸 За жанром", callback_data="genre"
        )
    )

    keyboard.add(
        types.InlineKeyboardButton(
            "🎧 За настроєм", callback_data="mood"
        ),
        types.InlineKeyboardButton(
            "🎤 Виконавець", callback_data="artist"
        )
    )

    keyboard.add(
        types.InlineKeyboardButton(
            "🔎 Схожі виконавці", callback_data="similar"
        )
    )

    return keyboard


# Відправлення головного меню
def send_menu(chat_id):
    bot.send_message(
        chat_id,
        "🎵 Обери, що хочеш зробити:",
        reply_markup=main_menu()
    )


# Команда старту
@bot.message_handler(commands=['start'])
def start(message):
    bot.send_message(
        message.chat.id,
        "Привіт! Я Soundscape 🎵\n"
        "Твій музичний помічник!\n\n"
        "Обирай потрібну функцію в меню:",
        reply_markup=main_menu()
    )


# Обробка натискання інлайн-кнопок
@bot.callback_query_handler(func=lambda call: True)
def button_handler(call):
    bot.answer_callback_query(call.id)

    chat_id = call.message.chat.id

    # Випадкова рекомендація
    if call.data == "recommend":
        song = random.choice(music)

        bot.send_message(
            chat_id,
            "🎵 Рекомендую послухати:\n\n"
            + song["title"] + " — " + song["artist"] + "\n"
            + "Жанр: " + song["genre"] + "\n"
            + "Настрій: " + song["mood"] + "\n"
            + "Альбом: " + song["album"],
            reply_markup=main_menu()
        )

    # Пошук за жанром
    elif call.data == "genre":
        prompt = bot.send_message(
            chat_id,
            "🎸 Напиши жанр музики.\n"
            "Наприклад: Інді-рок"
        )
        bot.register_next_step_handler(prompt, genre_search)

    # Пошук за настроєм
    elif call.data == "mood":
        prompt = bot.send_message(
            chat_id,
            "🎧 Напиши свій настрій.\n"
            "Наприклад: Спокійний"
        )
        bot.register_next_step_handler(prompt, mood_search)

    # Інформація про виконавця
    elif call.data == "artist":
        prompt = bot.send_message(
            chat_id,
            "🎤 Напиши ім'я виконавця.\n"
            "Наприклад: Radiohead"
        )
        bot.register_next_step_handler(prompt, artist_search)

    # Схожі виконавці
    elif call.data == "similar":
        prompt = bot.send_message(
            chat_id,
            "🔎 Напиши ім'я виконавця.\n"
            "Наприклад: Mitski"
        )
        bot.register_next_step_handler(prompt, similar_search)

    # Повернення до меню
    elif call.data == "menu":
        send_menu(chat_id)


# Пошук за жанром
def genre_search(message):
    search = message.text.strip().lower() if message.text else ""

    found = []

    for song in music:
        if search in song["genre"].lower():
            found.append(song["title"] + " — " + song["artist"])

    if found:
        bot.send_message(
            message.chat.id,
            "🎸 Знайдені пісні:\n\n" + "\n".join(found),
            reply_markup=main_menu()
        )
    else:
        bot.send_message(
            message.chat.id,
            "Пісень цього жанру поки немає.",
            reply_markup=main_menu()
        )


# Пошук за настроєм
def mood_search(message):
    search = message.text.strip().lower() if message.text else ""

    found = []

    for song in music:
        if search in song["mood"].lower():
            found.append(song["title"] + " — " + song["artist"])

    if found:
        bot.send_message(
            message.chat.id,
            "🎧 Музика під твій настрій:\n\n" + "\n".join(found),
            reply_markup=main_menu()
        )
    else:
        bot.send_message(
            message.chat.id,
            "Пісень для такого настрою поки немає.",
            reply_markup=main_menu()
        )


# Інформація про виконавця
def artist_search(message):
    search = message.text.strip().lower() if message.text else ""

    for name in artists:
        if search == name.lower():
            bot.send_message(
                message.chat.id,
                "🎤 " + name + "\n\n" + artists[name],
                reply_markup=main_menu()
            )
            return

    bot.send_message(
        message.chat.id,
        "Не знайшов такого виконавця.",
        reply_markup=main_menu()
    )


# Пошук схожих виконавців
def similar_search(message):
    search = message.text.strip().lower() if message.text else ""

    for name in similar_artists:
        if search == name.lower():
            bot.send_message(
                message.chat.id,
                "🎶 Якщо тобі подобається " + name
                + ", спробуй послухати:\n\n"
                + similar_artists[name],
                reply_markup=main_menu()
            )
            return

    bot.send_message(
        message.chat.id,
        "Не знайшов такого виконавця.",
        reply_markup=main_menu()
    )


# Запуск бота
bot.polling(none_stop=True)