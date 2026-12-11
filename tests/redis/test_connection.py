from service_checks import redis_connection


def test_connection():
    redis_connection()
