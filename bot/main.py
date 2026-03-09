import telebot
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton
import requests
import json
from utils.states import UserState

TOKEN = "8560830109:AAEB_DufHGzO4zfsqCaOKOnVFAXkBJyB_jI"
API_URL = "http://api:8000"  # В Docker сетях

bot = telebot.TeleBot(TOKEN)

# Хранилище состояний (в продакшене использовать Redis)
user_states = {}

# ============= КОМАНДЫ =============

@bot.message_handler(commands=['start'])
def start(message):
    markup = InlineKeyboardMarkup(row_width=2)
    markup.add(
        InlineKeyboardButton("📊 Создать тест", callback_data="create_test"),
        InlineKeyboardButton("📈 Мои тесты", callback_data="my_tests"),
        InlineKeyboardButton("ℹ️ Помощь", callback_data="help"),
        InlineKeyboardButton("🔧 Админка", callback_data="admin_panel")
    )
    
    bot.send_message(
        message.chat.id,
        "🎯 *AB Test Bot*\n\nУправляйте A/B тестами прямо в Telegram!",
        parse_mode="Markdown",
        reply_markup=markup
    )

@bot.message_handler(commands=['create'])
def create_test_command(message):
    user_states[message.chat.id] = UserState.WAITING_NAME
    bot.send_message(
        message.chat.id,
        "✏️ Введите название эксперимента:"
    )

# ============= ОБРАБОТЧИКИ ТЕКСТА (СОСТОЯНИЯ) =============

@bot.message_handler(func=lambda message: user_states.get(message.chat.id) == UserState.WAITING_NAME)
def process_name(message):
    user_states[message.chat.id] = UserState.WAITING_DESCRIPTION
    user_states[f"{message.chat.id}_data"] = {"name": message.text}
    
    bot.send_message(
        message.chat.id,
        "📝 Введите описание эксперимента:"
    )

@bot.message_handler(func=lambda message: user_states.get(message.chat.id) == UserState.WAITING_DESCRIPTION)
def process_description(message):
    user_states[message.chat.id] = UserState.WAITING_VARIANTS
    data = user_states.get(f"{message.chat.id}_data", {})
    data["description"] = message.text
    user_states[f"{message.chat.id}_data"] = data
    
    bot.send_message(
        message.chat.id,
        "🎨 Введите варианты через запятую\nПример: *Красная кнопка, Синяя кнопка, Зеленая кнопка*",
        parse_mode="Markdown"
    )

@bot.message_handler(func=lambda message: user_states.get(message.chat.id) == UserState.WAITING_VARIANTS)
def process_variants(message):
    variants = [v.strip() for v in message.text.split(',')]
    data = user_states.get(f"{message.chat.id}_data", {})
    
    # Отправляем в API
    response = requests.post(
        f"{API_URL}/api/experiments",
        json={
            "name": data["name"],
            "description": data["description"],
            "variants": variants,
            "created_by": message.chat.id
        }
    )
    
    if response.status_code == 200:
        bot.send_message(
            message.chat.id,
            f"✅ Эксперимент *{data['name']}* создан!\n\n"
            f"Варианты: {', '.join(variants)}",
            parse_mode="Markdown"
        )
    else:
        bot.send_message(
            message.chat.id,
            "❌ Ошибка при создании эксперимента"
        )
    
    # Очищаем состояние
    del user_states[message.chat.id]
    del user_states[f"{message.chat.id}_data"]

# ============= INLINE КНОПКИ =============

