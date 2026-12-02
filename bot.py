
import os
import json
import random
import telebot
from telebot import types
from dotenv import load_dotenv
from music_data import artists, similar_artists

# ID адміністратора
ADMIN_ID = 1240998974  # Заміни на свій Telegram ID

# Завантаження токена
load_dotenv()
TOKEN = os.getenv("BOT_TOKEN")

bot = telebot.TeleBot(TOKEN)


# Завантаження бібліотеки пісень
def load_music():
    with open("music_data.json", "r", encoding="utf-8") as file:
        return json.load(file)


music = load_music()


# Збереження бібліотеки пісень
def save_music():
    with open("music_data.json", "w", encoding="utf-8") as file:
        json.dump(music, file, ensure_ascii=False, indent=4)


# Створення головного меню
def main_menu(user_id):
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

    # Кнопки адміністратора
    if user_id == ADMIN_ID:
        keyboard.add(
            types.InlineKeyboardButton(
                "➕ Додати пісню", callback_data="add_song"
            ),
            types.InlineKeyboardButton(
                "🗑 Видалити пісню", callback_data="delete_song"
            )
        )

    return keyboard


# Відправлення меню
def send_menu(chat_id, user_id):
    bot.send_message(
        chat_id,
        "🎵 Обери, що хочеш зробити:",
        reply_markup=main_menu(user_id)
    )


# Команда для отримання Telegram ID
@bot.message_handler(commands=['myid'])
def myid(message):
    bot.send_message(
        message.chat.id,
        "Твій Telegram ID: " + str(message.from_user.id)
    )


# Команда старту
@bot.message_handler(commands=['start'])
def start(message):
    bot.send_message(
        message.chat.id,
        "Привіт! Я Soundscape 🎵\n"
        "Твій музичний помічник!\n\n"
        "Обирай потрібну функцію в меню:",
        reply_markup=main_menu(message.from_user.id)
    )


# Обробка натискання кнопок
@bot.callback_query_handler(func=lambda call: True)
def button_handler(call):
    bot.answer_callback_query(call.id)

    chat_id = call.message.chat.id
    user_id = call.from_user.id

    # Перевірка прав адміністратора
    if call.data in ["add_song", "delete_song"]:
        if user_id != ADMIN_ID:
            bot.answer_callback_query(
                call.id,
                "У тебе немає доступу до цієї функції.",
                show_alert=True
            )
            return

    # Випадкова рекомендація
    if call.data == "recommend":
        if music:
            song = random.choice(music)

            bot.send_message(
                chat_id,
                "🎵 Рекомендую послухати:\n\n"
                + song["title"] + " — " + song["artist"] + "\n"
                + "Жанр: " + song["genre"] + "\n"
                + "Настрій: " + song["mood"] + "\n"
                + "Альбом: " + song["album"],
                reply_markup=main_menu(user_id)
            )
        else:
            bot.send_message(chat_id, "Бібліотека поки порожня.")

    # Пошук за жанром
    elif call.data == "genre":
        prompt = bot.send_message(
            chat_id,
            "🎸 Напиши жанр музики.\nНаприклад: Інді-рок"
        )
        bot.register_next_step_handler(prompt, genre_search)

    # Пошук за настроєм
    elif call.data == "mood":
        prompt = bot.send_message(
            chat_id,
            "🎧 Напиши свій настрій.\nНаприклад: Спокійний"
        )
        bot.register_next_step_handler(prompt, mood_search)

    # Інформація про виконавця
    elif call.data == "artist":
        prompt = bot.send_message(
            chat_id,
            "🎤 Напиши ім'я виконавця.\nНаприклад: Radiohead"
        )
        bot.register_next_step_handler(prompt, artist_search)

    # Схожі виконавці
    elif call.data == "similar":
        prompt = bot.send_message(
            chat_id,
            "🔎 Напиши ім'я виконавця.\nНаприклад: Mitski"
        )
        bot.register_next_step_handler(prompt, similar_search)

    # Додавання пісні
    elif call.data == "add_song":
        prompt = bot.send_message(
            chat_id,
            "➕ Додавання нової пісні!\n\n"
            "Напиши назву пісні:"
        )
        bot.register_next_step_handler(prompt, add_artist)

    # Видалення пісні
    elif call.data == "delete_song":
        delete_menu(chat_id)

    # Видалення конкретної пісні
    elif call.data.startswith("delete_"):
        index = int(call.data.replace("delete_", ""))

        if 0 <= index < len(music):
            deleted = music.pop(index)
            save_music()

            bot.send_message(
                chat_id,
                "🗑 Пісню видалено:\n"
                + deleted["title"] + " — " + deleted["artist"],
                reply_markup=main_menu(user_id)
            )
        else:
            bot.send_message(chat_id, "Такої пісні вже немає.")

    # Повернення до меню
    elif call.data == "menu":
        send_menu(chat_id, user_id)


