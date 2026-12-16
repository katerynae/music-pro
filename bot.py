
import os
import random
import requests
import telebot
import html

from dotenv import load_dotenv
from telebot import types

from music_data import music, artists


# Завантаження токена з файлу .env
load_dotenv()
TOKEN = os.getenv("BOT_TOKEN")

# Перевірка наявності токена
if not TOKEN:
    raise ValueError("Токен не знайдено. Перевір файл .env")


# Створення бота
bot = telebot.TeleBot(TOKEN)

# Зберігання поточної дії кожного користувача
user_steps = {}


# Пошук через iTunes API
def search_itunes(query, entity="song", limit=5):
    url = "https://itunes.apple.com/search"

    params = {
        "term": query,
        "country": "ua",
        "media": "music",
        "entity": entity,
        "limit": limit
    }

    response = requests.get(url, params=params, timeout=15)
    response.raise_for_status()

    data = response.json()
    return data.get("results", [])


# Пошук пісень конкретного виконавця
def lookup_artist_songs(artist_id):
    url = "https://itunes.apple.com/lookup"

    params = {
        "id": artist_id,
        "entity": "song",
        "country": "ua",
        "limit": 5
    }

    response = requests.get(url, params=params, timeout=15)
    response.raise_for_status()

    data = response.json()

    return [
        item for item in data.get("results", [])
        if item.get("wrapperType") == "track"
    ]


# Надсилання результату пошуку пісні
def send_track_result(chat_id, track):
    title = track.get("trackName", "Невідома пісня")
    artist = track.get("artistName", "Невідомий виконавець")
    album = track.get("collectionName", "Невідомий альбом")
    date = track.get("releaseDate", "Не вказано")[:10]
    genre = track.get("primaryGenreName", "Не вказано")
    duration_ms = track.get("trackTimeMillis")
    apple_link = track.get("trackViewUrl", "")
    preview_url = track.get("previewUrl", "")
    artwork = track.get("artworkUrl100", "")

    if duration_ms:
        total_seconds = duration_ms // 1000
        minutes = total_seconds // 60
        seconds = total_seconds % 60
        duration = f"{minutes}:{seconds:02d}"
    else:
        duration = "Не вказано"

    caption = (
        f"🎵 <b>{html.escape(title)}</b>\n"
        f"🎤 Виконавець: {html.escape(artist)}\n"
        f"💿 Альбом: {html.escape(album)}\n"
        f"📅 Дата релізу: {html.escape(date)}\n"
        f"⏱ Тривалість: {duration}\n"
        f"🎸 Жанр: {html.escape(genre)}"
    )

    keyboard = types.InlineKeyboardMarkup()
    if apple_link:
        keyboard.add(
            types.InlineKeyboardButton(
                "Відкрити пісню в Apple Music ↗",
                url=apple_link
            )
        )

    # Надсилаємо обкладинку разом з інформацією
    if artwork:
        artwork = artwork.replace("100x100bb", "600x600bb")
        try:
            bot.send_photo(
                chat_id,
                artwork,
                caption=caption,
                parse_mode="HTML",
                reply_markup=keyboard if apple_link else None
            )
        except Exception:
            bot.send_message(
                chat_id,
                caption,
                parse_mode="HTML",
                reply_markup=keyboard if apple_link else None
            )
    else:
        bot.send_message(
            chat_id,
            caption,
            parse_mode="HTML",
            reply_markup=keyboard if apple_link else None
        )

    # Надсилаємо короткий аудіофрагмент, якщо Apple його надає
    if preview_url:
        try:
            bot.send_audio(
                chat_id,
                preview_url,
                title=title,
                performer=artist
            )
        except Exception:
            bot.send_message(
                chat_id,
                "Аудіофрагмент цієї композиції зараз недоступний."
            )
    else:
        bot.send_message(
            chat_id,
            "Аудіофрагмент для цієї композиції не надано Apple."
        )


# Створення головного меню
def create_menu():
    keyboard = types.ReplyKeyboardMarkup(resize_keyboard=True)

    keyboard.row("🎲 Рекомендація", "🎸 За жанром")
    keyboard.row("🌙 За настроєм", "🎤 Про виконавця")
    keyboard.row("✨ Схожі виконавці")
    keyboard.row("🌐 Пошук музики")

    return keyboard


# Форматування інформації про пісню
def format_song(song):
    return (
        f"🎵 <b>{song['title']}</b>\n"
        f"🎤 Виконавець: {song['artist']}\n"
        f"🎸 Жанр: {song['genre']}\n"
        f"🌙 Настрій: {song['mood']}\n"
        f"💿 Альбом: {song['album']}"
    )


