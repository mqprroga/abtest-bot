import requests
import logging
from typing import Dict, List, Optional, Any
from functools import lru_cache
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)

class APIClient:
    def __init__(self, base_url: str):
        self.base_url = base_url.rstrip('/')
        self.session = requests.Session()
        self.cache = {}
        self.cache_ttl = 60  # секунд
    
    def _get_cache_key(self, endpoint: str, params: dict = None) -> str:
        """Генерирует ключ для кеша"""
        return f"{endpoint}:{str(params)}"
    
    def _get_from_cache(self, key: str):
        """Получает данные из кеша"""
        if key in self.cache:
            data, timestamp = self.cache[key]
            if datetime.now() - timestamp < timedelta(seconds=self.cache_ttl):
                return data
            else:
                del self.cache[key]
        return None
    
    def _set_cache(self, key: str, data: Any):
        """Сохраняет данные в кеш"""
        self.cache[key] = (data, datetime.now())
    
    def create_experiment(self, name: str, description: str, variants: List[str], created_by: int) -> Optional[Dict]:
        """Создает новый эксперимент"""
        try:
            response = self.session.post(
                f"{self.base_url}/api/experiments",
                json={
                    "name": name,
                    "description": description,
                    "variants": variants,
                    "created_by": created_by
                },
                timeout=10
            )
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            logger.error(f"Error creating experiment: {e}")
            return None
    
    def get_user_experiments(self, user_id: int) -> List[Dict]:
        """Получает эксперименты пользователя"""
        cache_key = self._get_cache_key(f"user_experiments/{user_id}")
        cached = self._get_from_cache(cache_key)
        if cached:
            return cached
        
        try:
            response = self.session.get(
                f"{self.base_url}/api/users/{user_id}/experiments",
                timeout=10
            )
            response.raise_for_status()
            data = response.json()
            self._set_cache(cache_key, data)
            return data
        except requests.exceptions.RequestException as e:
            logger.error(f"Error getting user experiments: {e}")
            return []
    
    def get_experiment_stats(self, experiment_id: int) -> Optional[Dict]:
        """Получает статистику эксперимента"""
        cache_key = self._get_cache_key(f"stats/{experiment_id}")
        cached = self._get_from_cache(cache_key)
        if cached:
            return cached
        
        try:
            response = self.session.get(
                f"{self.base_url}/api/experiments/{experiment_id}/stats",
                timeout=10
            )
            response.raise_for_status()
            data = response.json()
            self._set_cache(cache_key, data)
            return data
        except requests.exceptions.RequestException as e:
            logger.error(f"Error getting stats: {e}")
            return None
    
    def assign_variant(self, experiment_id: int, user_id: int) -> Optional[str]:
        """Назначает вариант пользователю"""
        try:
            response = self.session.get(
                f"{self.base_url}/api/experiments/{experiment_id}/assign/{user_id}",
                timeout=10
            )
            response.raise_for_status()
            data = response.json()
            return data.get("variant")
        except requests.exceptions.RequestException as e:
            logger.error(f"Error assigning variant: {e}")
            return None
    
    def track_event(self, user_id: int, experiment_id: int, variant: str, event_type: str) -> bool:
        """Отслеживает событие (клик, просмотр)"""
        try:
            response = self.session.post(
                f"{self.base_url}/api/events",
                json={
                    "user_id": user_id,
                    "experiment_id": experiment_id,
                    "variant": variant,
                    "event_type": event_type
                },
                timeout=10
            )
            response.raise_for_status()
            return True
        except requests.exceptions.RequestException as e:
            logger.error(f"Error tracking event: {e}")
            return False
    
    def delete_experiment(self, experiment_id: int, user_id: int) -> bool:
        """Удаляет эксперимент (только для админа или владельца)"""
        try:
            response = self.session.delete(
                f"{self.base_url}/api/experiments/{experiment_id}",
                params={"user_id": user_id},
                timeout=10
            )
            response.raise_for_status()
            # Очищаем кеш
            cache_keys = [k for k in self.cache.keys() if str(experiment_id) in k]
            for key in cache_keys:
                del self.cache[key]
            return True
        except requests.exceptions.RequestException as e:
            logger.error(f"Error deleting experiment: {e}")
            return False

# Создаем глобальный экземпляр клиента
from config import bot_config
api_client = APIClient(bot_config.api_url)