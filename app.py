import os
from dotenv import load_dotenv
from flask import Flask, Response, request
from twilio.http.http_client import TwilioHttpClient
from twilio.rest import Client
from twilio.twiml.voice_response import Record, VoiceResponse

# Import the logic from your coach.py file
from coach import generate_vibe_check

load_dotenv()

app = Flask(__name__)

# Initialize Twilio Client
account_sid = os.getenv("TWILIO_ACCOUNT_SID")
auth_token = os.getenv("TWILIO_AUTH_TOKEN")
twilio_number = os.getenv("TWILIO_PHONE_NUMBER")

# SSL bypass for corporate proxy (Zscaler).
# trust_env=False stops requests from letting env vars like REQUESTS_CA_BUNDLE
# override verify=False (which is what Zscaler's cert injection does).
_http_client = TwilioHttpClient()
_http_client.session.verify = False
_http_client.session.trust_env = False

twilio_client = Client(account_sid, auth_token, http_client=_http_client)

@app.route("/voice/incoming", methods=["POST"])
def incoming_call():
    """Twilio hits this the moment the phone rings."""
    # Twilio sends 'From' in the initial POST
    from_number = request.form.get("From", "")
    
    # Construct callback URL and pass the caller number in the query string
    base_url = request.url_root.rstrip("/")
    transcribe_callback = f"{base_url}/voice/transcription?caller={from_number}"

    response = VoiceResponse()
    response.say(
        "Welcome to the Sarcastic Sales Coach. Pitch me your best. "
        "I'll text you my thoughts after you hang up. Go!",
        voice="alice",
    )
    
    # record the call and set the callback
    response.record(
        transcribe=True,
        transcribe_callback=transcribe_callback,
        transcribe_callback_method="POST", 
        timeout=10,
        play_beeps=True,
    )

    return Response(str(response), mimetype="text/xml")

@app.route("/voice/transcription", methods=["GET", "POST"])
def transcription_callback():
    """Twilio hits this ~30-60 seconds after the call ends."""
    # 1. Identify who to text (from our custom URL param)
    caller = request.args.get("caller", "")
    
    # 2. Grab the transcript (works for both GET and POST)
    data = request.form if request.method == "POST" else request.args
    transcript = data.get("TranscriptionText", "").strip()
    status = data.get("TranscriptionStatus", "")

    print(f"\n--- [WEBHOOK] Transcription Received for {caller} ---")

    if status != "completed" or not transcript:
        print("--- [SKIP] Transcription empty or failed ---")
        return "", 204

    print(f"--- [TRANSCRIPT] '{transcript[:60]}...' ---")

    try:
        print("--- [AI] Asking Claude for the roast... ---")
        vibe_check = generate_vibe_check(transcript)
        
        print(f"--- [SMS] Sending to {caller}... ---")
        twilio_client.messages.create(
            body=vibe_check,
            from_=twilio_number,
            to=caller,
        )
        print("--- [SUCCESS] Vibe check delivered! ---")

    except Exception as e:
        print(f"--- [ERROR] {e} ---")
        return str(e), 500

    return "", 204

if __name__ == "__main__":
    app.run(debug=True, port=5000)