# Команда /start
@bot.message_handler(commands=["start"])
def start(message):
    user_steps.pop(message.chat.id, None)

    bot.send_message(
        message.chat.id,
        "Привіт! 🎧\n\n"
        "Я Soundscape — твій музичний помічник.\n"
        "Допоможу знаходити нові пісні та виконавців "
        "відповідно до твоїх музичних уподобань.\n\n"
        "Обирай, що хочеш зробити!",
        reply_markup=create_menu()
    )


# Команда /help
@bot.message_handler(commands=["help"])
def help_command(message):
    bot.send_message(
        message.chat.id,
        "📖 <b>Як користуватися Soundscape?</b>\n\n"
        "/start — відкрити головне меню\n"
        "/help — переглянути інструкцію\n"
        "/recommend — отримати випадкову пісню\n\n"
        "Також ти можеш користуватися кнопками меню:\n"
        "🎲 отримати рекомендацію\n"
        "🎸 знайти музику за жанром\n"
        "🌙 знайти музику за настроєм\n"
        "🎤 дізнатися про виконавця\n"
        "✨ знайти схожих виконавців\n"
        "🌐 знайти музику через iTunes",
        parse_mode="HTML"
    )


# Команда /recommend
@bot.message_handler(commands=["recommend"])
def recommend(message):
    song = random.choice(music)

    bot.send_message(
        message.chat.id,
        "Ось твоя випадкова рекомендація! 🎧\n\n"
        + format_song(song),
        parse_mode="HTML"
    )


