class BaseAIProvider:
    """Base interface fro future AI providers"""

    def generate_reply(self, message: str) -> str:
        raise NotImplementedError


class MockAIProvider:
    """Mock provider used for local development and testing"""
    def generate_reply(self, message: str) -> str:
        return f"AI 回覆: 已收到你的訊息「{message}」"

def get_ai_provider(provider_name: str = "mock") -> BaseAIProvider:
    if provider_name == "mock":
        return MockAIProvider()

    raise ValueError(f"Unsupported AI provider: {provider_name}")
