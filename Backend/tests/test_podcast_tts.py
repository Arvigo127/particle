import pytest
from pathlib import Path
from app.services.podcast_tts import PodcastTTS
from unittest.mock import MagicMock, patch

# Create a fake TTS client to avoid real API calls.
class FakeTTS:
    def synthesize_speech(self, request):
        # The real client returns a 'response' with 'audio_content'
        class FakeResponse:
            audio_content = b"fake_audio_data"
        return FakeResponse()


def fake_tts_instance():
    return FakeTTS()

def test_empty_script(tmp_path):
    output_file = tmp_path / "output.mp3"
    with pytest.raises(ValueError, match="No script attached"):
        # Provide an empty script and the fake TTS client.
        p = PodcastTTS()
        p.one_speaker_tts(str(output_file), "", 0, tts_client=fake_tts_instance())

def test_one_speaker_tts(tmp_path):
    output_file = tmp_path / "test_one_speaker.mp3"
    script = "Hello, this is a test."
    
    # Provide the fake client here
    p = PodcastTTS()
    p.one_speaker_tts(str(output_file), script, 2, fake_tts_instance())
    
    # Verify the file is written with expected content
    assert output_file.exists()
    with open(output_file, "rb") as f:
        content = f.read()
    assert content == b"fake_audio_data"

@patch("app.services.podcast_tts.AudioSegment.empty")
@patch("app.services.podcast_tts.AudioSegment.from_mp3")
def test_two_speaker_tts(mock_from_mp3, mock_empty, tmp_path):
    dummy_segment = MagicMock()
    # Override __iadd__ to accept any arguments and return dummy_segment.
    dummy_segment.__iadd__ = lambda *args, **kwargs: dummy_segment

    # Set export to a MagicMock and simulate file creation.
    def fake_export(output_filename, format):
        # Create an empty file to simulate export.
        Path(output_filename).write_bytes(b"")
    dummy_segment.export.side_effect = fake_export

    # Patch empty() and from_mp3() to always return our dummy segment.
    mock_empty.return_value = dummy_segment
    mock_from_mp3.return_value = dummy_segment

    output_file = tmp_path / "test_two_speaker.mp3"
    script = "1: Hello there\n2: Hi, how are you?\n1: Doing well."

    p = PodcastTTS()
    p.two_speaker_tts(
        str(output_file), script, voice1=0, voice2=1, tts_client=fake_tts_instance()
    )
    
    # Assert that export() was called once with the proper parameters.
    dummy_segment.export.assert_called_once_with(str(output_file), format="mp3")
    # Now, because our fake_export created the file, we expect the file to exist.
    assert output_file.exists()


def test_script_breakdown_valid_format():
    script = """
    1: Hello there
    2: Welcome to the show
    1: Glad to have you here
    """
    p = PodcastTTS()
    result = p.script_breakdown(script)
    assert result == [
        (1, "Hello there"),
        (2, "Welcome to the show"),
        (1, "Glad to have you here"),
    ]

def test_script_breakdown_invalid_format():
    script = """
    Hello, welcome to the podcast.
    Glad to have you here
    """
    with pytest.raises(ValueError) as exc_info:
        p = PodcastTTS()
        p.script_breakdown(script)
    error_msg = str(exc_info.value)
    assert "Invalid" in error_msg
