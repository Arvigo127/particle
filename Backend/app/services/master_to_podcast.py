# The logic for generating podcasts

from openai import OpenAI
from config import Config

class PodcastGenerator:

    def __init__(self, client=None):
        self.openai_key = Config.OPENAI_API_KEY

        #client is usually None, in which case it connects to openAI. 
        #we have the option of a paramater for dependency injection when testing, in which case we don't care about 
        #the open ai api key. 
        if client is None and not self.openai_key:
            raise ValueError("Key is not configured")

        if client is not None:
            self.client = client 
        else:
            self.client = OpenAI(api_key=self.openai_key)

    def generate_one_person_script(self, model, prompt):
        completion = self.client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": """You are a podcast writer. Transform the given article into a simple, conversational script for ONE SPEAKER with:
                1. Hook and outro
                3. Keep it engaging and informative
                4. Respond in plain text without headers, sections, or markdown formatting - use only complete sentences
                5. The script should read like a normal passage of text
                6. The script must be 300 words long, or else it will be rejected
                7. You must not use acronyms"""},
                {"role": "user", "content": prompt},
            ],
            temperature=0.9,
            max_tokens=4096
        )
        result: str = completion.choices[0].message.content
        remove_white = result.split('\n')

        script = ""

        for w in remove_white:
            if w != "":
                script = script + w + "\n"
        return script
    
    def generate_two_person_script(self, model, prompt):
        completion = self.client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": """You are a podcast writer. Create a simple, converstaional script for TWO SPEAKERS with:
                1. Hook and outro
                3. Keep it engaging and informative
                4. Respond in plain text without headers, sections, or markdown formatting - use only complete sentences
                5. The script should read like a normal passage of text
                6. Present the script as a sequence of lines in the following repeating numbered format only:
                    1: Speaker One dialogue
                    2: Speaker Two dialogue
                    1: Speaker One dialogue
                    2: Speaker Two dialogue
                    ...
                     and so on, alternating between 1 and 2
                7. You must not use acronyms
                8. The script must be 300 words long, or else it will be rejected"""},
                {"role": "user", "content": prompt},
            ],
            temperature=0.9,
            max_tokens=4096
        )
        result: str = completion.choices[0].message.content

        remove_white = result.split('\n')

        script = ""

        for w in remove_white:
            if w != "":
                script = script + w + "\n"
        return script


"""
 Adapts a 'master article' into a podcast script
 Script to be fed as is to TTS function

"""