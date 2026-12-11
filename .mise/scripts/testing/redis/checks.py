import uuid

from service_common import *


def redis_connection():
    assert exec_service("redis", "redis-cli", "PING") == "PONG"


def redis_operations():
    key = "test:" + uuid.uuid4().hex
    try:
        assert exec_service("redis", "redis-cli", "SET", key, "42", "EX", "60") == "OK"
        assert exec_service("redis", "redis-cli", "GET", key) == "42"
    finally:
        exec_service("redis", "redis-cli", "DEL", key)