# Обробка всіх текстових повідомлень
@bot.message_handler(content_types=["text"])
def handle_text(message):
    chat_id = message.chat.id
    text = message.text.strip()

    # Випадкова рекомендація
    if text == "🎲 Рекомендація":
        user_steps.pop(chat_id, None)

        song = random.choice(music)

        bot.send_message(
            chat_id,
            "Ось що я тобі рекомендую! 🎧\n\n"
            + format_song(song),
            parse_mode="HTML"
        )

    # Пошук за жанром
    elif text == "🎸 За жанром":
        user_steps[chat_id] = "genre"

        genres = sorted(set(song["genre"] for song in music))

        bot.send_message(
            chat_id,
            "Напиши жанр, який тебе цікавить:\n\n"
            + "\n".join(genres)
        )

    # Пошук за настроєм
    elif text == "🌙 За настроєм":
        user_steps[chat_id] = "mood"

        moods = sorted(set(song["mood"] for song in music))

        bot.send_message(
            chat_id,
            "Який у тебе зараз настрій?\n\n"
            + "\n".join(moods)
        )

    # Інформація про виконавця
    elif text == "🎤 Про виконавця":
        user_steps[chat_id] = "artist"

        bot.send_message(
            chat_id,
            "Напиши назву виконавця або гурту."
        )

    # Схожі виконавці
    elif text == "✨ Схожі виконавці":
        user_steps[chat_id] = "similar"

        bot.send_message(
            chat_id,
            "Напиши назву виконавця, який тобі подобається."
        )

    # Пошук музики через iTunes
    elif text == "🌐 Пошук музики":
        user_steps[chat_id] = "itunes"

        bot.send_message(
            chat_id,
            "🌐 Напиши назву пісні або виконавця для пошуку."
        )

    # Обробка відповідей користувача
    elif chat_id in user_steps:

        step = user_steps[chat_id]

        # Пошук за жанром
        if step == "genre":
            results = [
                song for song in music
                if song["genre"].lower() == text.lower()
            ]

            if results:
                answer = "🎸 Ось пісні цього жанру:\n\n"

                for song in results:
                    answer += format_song(song) + "\n\n"

                bot.send_message(
                    chat_id,
                    answer,
                    parse_mode="HTML"
                )
            else:
                bot.send_message(
                    chat_id,
                    "На жаль, такого жанру поки немає в моїй базі."
                )

        # Пошук за настроєм
        elif step == "mood":
            results = [
                song for song in music
                if song["mood"].lower() == text.lower()
            ]

            if results:
                answer = "🌙 Музика під твій настрій:\n\n"

                for song in results:
                    answer += format_song(song) + "\n\n"

                bot.send_message(
                    chat_id,
                    answer,
                    parse_mode="HTML"
                )
            else:
                bot.send_message(
                    chat_id,
                    "Не знайшов пісень для такого настрою."
                )

        # Інформація про виконавця
        elif step == "artist":
            artist_info = None

            for name, info in artists.items():
                if name.lower() == text.lower():
                    artist_info = info
                    break

            if artist_info:
                bot.send_message(chat_id, artist_info)
            else:
                bot.send_message(
                    chat_id,
                    "Не знайшов цього виконавця у своїй базі."
                )

        # Пошук схожих виконавців
        elif step == "similar":
            artist_songs = [
                song for song in music
                if song["artist"].lower() == text.lower()
            ]

            if artist_songs:
                artist_genres = [
                    song["genre"] for song in artist_songs
                ]

                similar = [
                    song for song in music
                    if song["genre"] in artist_genres
                    and song["artist"].lower() != text.lower()
                ]

                if similar:
                    answer = "✨ Можливо, тобі сподобаються:\n\n"

                    for song in similar:
                        answer += (
                            f"🎤 {song['artist']} — {song['title']}\n"
                        )

                    bot.send_message(chat_id, answer)
                else:
                    bot.send_message(
                        chat_id,
                        "Поки не знайшов схожих виконавців."
                    )
            else:
                bot.send_message(
                    chat_id,
                    "Не знайшов цього виконавця у своїй базі."
                )

        # Пошук через iTunes API
        elif step == "itunes":
            try:
                # Спочатку перевіряємо, чи користувач шукає виконавця
                artist_results = search_itunes(
                    text, entity="musicArtist", limit=5
                )

                found_artist = None
                for item in artist_results:
                    artist_name = item.get("artistName", "")
                    if (
                        text.lower() in artist_name.lower()
                        or artist_name.lower() in text.lower()
                    ):
                        found_artist = item
                        break

                if found_artist:
                    artist_name = found_artist.get(
                        "artistName", "Невідомий виконавець"
                    )
                    artist_link = found_artist.get("artistViewUrl", "")
                    artist_genre = found_artist.get(
                        "primaryGenreName", "Не вказано"
                    )
                    artist_id = found_artist.get("artistId")

                    answer = (
                        f"🎤 <b>{html.escape(artist_name)}</b>\n"
                        f"🎸 Жанр: {html.escape(artist_genre)}\n"
                        "\n"
                        "Коротка інформація з каталогу Apple Music. "
                        "Біографію iTunes API не надає."
                    )

                    keyboard = types.InlineKeyboardMarkup()
                    if artist_link:
                        keyboard.add(
                            types.InlineKeyboardButton(
                                "Відкрити виконавця в Apple Music ↗",
                                url=artist_link
                            )
                        )

                    bot.send_message(
                        chat_id,
                        answer,
                        parse_mode="HTML",
                        reply_markup=keyboard if artist_link else None
                    )

                    # Отримуємо кілька композицій цього виконавця
                    artist_tracks = []
                    if artist_id:
                        artist_tracks = lookup_artist_songs(artist_id)

                    if not artist_tracks:
                        artist_tracks = [
                            track for track in search_itunes(
                                artist_name, entity="song", limit=10
                            )
                            if track.get("artistName", "").lower()
                            == artist_name.lower()
                        ][:3]

                    if artist_tracks:
                        bot.send_message(
                            chat_id,
                            "🎵 <b>Кілька пісень виконавця:</b>",
                            parse_mode="HTML"
                        )
                        for track in artist_tracks[:3]:
                            send_track_result(chat_id, track)
                    else:
                        bot.send_message(
                            chat_id,
                            "Не вдалося знайти композиції цього виконавця."
                        )

                else:
                    # Якщо виконавця не знайдено, шукаємо пісню
                    tracks = search_itunes(
                        text, entity="song", limit=10
                    )

                    # Прибираємо дублікати та залишаємо до 5 результатів
                    unique_tracks = []
                    seen_tracks = set()

                    for track in tracks:
                        track_id = track.get("trackId")
                        if track_id and track_id not in seen_tracks:
                            seen_tracks.add(track_id)
                            unique_tracks.append(track)

                    # Найточніший збіг назви ставимо першим
                    unique_tracks.sort(
                        key=lambda track: (
                            track.get("trackName", "").lower() != text.lower()
                        )
                    )
                    tracks = unique_tracks[:5]

                    if not tracks:
                        bot.send_message(
                            chat_id,
                            "На жаль, нічого не знайдено."
                        )
                    else:
                        bot.send_message(
                            chat_id,
                            "🎵 <b>Результати пошуку пісні:</b>",
                            parse_mode="HTML"
                        )

                        for track in tracks:
                            send_track_result(chat_id, track)

            except requests.exceptions.RequestException:
                bot.send_message(
                    chat_id,
                    "Не вдалося підключитися до музичного каталогу. "
                    "Спробуй пізніше."
                )

            except (ValueError, TypeError, KeyError):
                bot.send_message(
                    chat_id,
                    "Не вдалося обробити результати пошуку."
                )


        # Повернення до головного меню
        user_steps.pop(chat_id, None)
        bot.send_message(
            chat_id,
            "Можеш обрати наступну дію:",
            reply_markup=create_menu()
        )

    else:
        bot.send_message(
            chat_id,
            "Скористайся кнопками меню або введи /help."
        )


# Запуск бота
print("Soundscape запущено!")
bot.infinity_polling()
