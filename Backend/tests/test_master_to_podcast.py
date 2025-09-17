import pytest
from unittest.mock import Mock, patch, MagicMock
from app.services.master_to_podcast import PodcastGenerator
from config import Config


class FakeMessage:
    def __init__(self, content):
        self.content = content

class FakeChoice:
    def __init__(self, content):
        self.message = FakeMessage(content)

class FakeResponse:
    def __init__(self, content):
        self.choices = [FakeChoice(content)]

class FakeCompletions:
    def __init__(self, content):
        self.content = content

    def create(self, **kwargs):
        return FakeResponse(self.content)
    
class FakeChat:
    def __init__(self, content):
        self.completions = FakeCompletions(content)

class FakeOpenAIClient:
    def __init__(self, content):
        self.chat = FakeChat(content)
    
def test_generate_one_person_script():
    expected_content = "This is a fake one-person podcast script.\n"
    fake_client = FakeOpenAIClient(expected_content)
    pg = PodcastGenerator(client=fake_client)
    prompt = "Write a podcast script about AI."
    result = pg.generate_one_person_script(model="dummy", prompt=prompt)
    assert result == expected_content

def test_generate_two_person_script():
    fake_script = "1: Hello there\n2: Hi, how are you?\n1: Doing well.\n"
    fake_client = FakeOpenAIClient(fake_script)
    pg = PodcastGenerator(client=fake_client)
    prompt = "Write a two-person podcast script about AI."
    result = pg.generate_two_person_script(model="dummy", prompt=prompt)
    expected_result = fake_script
    assert result == expected_result

def test_init_no_client_no_key(monkeypatch):
    monkeypatch.setattr(Config, "OPENAI_API_KEY", "")
    with pytest.raises(ValueError, match="Key is not configured"):
        PodcastGenerator(client=None)


