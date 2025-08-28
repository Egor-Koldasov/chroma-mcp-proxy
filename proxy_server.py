# Bridge local server to HTTP
from fastmcp import FastMCP
from fastmcp.client.transports import StdioTransport
from fastmcp.server.proxy import ProxyClient
from pydantic import AnyHttpUrl
from fastmcp.server.auth import RemoteAuthProvider
from fastmcp.server.auth.providers.jwt import JWTVerifier


# Configure token validation for your identity provider
token_verifier = JWTVerifier(
    jwks_uri="https://langtools.eu.auth0.com/.well-known/jwks.json",
    issuer="https://langtools.eu.auth0.com/",
    audience="mcp-production-api",
)

auth = RemoteAuthProvider(
    token_verifier=token_verifier,
    authorization_servers=[AnyHttpUrl("https://langtools.eu.auth0.com/")],
    resource_server_url="https://lt-api.egor-koldasov.dev",
    # Optional: customize allowed client redirect URIs (defaults to localhost only)
    # allowed_client_redirect_uris=["http://localhost:*", "http://127.0.0.1:*"],
)


local_proxy = FastMCP.as_proxy(
    ProxyClient(
        StdioTransport(
            command="uvx",
            args=[
                "chroma-mcp",
                "--client-type",
                "persistent",
                "--data-dir",
                "/home/egor/data/chroma-data",
            ],
        )
    ),
    name="Local-to-HTTP Bridge",
    auth=auth,
)

# Run via HTTP for remote clients
if __name__ == "__main__":
    local_proxy.run(transport="http", host="0.0.0.0", port=3030)
