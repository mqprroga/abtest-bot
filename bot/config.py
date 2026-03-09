import os
from dataclasses import dataclass

@dataclass
class BotConfig:
    token: str = os.getenv("BOT_TOKEN", "")
    # ДЛЯ DOCKER - используем api, не localhost!
    api_url: str = os.getenv("API_URL", "http://api:8000")  # ВАЖНО!
    admin_ids: list = None
    
    def __post_init__(self):
        if self.admin_ids is None:
            admin_str = os.getenv("ADMIN_IDS", "")
            self.admin_ids = [int(x.strip()) for x in admin_str.split(",") if x.strip()]

bot_config = BotConfig()
# Redis config можно оставить или удалить, если не используется