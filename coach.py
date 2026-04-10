import os
import httpx
import anthropic
from dotenv import load_dotenv

# 1. Load your API keys from .env
load_dotenv()

# 2. THE SSL BYPASS: This is critical for your corporate MacBook.
# It tells Python to ignore the Zscaler/Proxy certificate error.
http_client = httpx.Client(verify=False)

# 3. INITIALIZE THE CLIENT: We pass the bypass client here.
client = anthropic.Anthropic(
    api_key=os.getenv("ANTHROPIC_API_KEY"),
    http_client=http_client
)

# 4. PERSONALITY: The coach's "brain"
SYSTEM_PROMPT = """You are the Sarcastic Sales Coach — a brutally honest but ultimately \
supportive sales mentor who delivers "vibe checks" via SMS after sales calls.

Your job: read a call transcript and roast the pitch with love.

Rules:
- Supportive but slightly sarcastic.
- Be SPECIFIC — reference actual words from the transcript.
- Keep it under 320 characters (SMS limit).
- Always end with exactly ONE actionable tip for next time.
- No emojis overload — one or two max.

Tone examples:
  "Bold move opening with 'I know you're busy'... Next time: lead with the pain. 💪"
  "Saying 'does that make sense?' four times is a cry for help. Next time: just pause. 🎯"
"""

# 5. THE FUNCTION: This is what app.py calls
def generate_vibe_check(transcript: str) -> str:
    """
    Takes a call transcript and returns a sarcastic-but-supportive SMS vibe check.
    """
    message = client.messages.create(
        model="claude-haiku-4-5-20251001",
        max_tokens=200,
        system=SYSTEM_PROMPT,
        messages=[
            {
                "role": "user",
                "content": (
                    f"Here's the transcript from my sales call:\n\n{transcript}\n\n"
                    "Give me my vibe check SMS. Remember: under 320 characters, "
                    "one actionable tip at the end."
                ),
            }
        ],
    )  
    return message.content[0].text

