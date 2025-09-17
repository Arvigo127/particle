from google.cloud import texttospeech
from pydub import AudioSegment
import os
from config import GCS_CRED_PATH
import re

class PodcastTTS:
  def script_breakdown(self, script):
      """
      Splits the script into tuples of (speaker_number, dialogue_text).
      Each line must match the pattern '<number>: <text>'.
      """
      lines = script.strip().split('\n')
      parsed_lines = []

      print(lines)

      for line in lines:
          line = line.strip()
          match = re.match(r"^(\d+):\s*(.+)$", line)
          # Raises error if string is in invalid format
          if not match:
              print("problem with line " + str(line) + " " + str(type(line)))
              raise ValueError(f"Invalid script line format: '{line}'. "
                              "Each line must start with a number, then a colon, "
                              "e.g. '1: Hello there.'")
          speaker_number = int(match.group(1))
          dialogue_text = match.group(2)

          if speaker_number not in (1, 2):
            raise ValueError(
                f"Invalid speaker number: {speaker_number}. Only '1' or '2' are allowed."
            )
          
          parsed_lines.append((speaker_number, dialogue_text))

      return parsed_lines



  def generate_speech(self, script, voice, output_filename, tts_client=None):
      """
      Convert a script to speech and save the audio as an MP3 file.
      
      Parameters:
        output_filename (str): Path to save the audio file.
        voice (str): Code to select synthesised voice
        script (str): The script to convert to speech.
        
      Raises:
        ValueError: If the script is empty.
      """
      if not script:
          raise ValueError("Script cannot be empty")
      
      if tts_client is None:
        tts_client = texttospeech.TextToSpeechClient.from_service_account_json(GCS_CRED_PATH)

      voice_params = texttospeech.VoiceSelectionParams(
          language_code=voice[:5],  
          name=voice,
          ssml_gender=texttospeech.SsmlVoiceGender.FEMALE,
      )

      audio_config = texttospeech.AudioConfig(
          audio_encoding=texttospeech.AudioEncoding.MP3
      )

      response = tts_client.synthesize_speech(
          request={"input": texttospeech.SynthesisInput(text=script), 
                  "voice": voice_params, 
                  "audio_config": audio_config}
      )

      with open(output_filename, "wb") as f:
          f.write(response.audio_content)

  def concatenate_audio(self, output_filename, segments):
      """
      Concatenates multiple MP3 audio segments into a single MP3 file.
      
      Parameters:
        output_filename (str): Path to save the final concatenated audio file.
        segments (list of str): List of file paths to MP3 segments to concatenate.
      """
      combined = AudioSegment.empty()
      for segment in segments:
          audio = AudioSegment.from_mp3(segment)
          combined += audio

      combined.export(output_filename, format="mp3")

  def two_speaker_tts(self, output_filename : str, script, voice1, voice2, tts_client=None):
      """
      Generates a two-speaker conversation from a script.
      
      Parameters:
        output_filename (str): Path to save the audio file.
        script (str): The dialogue script.
        voice1 (int): Index for the first speaker's voice.
        voice2 (int): Index for the second speaker's voice.

      Voice List:
        - Even number = Male
        - Odd number = Female
        - 0,1 = English accent
        - 2,3 = American accent
        - 4,5 = Australian accent

      """

      voice1 = 2

      voice2 = 3

      if not script:
          raise ValueError("No script attached")
      
      if not isinstance(voice1, int) or not (0 <= voice1 <= 5) or not isinstance(voice2, int) or not (0 <= voice2 <= 5):
          print(str(voice1) + str(voice2))
          raise ValueError("Voice values must be integers between 0 and 5")
      
      if voice1 == voice2:
          raise ValueError("Voices must be different")

      # Separate each speaker in the generated podcast script
      gen_script = self.script_breakdown(script)

      # Dictionary of available voices
      voices = {0: "en-GB-Chirp-HD-D", 1: "en-GB-Chirp-HD-O", 2: "en-US-Chirp-HD-D", 
                3: "en-US-Chirp-HD-F", 4: "en-AU-Chirp-HD-D", 5: "en-AU-Chirp-HD-F"}

      switch = True
      temp_files = []

      # Iterate through script and create an mp3 file for each line
      for i, (speaker, text) in enumerate(gen_script):
          temp_filename = f"segment_{i}.mp3"
          # Switch voice value
          voice_name = voices[voice1] if switch else voices[voice2]
          switch = not switch
          self.generate_speech(text, voice_name, temp_filename, tts_client)
          temp_files.append(temp_filename)

      # Combine created files
      self.concatenate_audio(output_filename, temp_files)

      # Clean up temporary files
      for file in temp_files:
          os.remove(file)


  def one_speaker_tts(self, output_filename, script, voice, tts_client=None):
      """
      Convert a script to speech and save the audio as an MP3 file.
      
      Parameters:
        output_filename (str): Path to save the audio file.
        voice (str): Code to select synthesised voice
        script (str): The script to convert to speech.

      Voice List:
        - Even number = Male
        - Odd number = Female
        - 0,1 = English accent
        - 2,3 = American accent
        - 4,5 = Australian accent
        
      Raises:
        ValueError: If the script is empty.
        ValueError: If voice is not int or beteween 0 and 5
      """
      if not script:
          raise ValueError("No script attached")

      if not isinstance(voice, int) or not (0 <= voice <= 5):
          raise ValueError("Voice values must be integers between 0 and 5")
            
      voices = {0: "en-GB-Chirp-HD-D", 1: "en-GB-Chirp-HD-O", 2: "en-US-Chirp-HD-D", 
                3: "en-US-Chirp-HD-F", 4: "en-AU-Chirp-HD-D", 5: "en-AU-Chirp-HD-F"}
                
      self.generate_speech(script, voices[voice], output_filename, tts_client)



  """
  Sample Input (2 speakers)
  "1: Welcome to the podcast
    2: Thanks for listening
    1: Hope you enjoy"

  Usually can't pronounce acronyms
  """



