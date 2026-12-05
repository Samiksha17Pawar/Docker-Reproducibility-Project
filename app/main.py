"""Run a small data-processing task using PostgreSQL and Redis."""

import os
import time
from datetime import datetime, timezone

import psycopg
import redis
from psycopg.rows import dict_row


def connect_postgres():
    """Connect to PostgreSQL, retrying while the database starts."""
    host = os.getenv("POSTGRES_HOST", "db")
    port = os.getenv("POSTGRES_PORT", "5432")
    database = os.getenv("POSTGRES_DB", "projectdb")
    user = os.getenv("POSTGRES_USER", "projectuser")
    password = os.getenv("POSTGRES_PASSWORD", "change_this_password")

    for attempt in range(1, 31):
        try:
            connection = psycopg.connect(
                host=host,
                port=port,
                dbname=database,
                user=user,
                password=password,
                connect_timeout=3,
                row_factory=dict_row,
            )
            print("Connected to PostgreSQL.")
            return connection
        except psycopg.OperationalError as error:
            print(f"Waiting for PostgreSQL ({attempt}/30): {error}")
            time.sleep(2)

    raise RuntimeError("Could not connect to PostgreSQL after 30 attempts.")


def connect_redis():
    """Connect to Redis and check that it responds."""
    client = redis.Redis(
        host=os.getenv("REDIS_HOST", "redis"),
        port=int(os.getenv("REDIS_PORT", "6379")),
        decode_responses=True,
        socket_connect_timeout=5,
    )
    for attempt in range(1, 31):
        try:
            client.ping()
            print("Connected to Redis.")
            return client
        except redis.RedisError as error:
            print(f"Waiting for Redis ({attempt}/30): {error}")
            time.sleep(2)

    raise RuntimeError("Could not connect to Redis after 30 attempts.")


def process_data(connection, cache):
    """Create a table, store a sample record, and cache its result."""
    with connection:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS processed_records (
                    id INTEGER PRIMARY KEY,
                    item_name TEXT NOT NULL,
                    quantity INTEGER NOT NULL,
                    processed_at TIMESTAMPTZ NOT NULL
                )
                """
            )
            cursor.execute(
                """
                INSERT INTO processed_records
                    (id, item_name, quantity, processed_at)
                VALUES (%s, %s, %s, %s)
                ON CONFLICT (id) DO UPDATE SET
                    item_name = EXCLUDED.item_name,
                    quantity = EXCLUDED.quantity,
                    processed_at = EXCLUDED.processed_at
                """,
                (1, "Sample data item", 25, datetime.now(timezone.utc)),
            )
            cursor.execute(
                "SELECT id, item_name, quantity FROM processed_records WHERE id = %s",
                (1,),
            )
            record = cursor.fetchone()

    cache.set("latest_processed_record", str(record))
    cache.set("pipeline_status", "completed")

    print(f"PostgreSQL record: {record}")
    print(f"Redis cached status: {cache.get('pipeline_status')}")
    print("Data-processing task completed successfully.")


def main():
    """Connect to both services, process data, and keep the app running."""
    connection = connect_postgres()
    cache = connect_redis()

    try:
        process_data(connection, cache)
        print("All services are connected. App container will remain running.")
        while True:
            time.sleep(60)
    except KeyboardInterrupt:
        print("Stopping application.")
    finally:
        connection.close()
        cache.close()


if __name__ == "__main__":
    main()
