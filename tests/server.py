import json

import httpx2
from pydantic import JsonValue


class FakeWiziShop:
    def __init__(self, account: JsonValue) -> None:
        self.account = account
        self.content = ""
        self.requests: list[httpx2.Request] = []

    def respond(self, content: JsonValue) -> None:
        self.content = json.dumps(content)

    def respond_text(self, text: str) -> None:
        self.content = text

    def handle(self, request: httpx2.Request) -> httpx2.Response:
        if request.url.path == "/v3/auth/login":
            return httpx2.Response(status_code=httpx2.codes.OK, json=self.account)

        self.requests.append(request)
        return httpx2.Response(
            status_code=httpx2.codes.OK,
            content=self.content,
            headers={"content-type": "application/json"},
        )
