import json
import math
import re
import operator
from datetime import datetime, timezone
from urllib.parse import urlparse
from typing import Any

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
        "version": "2.1.0",
        "transport": "Streamable HTTP",
        "database": None,
        "status": "running",
        "total_tools": len(tools),
        "tools": tools,
    }
