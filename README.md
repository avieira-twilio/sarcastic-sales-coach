# The Sarcastic Sales Coach 🎙️

A Twilio + Claude-powered app that records your sales calls and delivers a **"vibe check" SMS** afterward — critiquing your pitch in a supportive but slightly sarcastic tone.

Built with [Twilio Voice](https://www.twilio.com/docs/voice), [Twilio Transcription](https://www.twilio.com/docs/voice/api/recording-transcription), [Twilio Programmable SMS](https://www.twilio.com/docs/sms), and the [Anthropic Claude API](https://docs.anthropic.com).

---

## Demo

Call your Twilio number, do your pitch, hang up. ~60 seconds later you get a text like this:

> *"Bold move opening with 'I know you're busy'... we're all busy, my friend. Your close was solid though. Next time: lead with the pain point, not the apology. You've got this. 💪"*

---

## How it works

```
Caller dials Twilio number
        ↓
POST /voice/incoming
  → TwiML: greet the caller + start recording with transcription enabled
        ↓
  (call ends, Twilio transcribes the audio)
        ↓
POST /voice/transcription
  → send transcript to Claude API
  → Claude returns a sarcastic-but-supportive pitch critique
  → Twilio SMS delivers the vibe check to the caller's number
```

---

## Prerequisites

- Python 3.10+
- A [Twilio account](https://twilio.com/try-twilio) with a phone number that has **Voice + SMS** capabilities
- An [Anthropic API key](https://console.anthropic.com)
- [ngrok](https://ngrok.com/download) (for local development)

---

## Quickstart

### 1. Clone the repo

```bash
git clone https://github.com/avieira-twilio/sarcastic-sales-coach.git
cd sarcastic-sales-coach
```

### 2. Install dependencies

```bash
python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### 3. Configure environment variables

```bash
cp .env.example .env
```

Open `.env` and fill in your credentials:

```env
TWILIO_ACCOUNT_SID=ACxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
TWILIO_AUTH_TOKEN=your_auth_token_here
TWILIO_PHONE_NUMBER=+1xxxxxxxxxx
ANTHROPIC_API_KEY=sk-ant-xxxxxxxxxxxxxxxxxxxxxxxxxxxx
```

Find your Twilio credentials in the [Twilio Console](https://console.twilio.com).

### 4. Start the server

```bash
python app.py
```

### 5. Expose it with ngrok

In a new terminal:

```bash
ngrok http 5000
```

Copy the `https://` forwarding URL (e.g. `https://abc123.ngrok.io`).

### 6. Wire up your Twilio number

In the [Twilio Console](https://console.twilio.com):

1. Go to **Phone Numbers → Manage → Active Numbers** and select your number.
2. Under **Voice & Fax → A call comes in**, set:
   - **Webhook:** `https://abc123.ngrok.io/voice/incoming`
   - **HTTP method:** `POST`
3. Save.

### 7. Call your number and pitch away!

Hang up when you're done. Within ~60 seconds, the SMS vibe check will land on your phone.

---

## Project structure

```
sarcastic-sales-coach/
├── app.py          # Flask app — Twilio webhook routes
├── coach.py        # Claude API call + sarcastic coach prompt
├── requirements.txt
├── .env.example    # Environment variable template (safe to commit)
├── .env            # Your actual secrets — gitignored, never commit this
└── README.md
```

---

## Customizing the coach

The entire personality lives in the `SYSTEM_PROMPT` constant inside `coach.py`. Edit it freely to change the tone — meaner, kinder, more formal, fully unhinged. The structure is just a prompt.

---

## Corporate / proxy environments

If you're running this behind a corporate SSL proxy (e.g. Zscaler), you may hit `CERTIFICATE_VERIFY_FAILED` errors. Both `app.py` and `coach.py` include a ready-made bypass:

- **`coach.py`** passes `httpx.Client(verify=False)` to the Anthropic client.
- **`app.py`** sets `session.verify = False` and `session.trust_env = False` on the `TwilioHttpClient` to prevent the proxy's CA bundle from overriding the bypass.

> ⚠️ Only use `verify=False` in local development on a trusted network. Do not deploy this to production with SSL verification disabled.

---

## Deployment (optional)

For a persistent public URL without ngrok, you can deploy to [Railway](https://railway.app) or [Fly.io](https://fly.io) in minutes:

**Railway:**
```bash
railway init
railway up
```
Then update your Twilio webhook URL to the Railway-provided domain.

---

## License

MIT
