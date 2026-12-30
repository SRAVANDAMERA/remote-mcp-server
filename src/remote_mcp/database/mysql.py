import os
import re
from contextlib import contextmanager

import pymysql
from dbutils.pooled_db import PooledDB
from dotenv import load_dotenv


# --------------------------------------------------
# ENVIRONMENT CONFIGURATION
# --------------------------------------------------

load_dotenv()

MYSQL_DATABASE_NAME = os.getenv(
    "MYSQL_DATABASE",
    "remote_mcp_db"
)

MYSQL_CONFIG = {
    "host": os.getenv("MYSQL_HOST", "127.0.0.1"),
    "port": int(os.getenv("MYSQL_PORT", "3306")),
    "user": os.getenv("MYSQL_USER", "root"),
    "password": os.getenv("MYSQL_PASSWORD", ""),
    "database": MYSQL_DATABASE_NAME,
    "charset": "utf8mb4",
    "cursorclass": pymysql.cursors.DictCursor,
    "connect_timeout": 10,
    "autocommit": False,
}


# --------------------------------------------------
# MYSQL CONNECTION POOL
# --------------------------------------------------

pool = PooledDB(
    creator=pymysql,
    mincached=1,
    maxcached=5,
    maxconnections=10,
    blocking=True,
    **MYSQL_CONFIG
)


@contextmanager
def get_db_connection():
    """
    Get a pooled MySQL connection.

    Connections are returned to the pool after use.
    """

    connection = pool.connection()

    try:
        yield connection
        connection.commit()

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


# --------------------------------------------------
# SQL IDENTIFIER VALIDATION
# --------------------------------------------------

def quote_identifier(name: str) -> str:
    """
    Validate and quote SQL table or column identifiers.
    """

    if not isinstance(name, str):
        raise ValueError("SQL identifier must be a string.")

    if not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", name):
        raise ValueError(f"Invalid SQL identifier: {name}")

    return f"`{name}`"


# --------------------------------------------------
# DATABASE CONNECTION TEST
# --------------------------------------------------

def check_database_connection() -> dict:
    """
    Check MySQL connectivity and return server information.
    """

    try:
        with get_db_connection() as connection:
            with connection.cursor() as cursor:
                cursor.execute("""
                    SELECT
                        VERSION() AS version,
                        DATABASE() AS database_name
                """)

                result = cursor.fetchone()

        return {
            "success": True,
            "database": result["database_name"],
            "mysql_version": result["version"],
            "message": "MySQL connection successful."
        }

    except pymysql.MySQLError as exc:
        return {
            "success": False,
            "error": str(exc)
        }