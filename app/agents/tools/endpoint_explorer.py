import json
import re
from langchain_core.tools import tool


STOP_WORDS = {
    'the', 'a', 'an', 'to', 'for', 'of', 'in', 'on',
    'used', 'find', 'show', 'me', 'endpoint', 'api', 'please'
}

SYNONYMS = {
    'retrieve': 'get',
    'fetch': 'get',
    'list': 'get',
    'read': 'get',
    'create': 'post',
    'add': 'post',
    'remove': 'delete',
}


def normalize_tokens(text):
    tokens = re.findall(r'[a-zA-Z0-9]+', text.lower())
    return {
        SYNONYMS.get(token, token)
        for token in tokens
        if token not in STOP_WORDS
    }


def create_endpoint_explorer_tool(endpoints):
    if not isinstance(endpoints, list):
        raise TypeError('endpoints must be a list')

    @tool
    def endpoint_explorer(query: str = '', method: str = '') -> str:
        """Explore API endpoints using natural-language keywords and HTTP method."""
        normalized_method = method.strip().upper()

        allowed_methods = {
            'GET', 'POST', 'PUT', 'PATCH',
            'DELETE', 'OPTIONS', 'HEAD', 'TRACE'
        }

        if normalized_method and normalized_method not in allowed_methods:
            return 'Unsupported HTTP method.'

        query_tokens = normalize_tokens(query)
        matches = []

        for endpoint in endpoints:
            if not isinstance(endpoint, dict):
                continue

            if normalized_method and endpoint.get('method', '').upper() != normalized_method:
                continue

            searchable = ' '.join([
                str(endpoint.get('path', '')),
                str(endpoint.get('summary', '')),
                str(endpoint.get('operation_id', '')),
                ' '.join(str(tag) for tag in endpoint.get('tags', []))
            ])

            endpoint_tokens = normalize_tokens(searchable)

            if not query_tokens or query_tokens.issubset(endpoint_tokens):
                matches.append(endpoint)

        if not matches:
            return 'No matching API endpoints found.'

        return json.dumps(matches, indent=2, default=str)

    return endpoint_explorer
