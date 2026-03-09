from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton

def get_main_keyboard():
    """Главное меню"""
    markup = InlineKeyboardMarkup(row_width=2)
    markup.add(
        InlineKeyboardButton("📊 Создать тест", callback_data="create_test"),
        InlineKeyboardButton("📈 Мои тесты", callback_data="my_tests"),
        InlineKeyboardButton("ℹ️ Помощь", callback_data="help"),
        InlineKeyboardButton("🔧 Админка", callback_data="admin_panel")
    )
    return markup

def get_test_types_keyboard():
    """Выбор типа теста"""
    markup = InlineKeyboardMarkup(row_width=2)
    markup.add(
        InlineKeyboardButton("🎨 Дизайн", callback_data="type_design"),
        InlineKeyboardButton("📝 Текст", callback_data="type_text"),
        InlineKeyboardButton("🖱️ UX", callback_data="type_ux"),
        InlineKeyboardButton("💰 Цены", callback_data="type_price"),
        InlineKeyboardButton("🔙 Назад", callback_data="back_to_main")
    )
    return markup

def get_admin_keyboard():
    """Клавиатура админа"""
    markup = InlineKeyboardMarkup(row_width=2)
    markup.add(
        InlineKeyboardButton("➕ Создать тест", callback_data="create_test"),
        InlineKeyboardButton("🗑️ Удалить тест", callback_data="delete_test"),
        InlineKeyboardButton("📊 Все тесты", callback_data="all_tests"),
        InlineKeyboardButton("👥 Пользователи", callback_data="users"),
        InlineKeyboardButton("⚙️ Настройки", callback_data="admin_settings"),
        InlineKeyboardButton("📊 Системная статистика", callback_data="system_stats"),
        InlineKeyboardButton("🔙 Назад", callback_data="back_to_main")
    )
    return markup

def get_confirmation_keyboard(action_data: str):
    """Клавиатура подтверждения"""
    markup = InlineKeyboardMarkup(row_width=2)
    markup.add(
        InlineKeyboardButton("✅ Да", callback_data=f"yes_{action_data}"),
        InlineKeyboardButton("❌ Нет", callback_data=f"no_{action_data}")
    )
    return markup

def get_variants_keyboard(variants: list, experiment_id: int):
    """Клавиатура с вариантами для теста"""
    markup = InlineKeyboardMarkup(row_width=1)
    for variant in variants:
        markup.add(
            InlineKeyboardButton(
                variant,
                callback_data=f"variant_{experiment_id}_{variant}"
            )
        )
    return markup

def get_pagination_keyboard(current_page: int, total_pages: int, base_callback: str):
    """Клавиатура с пагинацией"""
    markup = InlineKeyboardMarkup(row_width=3)
    buttons = []
    
    if current_page > 1:
        buttons.append(InlineKeyboardButton("◀️", callback_data=f"{base_callback}_page_{current_page-1}"))
    
    buttons.append(InlineKeyboardButton(f"{current_page}/{total_pages}", callback_data="noop"))
    
    if current_page < total_pages:
        buttons.append(InlineKeyboardButton("▶️", callback_data=f"{base_callback}_page_{current_page+1}"))
    
    markup.add(*buttons)
    markup.add(InlineKeyboardButton("🔙 Назад", callback_data="back_to_main"))
    
    return markup