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
