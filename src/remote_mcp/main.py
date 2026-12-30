import json
import math
import re
import operator
from datetime import datetime, timezone
from urllib.parse import urlparse
from typing import Any
from remote_mcp.database.mysql import (
    get_db_connection,
    quote_identifier,
    check_database_connection,
    MYSQL_DATABASE_NAME,
)

import pymysql


from mcp.server.fastmcp import FastMCP


# --------------------------------------------------
# MCP SERVER CONFIGURATION
# --------------------------------------------------

mcp = FastMCP(
    name="Remote Utility MCP Server",
    instructions="""
    A general-purpose utility MCP server.

    Available capabilities:
    - Mathematical calculations
    - Text analysis
    - JSON validation and formatting
    - URL inspection
    - Date and time information
    - URL slug generation

    Use the tools whenever the user needs these operations.
    """,
    host="0.0.0.0",
    port=8000,
    stateless_http=True,
    json_response=True,
)


# --------------------------------------------------
# TOOL 1: MATHEMATICAL CALCULATOR
# --------------------------------------------------

@mcp.tool()
def calculate(a: float, b: float, operation: str) -> dict:
    """
    Perform basic mathematical operations.

    Supported operations:
    add, subtract, multiply, divide, power, modulo.

    Args:
        a: First number.
        b: Second number.
        operation: Mathematical operation to perform.
    """

    operations = {
        "add": operator.add,
        "subtract": operator.sub,
        "multiply": operator.mul,
        "divide": operator.truediv,
        "power": operator.pow,
        "modulo": operator.mod,
    }

    operation = operation.lower().strip()

    if operation not in operations:
        return {
            "success": False,
            "error": f"Unsupported operation: {operation}",
            "supported_operations": list(operations.keys()),
        }

    try:
        if operation in ("divide", "modulo") and b == 0:
            return {
                "success": False,
                "error": "Division or modulo by zero is not allowed.",
            }

        result = operations[operation](a, b)

        if isinstance(result, complex) or (
            isinstance(result, float) and not math.isfinite(result)
        ):
            return {
                "success": False,
                "error": "The result is not a finite real number.",
            }

        return {
            "success": True,
            "operation": operation,
            "inputs": {"a": a, "b": b},
            "result": result,
        }

    except (OverflowError, ValueError, ZeroDivisionError) as exc:
        return {
            "success": False,
            "error": str(exc),
        }


# --------------------------------------------------
# TOOL 2: TEXT ANALYZER
# --------------------------------------------------

@mcp.tool()
def text_analyzer(text: str) -> dict:
    """
    Analyze text and return useful statistics.

    Provides:
    - Character count
    - Word count
    - Sentence count
    - Paragraph count
    - Average word length
    """

    if not text.strip():
        return {
            "success": False,
            "error": "Text cannot be empty.",
        }

    words = re.findall(r"\b\w+\b", text)
    sentences = [
        sentence
        for sentence in re.split(r"[.!?]+", text)
        if sentence.strip()
    ]

    paragraphs = [
        paragraph
        for paragraph in text.splitlines()
        if paragraph.strip()
    ]

    return {
        "success": True,
        "characters": len(text),
        "characters_without_spaces": len(
            re.sub(r"\s", "", text)
        ),
        "words": len(words),
        "sentences": len(sentences),
        "paragraphs": len(paragraphs),
        "average_word_length": (
            round(sum(len(word) for word in words) / len(words), 2)
            if words else 0
        ),
    }


# --------------------------------------------------
# TOOL 3: JSON FORMATTER AND VALIDATOR
# --------------------------------------------------

@mcp.tool()
def json_formatter(json_string: str, indent: int = 4) -> dict:
    """
    Validate and format a JSON string.

    Args:
        json_string: JSON content to validate.
        indent: Number of spaces used for formatting.
    """

    if not 0 <= indent <= 8:
        return {
            "success": False,
            "error": "Indent must be between 0 and 8.",
        }

    try:
        parsed = json.loads(json_string)

        return {
            "success": True,
            "valid": True,
            "formatted_json": json.dumps(
                parsed,
                indent=indent,
                ensure_ascii=False,
            ),
            "data_type": type(parsed).__name__,
        }

    except json.JSONDecodeError as exc:
        return {
            "success": False,
            "valid": False,
            "error": exc.msg,
            "line": exc.lineno,
            "column": exc.colno,
        }


# --------------------------------------------------
# TOOL 4: URL INSPECTOR
# --------------------------------------------------

