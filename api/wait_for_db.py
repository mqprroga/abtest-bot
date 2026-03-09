import time
import psycopg2
import os
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def wait_for_db():
    db_url = os.getenv("DATABASE_URL", "postgresql://user:password@db/abtest")
    # Парсим URL
    import re
    match = re.match(r'postgresql://(\w+):(\w+)@([^:/]+):?(\d*)/(\w+)', db_url)
    if match:
        user, password, host, port, dbname = match.groups()
        port = int(port) if port else 5432
    else:
        user, password, host, port, dbname = "user", "password", "db", 5432, "abtest"
    
    logger.info(f"Waiting for database {host}:{port}...")
    
    max_attempts = 30
    for i in range(max_attempts):
        try:
            conn = psycopg2.connect(
                host=host,
                port=port,
                user=user,
                password=password,
                dbname=dbname
            )
            conn.close()
            logger.info("Database is ready!")
            return True
        except psycopg2.OperationalError as e:
            logger.info(f"Attempt {i+1}/{max_attempts}: Database not ready yet...")
            time.sleep(2)
    
    logger.error("Could not connect to database after 30 attempts")
    return False

if __name__ == "__main__":
    wait_for_db()