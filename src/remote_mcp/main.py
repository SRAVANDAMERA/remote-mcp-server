import json
import math
import re
import operator
from datetime import datetime, timezone
from urllib.parse import urlparse
from typing import Any
from mcp.server.fastmcp import FastMCP
mcp = FastMCP(name='Remote Utility MCP Server', instructions='\n    A general-purpose utility MCP server.\n\n    Available capabilities:\n    - Mathematical calculations\n    - Text analysis\n    - JSON validation and formatting\n    - URL inspection\n    - Date and time information\n    - URL slug generation\n\n    Use the tools whenever the user needs these operations.\n    ', host='0.0.0.0', port=8000, stateless_http=True, json_response=True)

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
    operations = {'add': operator.add, 'subtract': operator.sub, 'multiply': operator.mul, 'divide': operator.truediv, 'power': operator.pow, 'modulo': operator.mod}
    operation = operation.lower().strip()
    if operation not in operations:
        return {'success': False, 'error': f'Unsupported operation: {operation}', 'supported_operations': list(operations.keys())}
    try:
        if operation in ('divide', 'modulo') and b == 0:
            return {'success': False, 'error': 'Division or modulo by zero is not allowed.'}
        result = operations[operation](a, b)
        if isinstance(result, complex) or (isinstance(result, float) and (not math.isfinite(result))):
            return {'success': False, 'error': 'The result is not a finite real number.'}
        return {'success': True, 'operation': operation, 'inputs': {'a': a, 'b': b}, 'result': result}
    except (OverflowError, ValueError, ZeroDivisionError) as exc:
        return {'success': False, 'error': str(exc)}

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
        return {'success': False, 'error': 'Text cannot be empty.'}
    words = re.findall('\\b\\w+\\b', text)
    sentences = [sentence for sentence in re.split('[.!?]+', text) if sentence.strip()]
    paragraphs = [paragraph for paragraph in text.splitlines() if paragraph.strip()]
    return {'success': True, 'characters': len(text), 'characters_without_spaces': len(re.sub('\\s', '', text)), 'words': len(words), 'sentences': len(sentences), 'paragraphs': len(paragraphs), 'average_word_length': round(sum((len(word) for word in words)) / len(words), 2) if words else 0}
@mcp.tool()
def json_formatter(json_string: str, indent: int=4) -> dict:
    """
    Validate and format a JSON string.

    Args:
        json_string: JSON content to validate.
        indent: Number of spaces used for formatting.
    """
    if not 0 <= indent <= 8:
        return {'success': False, 'error': 'Indent must be between 0 and 8.'}
    try:
        parsed = json.loads(json_string)
        return {'success': True, 'valid': True, 'formatted_json': json.dumps(parsed, indent=indent, ensure_ascii=False), 'data_type': type(parsed).__name__}
    except json.JSONDecodeError as exc:
        return {'success': False, 'valid': False, 'error': exc.msg, 'line': exc.lineno, 'column': exc.colno}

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
        if parsed.scheme not in ('http', 'https'):
            return {'success': False, 'error': 'Only HTTP and HTTPS URLs are supported.'}
        if not parsed.hostname:
            return {'success': False, 'error': 'A valid hostname is required.'}
        return {'success': True, 'original_url': url, 'scheme': parsed.scheme, 'hostname': parsed.hostname, 'port': parsed.port, 'path': parsed.path or '/', 'query_parameters': dict(__import__('urllib.parse', fromlist=['parse_qs']).parse_qs(parsed.query)), 'fragment': parsed.fragment, 'is_https': parsed.scheme == 'https'}
    except ValueError as exc:
        return {'success': False, 'error': str(exc)}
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
    return {'success': True, 'datetime_utc': now.isoformat(), 'date': now.strftime('%Y-%m-%d'), 'time': now.strftime('%H:%M:%S'), 'day': now.strftime('%A'), 'unix_timestamp': int(now.timestamp()), 'timezone': 'UTC'}

@mcp.tool()
def generate_slug(text: str) -> dict:
    """
    Convert text into an SEO-friendly URL slug.

    Example:
    Input:  "Building a Remote MCP Server!"
    Output: "building-a-remote-mcp-server"
    """
    if not text.strip():
        return {'success': False, 'error': 'Input text cannot be empty.'}
    slug = text.lower().strip()
    slug = re.sub('[^a-z0-9]+', '-', slug)
    slug = slug.strip('-')
    return {'success': True, 'original_text': text, 'slug': slug}
@mcp.tool()
def server_info() -> dict:
    """
    Return information about the Remote MCP Server.
    """
    tools = ['calculate', 'datetime_info', 'generate_slug', 'json_formatter', 'server_info', 'text_analyzer', 'url_inspector']
    return {'server_name': 'Remote Utility MCP Server', 'version': '2.1.0', 'transport': 'Streamable HTTP', 'database': None, 'status': 'running', 'total_tools': len(tools), 'tools': tools}
