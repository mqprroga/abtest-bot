import telebot
from telebot.types import Message, CallbackQuery
from keyboards.inline import get_main_keyboard
import logging

logger = logging.getLogger(__name__)

def register_common_handlers(bot: telebot.TeleBot):
    
    @bot.message_handler(commands=['start'])
    def start_command(message: Message):
        """Обработчик команды /start"""
        welcome_text = (
            "🎯 *AB Test Bot*\n\n"
            "Управляйте A/B тестами прямо в Telegram!\n\n"
            "*Возможности:*\n"
            "• Создавать A/B тесты\n"
            "• Отслеживать статистику в реальном времени\n"
            "• Получать визуальные отчеты\n"
            "• Управлять экспериментами\n\n"
            "Выберите действие:"
        )
        
        bot.send_message(
            message.chat.id,
            welcome_text,
            parse_mode="Markdown",
            reply_markup=get_main_keyboard()
        )
    
    @bot.callback_query_handler(func=lambda call: call.data == "help")
    def help_callback(call: CallbackQuery):
        """Помощь"""
        help_text = (
            "*🤖 AB Test Bot - Помощь*\n\n"
            "*Команды:*\n"
            "• /start - Главное меню\n"
            "• /create - Создать новый тест\n\n"
            "*Как это работает:*\n"
            "1. Создайте A/B тест с вариантами\n"
            "2. Получите API endpoint для интеграции\n"
            "3. Интегрируйте с вашим приложением\n"
            "4. Отслеживайте статистику в реальном времени\n\n"
            "*API для разработчиков:*\n"
            "```\n"
            "GET /api/experiments/{id}/assign/{user_id}\n"
            "POST /api/events\n"
            "```\n\n"
            "*Пример интеграции:*\n"
            "```python\n"
            "import requests\n\n"
            "# Получить вариант для пользователя\n"
            "response = requests.get(\n"
            "    f'http://your-bot-domain/api/experiments/1/assign/123'\n"
            ")\n"
            "variant = response.json()['variant']\n"
            "```"
        )
        
        bot.edit_message_text(
            help_text,
            call.message.chat.id,
            call.message.message_id,
            parse_mode="Markdown",
            reply_markup=get_main_keyboard()
        )
    
    @bot.callback_query_handler(func=lambda call: call.data == "back_to_main")
    def back_to_main(call: CallbackQuery):
        """Возврат в главное меню"""
        bot.edit_message_text(
            "🎯 *AB Test Bot*\n\nГлавное меню:",
            call.message.chat.id,
            call.message.message_id,
            parse_mode="Markdown",
            reply_markup=get_main_keyboard()
        )
    
    @bot.callback_query_handler(func=lambda call: call.data == "noop")
    def noop(call: CallbackQuery):
        """Заглушка для неактивных кнопок"""
        bot.answer_callback_query(call.id, "ℹ️ Просто информация")
    
    @bot.message_handler(func=lambda message: True)
    def echo_all(message: Message):
        """Обработка всех остальных сообщений"""
        bot.reply_to(
            message,
            "Используйте кнопки меню или команду /start"
        )