@mcp.tool()
def url_inspector(url: str) -> dict:
    """
    Inspect a URL and extract its components.

    Returns:
    - Scheme
    - Domain
    - Port
    - Path
    - Query parameters
    - Fragment

    This tool parses URLs without making network requests.
    """

    try:
        parsed = urlparse(url.strip())

        if parsed.scheme not in ("http", "https"):
            return {
                "success": False,
                "error": "Only HTTP and HTTPS URLs are supported.",
            }

        if not parsed.hostname:
            return {
                "success": False,
                "error": "A valid hostname is required.",
            }

        return {
            "success": True,
            "original_url": url,
            "scheme": parsed.scheme,
            "hostname": parsed.hostname,
            "port": parsed.port,
            "path": parsed.path or "/",
            "query_parameters": dict(
                __import__("urllib.parse", fromlist=["parse_qs"])
                .parse_qs(parsed.query)
            ),
            "fragment": parsed.fragment,
            "is_https": parsed.scheme == "https",
        }

    except ValueError as exc:
        return {
            "success": False,
            "error": str(exc),
        }


# --------------------------------------------------
# TOOL 5: DATETIME INFORMATION
# --------------------------------------------------

@mcp.tool()
def datetime_info() -> dict:
    """
    Get current UTC date and time information.

    Returns:
    - Current UTC datetime
    - Date
    - Time
    - Day of the week
    - Unix timestamp
    """

    now = datetime.now(timezone.utc)

    return {
        "success": True,
        "datetime_utc": now.isoformat(),
        "date": now.strftime("%Y-%m-%d"),
        "time": now.strftime("%H:%M:%S"),
        "day": now.strftime("%A"),
        "unix_timestamp": int(now.timestamp()),
        "timezone": "UTC",
    }


# --------------------------------------------------
# TOOL 6: URL SLUG GENERATOR
# --------------------------------------------------

@mcp.tool()
def generate_slug(text: str) -> dict:
    """
    Convert text into an SEO-friendly URL slug.

    Example:
    Input:  "Building a Remote MCP Server!"
    Output: "building-a-remote-mcp-server"
    """

    if not text.strip():
        return {
            "success": False,
            "error": "Input text cannot be empty.",
        }

    slug = text.lower().strip()

    slug = re.sub(r"[^a-z0-9]+", "-", slug)
    slug = slug.strip("-")

    return {
        "success": True,
        "original_text": text,
        "slug": slug,
    }

# --------------------------------------------------
# MYSQL TOOL 8: TEST CONNECTION
# --------------------------------------------------

@mcp.tool()
def mysql_connection_test() -> dict:
    """
    Test MySQL database connectivity and return server information.
    """
    return check_database_connection()



# --------------------------------------------------
# MYSQL TOOL 9: CREATE TABLE
# --------------------------------------------------

@mcp.tool()
def create_table(
    table_name: str,
    columns: dict[str, str]
) -> dict:
    """
    Create a MySQL table.

    Example columns:
    {
        "id": "INT PRIMARY KEY AUTO_INCREMENT",
        "name": "VARCHAR(255) NOT NULL",
        "email": "VARCHAR(255) UNIQUE",
        "age": "INT",
        "created_at": "TIMESTAMP DEFAULT CURRENT_TIMESTAMP"
    }

    Supported definitions are intentionally restricted.
    """

    allowed_types = {
        "INT",
        "BIGINT",
        "INTEGER",
        "TEXT",
        "DATE",
        "DATETIME",
        "TIMESTAMP",
        "BOOLEAN",
        "DECIMAL(10,2)",
        "VARCHAR(100)",
        "VARCHAR(255)",
        "VARCHAR(500)",
        "INT NOT NULL",
        "BIGINT NOT NULL",
        "TEXT NOT NULL",
        "VARCHAR(100) NOT NULL",
        "VARCHAR(255) NOT NULL",
        "VARCHAR(500) NOT NULL",
        "VARCHAR(255) UNIQUE",
        "INT PRIMARY KEY",
        "BIGINT PRIMARY KEY",
        "INT PRIMARY KEY AUTO_INCREMENT",
        "BIGINT PRIMARY KEY AUTO_INCREMENT",
        "TIMESTAMP DEFAULT CURRENT_TIMESTAMP",
        "DATETIME DEFAULT CURRENT_TIMESTAMP",
    }

    try:
        table = quote_identifier(table_name)

        if not columns:
            return {
                "success": False,
                "error": "At least one column is required."
            }

        definitions = []

        for column_name, column_type in columns.items():

            column = quote_identifier(column_name)
            normalized_type = column_type.upper().strip()

            if normalized_type not in allowed_types:
                return {
                    "success": False,
                    "error": f"Unsupported column definition: {column_type}",
                    "allowed_definitions": sorted(allowed_types)
                }

            definitions.append(f"{column} {normalized_type}")

        query = f"""
            CREATE TABLE {table} (
                {", ".join(definitions)}
            )
        """

        with get_db_connection() as connection:
            with connection.cursor() as cursor:
                cursor.execute(query)

        return {
            "success": True,
            "message": f"MySQL table '{table_name}' created successfully.",
            "table": table_name,
            "columns": columns
        }

    except (ValueError, pymysql.MySQLError) as exc:
        return {
            "success": False,
            "error": str(exc)
        }


