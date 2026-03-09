import telebot
from telebot.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from utils.api_client import api_client
from keyboards.inline import get_admin_keyboard, get_confirmation_keyboard
from config import bot_config
import logging

logger = logging.getLogger(__name__)

def register_admin_handlers(bot: telebot.TeleBot):
    
    @bot.callback_query_handler(func=lambda call: call.data == "admin_panel")
    def admin_panel(call: CallbackQuery):
        """Панель администратора"""
        # Проверяем, админ ли пользователь
        if call.from_user.id not in bot_config.admin_ids:
            bot.answer_callback_query(call.id, "У вас нет прав администратора!", show_alert=True)
            return
        
        bot.edit_message_text(
            "🔧 *Панель администратора*\n\n"
            "Управление всеми экспериментами и пользователями:",
            call.message.chat.id,
            call.message.message_id,
            parse_mode="Markdown",
            reply_markup=get_admin_keyboard()
        )
    
    @bot.callback_query_handler(func=lambda call: call.data == "all_tests")
    def all_tests(call: CallbackQuery):
        """Показать все тесты (для админа)"""
        # Здесь должен быть запрос к API для получения всех тестов
        # Для демо покажем заглушку
        markup = InlineKeyboardMarkup(row_width=1)
        
        # В реальности тут цикл по всем тестам из API
        markup.add(
            InlineKeyboardButton("📊 Тест #1 (user123)", callback_data="admin_test_1"),
            InlineKeyboardButton("📊 Тест #2 (user456)", callback_data="admin_test_2"),
            InlineKeyboardButton("📊 Тест #3 (user789)", callback_data="admin_test_3"),
            InlineKeyboardButton("🔙 Назад", callback_data="admin_panel")
        )
        
        bot.edit_message_text(
            "📋 *Все эксперименты в системе:*",
            call.message.chat.id,
            call.message.message_id,
            parse_mode="Markdown",
            reply_markup=markup
        )
    
    @bot.callback_query_handler(func=lambda call: call.data.startswith("admin_test_"))
    def admin_test_detail(call: CallbackQuery):
        """Детали теста для админа"""
        test_id = call.data.replace("admin_test_", "")
        
        # Получаем статистику
        stats = api_client.get_experiment_stats(int(test_id))
        
        if stats:
            text = f"📊 *Эксперимент #{test_id} (админка)*\n\n"
            for variant, data in stats.items():
                text += f"*{variant}:*\n"
                text += f"👥 Пользователей: {data['users']}\n"
                text += f"👀 Просмотров: {data['views']}\n"
                text += f"🖱️ Кликов: {data['clicks']}\n"
                text += f"📊 Конверсия: {data['conversion']}%\n\n"
        else:
            text = f"📊 *Эксперимент #{test_id}*\n\nНет данных"
        
        markup = InlineKeyboardMarkup(row_width=2)
        markup.add(
            InlineKeyboardButton("🗑️ Удалить", callback_data=f"confirm_delete_{test_id}"),
            InlineKeyboardButton("📤 Экспорт", callback_data=f"export_{test_id}"),
            InlineKeyboardButton("🔙 К списку", callback_data="all_tests")
        )
        
        bot.edit_message_text(
            text,
            call.message.chat.id,
            call.message.message_id,
            parse_mode="Markdown",
            reply_markup=markup
        )
    
    @bot.callback_query_handler(func=lambda call: call.data.startswith("confirm_delete_"))
    def confirm_delete(call: CallbackQuery):
        """Подтверждение удаления"""
        test_id = call.data.replace("confirm_delete_", "")
        
        bot.edit_message_text(
            f"⚠️ *Вы уверены, что хотите удалить эксперимент #{test_id}?*\n\n"
            "Это действие нельзя отменить!",
            call.message.chat.id,
            call.message.message_id,
            parse_mode="Markdown",
            reply_markup=get_confirmation_keyboard(f"delete_{test_id}")
        )
    
    @bot.callback_query_handler(func=lambda call: call.data.startswith("delete_"))
    def delete_experiment(call: CallbackQuery):
        """Удаление эксперимента"""
        if call.data.startswith("delete_yes_"):
            test_id = call.data.replace("delete_yes_", "")
            
            # Удаляем через API
            success = api_client.delete_experiment(int(test_id), call.from_user.id)
            
            if success:
                text = f"✅ Эксперимент #{test_id} успешно удален!"
            else:
                text = f"❌ Ошибка при удалении эксперимента #{test_id}"
            
            markup = InlineKeyboardMarkup()
            markup.add(InlineKeyboardButton("🔙 В админку", callback_data="admin_panel"))
            
            bot.edit_message_text(
                text,
                call.message.chat.id,
                call.message.message_id,
                reply_markup=markup
            )
        elif call.data.startswith("delete_no_"):
            test_id = call.data.replace("delete_no_", "")
            # Возвращаемся к деталям
            admin_test_detail(call)