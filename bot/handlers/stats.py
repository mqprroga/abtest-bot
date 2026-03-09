import telebot
from telebot.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from utils.api_client import api_client
import matplotlib.pyplot as plt
import io
import numpy as np

def register_stats_handlers(bot: telebot.TeleBot):
    
    @bot.callback_query_handler(func=lambda call: call.data == "my_tests")
    def my_tests(call: CallbackQuery):
        """Показать тесты пользователя"""
        experiments = api_client.get_user_experiments(call.from_user.id)
        
        markup = InlineKeyboardMarkup(row_width=1)
        
        if experiments:
            for exp in experiments:
                status = "🟢" if exp['is_active'] else "🔴"
                markup.add(
                    InlineKeyboardButton(
                        f"{status} {exp['name']}",
                        callback_data=f"test_{exp['id']}"
                    )
                )
        else:
            markup.add(
                InlineKeyboardButton(
                    "📝 Создать первый тест",
                    callback_data="create_test"
                )
            )
        
        markup.add(InlineKeyboardButton("🔙 Назад", callback_data="back_to_main"))
        
        bot.edit_message_text(
            "📊 *Ваши эксперименты:*",
            call.message.chat.id,
            call.message.message_id,
            parse_mode="Markdown",
            reply_markup=markup
        )
    
    @bot.callback_query_handler(func=lambda call: call.data.startswith("test_"))
    def show_test_stats(call: CallbackQuery):
        """Показать статистику конкретного теста"""
        test_id = int(call.data.split("_")[1])
        
        # Показываем загрузку
        bot.edit_message_text(
            "⏳ Загружаю статистику...",
            call.message.chat.id,
            call.message.message_id
        )
        
        stats = api_client.get_experiment_stats(test_id)
        
        if not stats:
            bot.edit_message_text(
                "❌ Не удалось получить статистику",
                call.message.chat.id,
                call.message.message_id
            )
            return
        
        # Текстовый отчет
        text = f"📈 *Статистика эксперимента*\n\n"
        
        for variant, data in stats.items():
            text += f"*{variant}:*\n"
            text += f"👥 Пользователей: {data['users']}\n"
            text += f"👀 Просмотров: {data['views']}\n"
            text += f"🖱️ Кликов: {data['clicks']}\n"
            text += f"📊 Конверсия: {data['conversion']}%\n\n"
        
        # Создаем график
        plt.figure(figsize=(10, 6))
        
        variants = list(stats.keys())
        conversions = [stats[v]['conversion'] for v in variants]
        colors = ['#ff6b6b', '#4ecdc4', '#45b7d1', '#96ceb4', '#ffeaa7']
        
        bars = plt.bar(variants, conversions, color=colors[:len(variants)])
        plt.ylabel('Конверсия (%)')
        plt.title('Сравнение вариантов A/B теста')
        
        # Добавляем значения на столбцы
        for bar, conv in zip(bars, conversions):
            height = bar.get_height()
            plt.text(bar.get_x() + bar.get_width()/2., height,
                    f'{conv}%', ha='center', va='bottom')
        
        # Сохраняем в буфер
        buf = io.BytesIO()
        plt.savefig(buf, format='png', dpi=100, bbox_inches='tight')
        buf.seek(0)
        plt.close()
        
        markup = InlineKeyboardMarkup(row_width=2)
        markup.add(
            InlineKeyboardButton("🔄 Обновить", callback_data=f"refresh_{test_id}"),
            InlineKeyboardButton("📤 Поделиться", callback_data=f"share_{test_id}"),
            InlineKeyboardButton("⚙️ Настройки", callback_data=f"settings_{test_id}"),
            InlineKeyboardButton("🔙 К списку", callback_data="my_tests")
        )
        
        # Отправляем график как фото + текст
        bot.send_photo(
            call.message.chat.id,
            photo=buf,
            caption=text,
            parse_mode="Markdown",
            reply_markup=markup
        )
        
        # Удаляем сообщение с загрузкой
        bot.delete_message(call.message.chat.id, call.message.message_id)
    
    @bot.callback_query_handler(func=lambda call: call.data.startswith("refresh_"))
    def refresh_stats(call: CallbackQuery):
        """Обновить статистику"""
        test_id = call.data.split("_")[1]
        
        # Очищаем кеш для этого теста
        # В реальном приложении тут инвалидация кеша
        
        # Показываем обновленные данные
        show_test_stats(call)
    
    @bot.callback_query_handler(func=lambda call: call.data.startswith("export_"))
    def export_stats(call: CallbackQuery):
        """Экспорт статистики в CSV"""
        test_id = call.data.split("_")[1]
        
        stats = api_client.get_experiment_stats(int(test_id))
        
        if not stats:
            bot.answer_callback_query(call.id, "Нет данных для экспорта")
            return
        
        # Создаем CSV
        import csv
        import io
        
        output = io.StringIO()
        writer = csv.writer(output)
        
        writer.writerow(['Вариант', 'Пользователи', 'Просмотры', 'Клики', 'Конверсия'])
        
        for variant, data in stats.items():
            writer.writerow([
                variant,
                data['users'],
                data['views'],
                data['clicks'],
                f"{data['conversion']}%"
            ])
        
        csv_data = output.getvalue()
        
        # Отправляем как файл
        bot.send_document(
            call.message.chat.id,
            (f"experiment_{test_id}.csv", csv_data.encode('utf-8')),
            caption=f"📊 Экспорт данных эксперимента #{test_id}"
        )
        
        bot.answer_callback_query(call.id, "Файл отправлен!")