# --------------------------------------------------
# MYSQL TOOL 10: LIST TABLES
# --------------------------------------------------

@mcp.tool()
def list_tables() -> dict:
    """
    List all tables in the configured MySQL database.
    """

    try:
        with get_db_connection() as connection:
            with connection.cursor() as cursor:
                cursor.execute("SHOW TABLES")
                rows = cursor.fetchall()

        tables = [
            list(row.values())[0]
            for row in rows
        ]

        return {
            "success": True,
            "database": MYSQL_DATABASE_NAME,
            "total_tables": len(tables),
            "tables": tables
        }

    except pymysql.MySQLError as exc:
        return {
            "success": False,
            "error": str(exc)
        }


# --------------------------------------------------
# MYSQL TOOL 11: DESCRIBE TABLE
# --------------------------------------------------

@mcp.tool()
def describe_table(table_name: str) -> dict:
    """
    Return column names, data types, keys and nullability.
    """

    try:
        table = quote_identifier(table_name)

        with get_db_connection() as connection:
            with connection.cursor() as cursor:
                cursor.execute(f"SHOW COLUMNS FROM {table}")
                columns = cursor.fetchall()

        if not columns:
            return {
                "success": False,
                "error": f"Table '{table_name}' does not exist or has no columns."
            }

        return {
            "success": True,
            "table": table_name,
            "columns": columns
        }

    except (ValueError, pymysql.MySQLError) as exc:
        return {
            "success": False,
            "error": str(exc)
        }


# --------------------------------------------------
# MYSQL TOOL 12: DELETE TABLE
# --------------------------------------------------

@mcp.tool()
def delete_table(
    table_name: str,
    confirm: bool = False
) -> dict:
    """
    Drop a MySQL table.

    Requires confirm=True because this permanently deletes table data.
    """

    try:
        table = quote_identifier(table_name)

        if not confirm:
            return {
                "success": False,
                "message": "Table deletion requires confirmation.",
                "required_confirmation": True
            }

        with get_db_connection() as connection:
            with connection.cursor() as cursor:
                cursor.execute(
                    """
                    SELECT COUNT(*) AS total
                    FROM information_schema.tables
                    WHERE table_schema = DATABASE()
                    AND table_name = %s
                    """,
                    (table_name,)
                )

                result = cursor.fetchone()

                if result["total"] == 0:
                    return {
                        "success": False,
                        "error": "Table does not exist."
                    }

                cursor.execute(f"DROP TABLE {table}")

        return {
            "success": True,
            "message": f"Table '{table_name}' deleted successfully."
        }

    except (ValueError, pymysql.MySQLError) as exc:
        return {
            "success": False,
            "error": str(exc)
        }


# --------------------------------------------------
# MYSQL TOOL 13: DATABASE INFORMATION
# --------------------------------------------------

@mcp.tool()
def database_info() -> dict:
    """
    Return MySQL database name, server version,
    table count and database size.
    """

    try:
        with get_db_connection() as connection:
            with connection.cursor() as cursor:

                cursor.execute("""
                    SELECT
                        DATABASE() AS database_name,
                        VERSION() AS mysql_version
                """)

                database = cursor.fetchone()

                cursor.execute("""
                    SELECT
                        COUNT(*) AS total_tables,
                        COALESCE(SUM(data_length + index_length), 0)
                            AS size_bytes
                    FROM information_schema.tables
                    WHERE table_schema = DATABASE()
                """)

                stats = cursor.fetchone()

        return {
            "success": True,
            "database": database["database_name"],
            "mysql_version": database["mysql_version"],
            "total_tables": stats["total_tables"],
            "size_bytes": stats["size_bytes"]
        }

    except pymysql.MySQLError as exc:
        return {
            "success": False,
            "error": str(exc)
        }