# Пошук за жанром
def genre_search(message):
    search = message.text.strip().lower() if message.text else ""

    if search == "/cancel":
        send_menu(message.chat.id, message.from_user.id)
        return

    found = []

    for song in music:
        if search in song["genre"].lower():
            found.append(song["title"] + " — " + song["artist"])

    if found:
        result = "🎸 Знайдені пісні:\n\n" + "\n".join(found)
    else:
        result = "Пісень цього жанру поки немає."

    bot.send_message(
        message.chat.id,
        result,
        reply_markup=main_menu(message.from_user.id)
    )


# Пошук за настроєм
def mood_search(message):
    search = message.text.strip().lower() if message.text else ""

    if search == "/cancel":
        send_menu(message.chat.id, message.from_user.id)
        return

    found = []

    for song in music:
        if search in song["mood"].lower():
            found.append(song["title"] + " — " + song["artist"])

    if found:
        result = "🎧 Музика під твій настрій:\n\n" + "\n".join(found)
    else:
        result = "Пісень для такого настрою поки немає."

    bot.send_message(
        message.chat.id,
        result,
        reply_markup=main_menu(message.from_user.id)
    )


# Інформація про виконавця
def artist_search(message):
    search = message.text.strip().lower() if message.text else ""

    if search == "/cancel":
        send_menu(message.chat.id, message.from_user.id)
        return

    for name in artists:
        if search == name.lower():
            bot.send_message(
                message.chat.id,
                "🎤 " + name + "\n\n" + artists[name],
                reply_markup=main_menu(message.from_user.id)
            )
            return

    bot.send_message(
        message.chat.id,
        "Не знайшов такого виконавця.",
        reply_markup=main_menu(message.from_user.id)
    )


# Пошук схожих виконавців
def similar_search(message):
    search = message.text.strip().lower() if message.text else ""

    if search == "/cancel":
        send_menu(message.chat.id, message.from_user.id)
        return

    for name in similar_artists:
        if search == name.lower():
            bot.send_message(
                message.chat.id,
                "🎶 Якщо тобі подобається " + name
                + ", спробуй послухати:\n\n"
                + similar_artists[name],
                reply_markup=main_menu(message.from_user.id)
            )
            return

    bot.send_message(
        message.chat.id,
        "Не знайшов такого виконавця.",
        reply_markup=main_menu(message.from_user.id)
    )


# Додавання пісні: введення виконавця
def add_artist(message):
    if message.text == "/cancel":
        send_menu(message.chat.id, message.from_user.id)
        return

    title = message.text.strip()

    if not title:
        bot.send_message(message.chat.id, "Назва не може бути порожньою.")
        return

    prompt = bot.send_message(
        message.chat.id,
        "🎤 Хто виконавець?"
    )
    bot.register_next_step_handler(prompt, add_genre, title)


# Введення жанру
def add_genre(message, title):
    if message.text == "/cancel":
        send_menu(message.chat.id, message.from_user.id)
        return

    artist = message.text.strip()

    prompt = bot.send_message(
        message.chat.id,
        "🎸 Який жанр?"
    )
    bot.register_next_step_handler(prompt, add_mood, title, artist)


# Введення настрою
def add_mood(message, title, artist):
    if message.text == "/cancel":
        send_menu(message.chat.id, message.from_user.id)
        return

    genre = message.text.strip()

    prompt = bot.send_message(
        message.chat.id,
        "🎧 Який настрій передає пісня?"
    )
    bot.register_next_step_handler(
        prompt, add_album, title, artist, genre
    )


# Введення альбому та збереження пісні
def add_album(message, title, artist, genre):
    if message.text == "/cancel":
        send_menu(message.chat.id, message.from_user.id)
        return

    mood = message.text.strip()

    prompt = bot.send_message(
        message.chat.id,
        "💿 З якого альбому ця пісня?"
    )
    bot.register_next_step_handler(
        prompt, save_new_song, title, artist, genre, mood
    )


# Збереження нової пісні
def save_new_song(message, title, artist, genre, mood):
    if message.text == "/cancel":
        send_menu(message.chat.id, message.from_user.id)
        return

    album = message.text.strip()

    new_song = {
        "title": title,
        "artist": artist,
        "genre": genre,
        "mood": mood,
        "album": album
    }

    music.append(new_song)
    save_music()

    bot.send_message(
        message.chat.id,
        "✅ Пісню успішно додано до бібліотеки!\n\n"
        + title + " — " + artist + "\n"
        + "Жанр: " + genre + "\n"
        + "Настрій: " + mood + "\n"
        + "Альбом: " + album,
        reply_markup=main_menu(message.from_user.id)
    )


# Меню видалення пісень
def delete_menu(chat_id):
    keyboard = types.InlineKeyboardMarkup()

    if not music:
        bot.send_message(chat_id, "Бібліотека порожня.")
        return

    for index, song in enumerate(music):
        keyboard.add(
            types.InlineKeyboardButton(
                song["title"] + " — " + song["artist"],
                callback_data="delete_" + str(index)
            )
        )

    keyboard.add(
        types.InlineKeyboardButton(
            "⬅️ До меню", callback_data="menu"
        )
    )

    bot.send_message(
        chat_id,
        "🗑 Обери пісню, яку хочеш видалити:",
        reply_markup=keyboard
    )


# Запуск бота
bot.polling(none_stop=True)