@bot.callback_query_handler(func=lambda call: True)
def handle_callback(call):
    if call.data == "create_test":
        # Создаем инлайн-клавиатуру с вариантами типов тестов
        markup = InlineKeyboardMarkup(row_width=2)
        markup.add(
            InlineKeyboardButton("🎨 Дизайн", callback_data="type_design"),
            InlineKeyboardButton("📝 Текст", callback_data="type_text"),
            InlineKeyboardButton("🖱️ UX", callback_data="type_ux"),
            InlineKeyboardButton("💰 Цены", callback_data="type_price"),
            InlineKeyboardButton("🔙 Назад", callback_data="back_to_main")
        )
        
        bot.edit_message_text(
            "Выберите тип A/B теста:",
            call.message.chat.id,
            call.message.message_id,
            reply_markup=markup
        )
    
    elif call.data == "my_tests":
        # Получаем тесты пользователя из API
        # Здесь должен быть запрос к API
        markup = InlineKeyboardMarkup()
        markup.add(
            InlineKeyboardButton("📊 Тест #1 (Активен)", callback_data="test_1"),
            InlineKeyboardButton("📊 Тест #2 (Завершен)", callback_data="test_2"),
            InlineKeyboardButton("🔙 Назад", callback_data="back_to_main")
        )
        
        bot.edit_message_text(
            "Ваши эксперименты:",
            call.message.chat.id,
            call.message.message_id,
            reply_markup=markup
        )
    
    elif call.data.startswith("test_"):
        test_id = call.data.split("_")[1]
        
        # Получаем статистику из API
        stats = requests.get(f"{API_URL}/api/experiments/{test_id}/stats").json()
        
        # Формируем сообщение со статистикой
        text = f"📈 *Статистика теста #{test_id}*\n\n"
        
        for variant, data in stats.items():
            text += f"*{variant}:*\n"
            text += f"👥 Пользователей: {data['users']}\n"
            text += f"👀 Просмотров: {data['views']}\n"
            text += f"🖱️ Кликов: {data['clicks']}\n"
            text += f"📊 Конверсия: {data['conversion']}%\n\n"
        
        markup = InlineKeyboardMarkup()
        markup.add(
            InlineKeyboardButton("🔄 Обновить", callback_data=f"refresh_{test_id}"),
            InlineKeyboardButton("🔙 К списку", callback_data="my_tests")
        )
        
        bot.edit_message_text(
            text,
            call.message.chat.id,
            call.message.message_id,
            parse_mode="Markdown",
            reply_markup=markup
        )
    
    elif call.data == "admin_panel":
        markup = InlineKeyboardMarkup(row_width=2)
        markup.add(
            InlineKeyboardButton("➕ Создать тест", callback_data="create_test"),
            InlineKeyboardButton("🗑️ Удалить тест", callback_data="delete_test"),
            InlineKeyboardButton("📊 Все тесты", callback_data="all_tests"),
            InlineKeyboardButton("👥 Пользователи", callback_data="users"),
            InlineKeyboardButton("🔙 Назад", callback_data="back_to_main")
        )
        
        bot.edit_message_text(
            "🔧 *Панель администратора*\n\nВыберите действие:",
            call.message.chat.id,
            call.message.message_id,
            parse_mode="Markdown",
            reply_markup=markup
        )
    
    elif call.data == "help":
        text = """
*🤖 AB Test Bot - Помощь*

*Команды:*
/start - Главное меню
/create - Создать новый тест

*Как это работает:*
1. Создайте A/B тест с вариантами
2. Получите API endpoint для интеграции
3. Отслеживайте статистику в реальном времени

*Для разработчиков:*
API доступен по адресу: /api/experiments/{id}/assign/{user_id}
        """
        
        markup = InlineKeyboardMarkup()
        markup.add(InlineKeyboardButton("🔙 Назад", callback_data="back_to_main"))
        
        bot.edit_message_text(
            text,
            call.message.chat.id,
            call.message.message_id,
            parse_mode="Markdown",
            reply_markup=markup
        )
    
    elif call.data == "back_to_main":
        markup = InlineKeyboardMarkup(row_width=2)
        markup.add(
            InlineKeyboardButton("📊 Создать тест", callback_data="create_test"),
            InlineKeyboardButton("📈 Мои тесты", callback_data="my_tests"),
            InlineKeyboardButton("ℹ️ Помощь", callback_data="help"),
            InlineKeyboardButton("🔧 Админка", callback_data="admin_panel")
        )
        
        bot.edit_message_text(
            "🎯 *AB Test Bot*\n\nГлавное меню:",
            call.message.chat.id,
            call.message.message_id,
            parse_mode="Markdown",
            reply_markup=markup
        )

# ============= ЗАПУСК =============

if __name__ == "__main__":
    print("Bot started...")
    bot.infinity_polling()