@mcp.tool()
def insert_record(
    table_name: str,
    data: dict[str, Any]
) -> dict:
    """
    Insert a new record into a MySQL table.

    Args:
        table_name: Destination table.
        data: Column names and values to insert.
    """

    try:
        if not data:
            return {"success": False, "error": "Data cannot be empty."}

        table = quote_identifier(table_name)

        columns = [quote_identifier(col) for col in data]

        placeholders = ", ".join(["%s"] * len(data))

        query = f"""
            INSERT INTO {table}
            ({", ".join(columns)})
            VALUES ({placeholders})
        """

        with get_db_connection() as connection:
            with connection.cursor() as cursor:
                cursor.execute(query, tuple(data.values()))

                inserted_id = cursor.lastrowid
                affected_rows = cursor.rowcount

        return {
            "success": True,
            "message": "Record inserted successfully.",
            "inserted_id": inserted_id,
            "affected_rows": affected_rows
        }

    except (ValueError, pymysql.MySQLError) as exc:
        return {"success": False, "error": str(exc)}


@mcp.tool()
def read_records(
    table_name: str,
    limit: int = 20,
    offset: int = 0,
    filters: dict[str, Any] | None = None
) -> dict:
    """
    Read records from a MySQL table.

    Supports equality filters and pagination.
    """

    try:
        if not 1 <= limit <= 100:
            return {"success": False, "error": "Limit must be 1-100."}

        if offset < 0:
            return {"success": False, "error": "Offset cannot be negative."}

        table = quote_identifier(table_name)

        filters = filters or {}

        conditions = []
        values = []

        for column, value in filters.items():
            conditions.append(f"{quote_identifier(column)} = %s")
            values.append(value)

        where_clause = (
            "WHERE " + " AND ".join(conditions)
            if conditions else ""
        )

        query = f"""
            SELECT *
            FROM {table}
            {where_clause}
            LIMIT %s OFFSET %s
        """

        values.extend([limit, offset])

        with get_db_connection() as connection:
            with connection.cursor() as cursor:
                cursor.execute(query, tuple(values))
                records = cursor.fetchall()

        return {
            "success": True,
            "table": table_name,
            "total_returned": len(records),
            "limit": limit,
            "offset": offset,
            "records": records
        }

    except (ValueError, pymysql.MySQLError) as exc:
        return {"success": False, "error": str(exc)}


@mcp.tool()
def update_record(
    table_name: str,
    data: dict[str, Any],
    filters: dict[str, Any]
) -> dict:
    """
    Update records matching equality filters.

    Filters are mandatory to prevent accidental full-table updates.
    """

    try:
        if not data:
            return {"success": False, "error": "Update data cannot be empty."}

        if not filters:
            return {"success": False, "error": "At least one filter is required."}

        table = quote_identifier(table_name)

        assignments = [
            f"{quote_identifier(column)} = %s"
            for column in data
        ]

        conditions = [
            f"{quote_identifier(column)} = %s"
            for column in filters
        ]

        query = f"""
            UPDATE {table}
            SET {", ".join(assignments)}
            WHERE {" AND ".join(conditions)}
        """

        values = list(data.values()) + list(filters.values())

        with get_db_connection() as connection:
            with connection.cursor() as cursor:
                cursor.execute(query, tuple(values))
                affected_rows = cursor.rowcount

        return {
            "success": True,
            "message": "Update operation completed.",
            "affected_rows": affected_rows
        }

    except (ValueError, pymysql.MySQLError) as exc:
        return {"success": False, "error": str(exc)}


@mcp.tool()
def delete_record(
    table_name: str,
    filters: dict[str, Any],
    confirm: bool = False
) -> dict:
    """
    Delete records matching equality filters.

    Requires explicit confirmation and mandatory filters.
    """

    try:
        if not filters:
            return {
                "success": False,
                "error": "At least one filter is required."
            }

        if not confirm:
            return {
                "success": False,
                "message": "Deletion requires confirmation.",
                "required_confirmation": True
            }

        table = quote_identifier(table_name)

        conditions = [
            f"{quote_identifier(column)} = %s"
            for column in filters
        ]

        query = f"""
            DELETE FROM {table}
            WHERE {" AND ".join(conditions)}
        """

        with get_db_connection() as connection:
            with connection.cursor() as cursor:
                cursor.execute(query, tuple(filters.values()))
                affected_rows = cursor.rowcount

        return {
            "success": True,
            "message": "Delete operation completed.",
            "affected_rows": affected_rows
        }

    except (ValueError, pymysql.MySQLError) as exc:
        return {"success": False, "error": str(exc)}


