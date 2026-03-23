import os
import weaviate
from weaviate.auth import Auth

_client: weaviate.WeaviateClient | None = None


def get_client() -> weaviate.WeaviateClient:
    global _client
    if _client is not None and _client.is_connected():
        return _client

    url = os.environ.get("WEAVIATE_URL", "http://localhost:8080")
    api_key = os.environ.get("WEAVIATE_API_KEY", "").strip()
    openai_key = os.environ.get("OPENAI_API_KEY", "")
    headers = {"X-OpenAI-Api-Key": openai_key}

    if api_key:
        _client = weaviate.connect_to_weaviate_cloud(
            cluster_url=url,
            auth_credentials=Auth.api_key(api_key),
            headers=headers,
        )
    else:
        host = url.replace("http://", "").replace("https://", "").split(":")[0]
        port_str = url.split(":")[-1] if ":" in url.replace("http://", "") else "8080"
        try:
            port = int(port_str)
        except ValueError:
            port = 8080
        _client = weaviate.connect_to_local(
            host=host,
            port=port,
            headers=headers,
        )

    return _client