@mcp.tool()
def search_records(
    table_name: str,
    search: str,
    columns: list[str] | None = None,
    limit: int = 20,
    offset: int = 0,
    filters: dict[str, Any] | None = None
) -> dict:
    """
    Search MySQL records using partial text matching.

    Args:
        table_name: Table to search.
        search: Search keyword.
        columns: Columns to search. If None, searches all columns.
        limit: Maximum records to return (1-100).
        offset: Pagination offset.
        filters: Optional equality filters.

    Example:
        search_records(
            table_name="users",
            search="john",
            columns=["name", "email"],
            limit=10
        )
    """

    try:
        if not search or not search.strip():
            return {
                "success": False,
                "error": "Search keyword cannot be empty."
            }

        if not 1 <= limit <= 100:
            return {
                "success": False,
                "error": "Limit must be between 1 and 100."
            }

        if offset < 0:
            return {
                "success": False,
                "error": "Offset cannot be negative."
            }

        table = quote_identifier(table_name)

        filters = filters or {}

        with get_db_connection() as connection:
            with connection.cursor() as cursor:

                # Get actual table columns
                cursor.execute(f"SHOW COLUMNS FROM {table}")
                table_columns = cursor.fetchall()

                available_columns = [
                    row["Field"] for row in table_columns
                ]

                if not available_columns:
                    return {
                        "success": False,
                        "error": "Table does not exist or has no columns."
                    }

                # Determine searchable columns
                if columns is None:
                    search_columns = available_columns
                else:
                    if not columns:
                        return {
                            "success": False,
                            "error": "At least one search column is required."
                        }

                    invalid_columns = [
                        col for col in columns
                        if col not in available_columns
                    ]

                    if invalid_columns:
                        return {
                            "success": False,
                            "error": "Invalid search columns.",
                            "invalid_columns": invalid_columns
                        }

                    search_columns = columns

                # Build search conditions
                search_conditions = [
                    f"CAST({quote_identifier(col)} AS CHAR) LIKE %s"
                    for col in search_columns
                ]

                search_values = [
                    f"%{search}%"
                    for _ in search_columns
                ]

                where_conditions = [
                    "(" + " OR ".join(search_conditions) + ")"
                ]

                values = search_values.copy()

                # Add equality filters
                for column, value in filters.items():

                    if column not in available_columns:
                        return {
                            "success": False,
                            "error": f"Invalid filter column: {column}"
                        }

                    where_conditions.append(
                        f"{quote_identifier(column)} = %s"
                    )

                    values.append(value)

                where_clause = " AND ".join(where_conditions)

                # Fetch matching records
                query = f"""
                    SELECT *
                    FROM {table}
                    WHERE {where_clause}
                    LIMIT %s OFFSET %s
                """

                values.extend([limit, offset])

                cursor.execute(query, tuple(values))
                records = cursor.fetchall()

                # Count total matching records
                count_query = f"""
                    SELECT COUNT(*) AS total
                    FROM {table}
                    WHERE {where_clause}
                """

                cursor.execute(
                    count_query,
                    tuple(
                        search_values + [
                            value for value in filters.values()
                        ]
                    )
                )

                total = cursor.fetchone()["total"]

        return {
            "success": True,
            "table": table_name,
            "search": search,
            "search_columns": search_columns,
            "total_matches": total,
            "total_returned": len(records),
            "limit": limit,
            "offset": offset,
            "records": records
        }

    except (ValueError, pymysql.MySQLError) as exc:
        return {
            "success": False,
            "error": str(exc)
        }


# --------------------------------------------------
# SERVER HEALTH INFORMATION
# --------------------------------------------------

@mcp.tool()
def server_info() -> dict:
    """
    Return information about the Remote MCP Server.
    """

    tools = [
    "calculate",
    "text_analyzer",
    "json_formatter",
    "url_inspector",
    "datetime_info",
    "generate_slug",
    "server_info",
    "mysql_connection_test",
    "create_table",
    "list_tables",
    "describe_table",
    "delete_table",
    "database_info",
    "insert_record",
    "read_records",
    "search_records",
    "update_record",
    "delete_record",
]

    return {
        "server_name": "Remote Utility MCP Server",
        "version": "2.0.0",
        "transport": "Streamable HTTP",
        "database": "MySQL",
        "status": "running",
        "total_tools": len(tools),
        "tools": tools,
    }
