import asyncio
import json
import os
from dotenv import load_dotenv
from fastapi import FastAPI, Request, WebSocket, WebSocketDisconnect
from fastapi.responses import Response
from google import genai
from google.genai import types

load_dotenv()

app = FastAPI()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

MEMORY_FILE = "memory.json"

def load_memory() -> dict:
    if os.path.exists(MEMORY_FILE):
        with open(MEMORY_FILE, "r") as f:
            return json.load(f)
    return {}

def save_memory(data: dict):
    with open(MEMORY_FILE, "w") as f:
        json.dump(data, f, indent=2)

@app.post("/twiml")
async def twiml_endpoint(request: Request):
    """Tells Twilio to connect the live phone call to our WebSocket via Conversation Relay."""
    host = request.headers.get("host")
    ws_url = f"wss://{host}/ws"
    
    xml_response = f"""<?xml version="1.0" encoding="UTF-8"?>
<Response>
    <Connect>
        <ConversationRelay url="{ws_url}" welcomeGreeting="Hello? Yes, this is Vikram from the museum... look, I already told the security guard everything I know!" />
    </Connect>
</Response>"""
    return Response(content=xml_response, media_type="application/xml")

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """Handles real-time speech text from Twilio Conversation Relay."""
    await websocket.accept()
    print("📞 WebSocket connected!")

    caller_number = "unknown"
    memory = load_memory()
    state = {"stress": 20, "calls": 1}
    chat = None

    def update_stress(change: int, reason: str) -> str:
        """Updates Vikram's stress level based on how tough the detective's question is."""
        state["stress"] = max(0, min(100, state["stress"] + change))
        memory[caller_number] = state
        save_memory(memory)
        print(f"🧠 [STRESS] {caller_number}: {change:+d} -> {state['stress']}/100 ({reason})")
        return f"Current stress level is now {state['stress']}/100."

    try:
        while True:
            raw_msg = await websocket.receive_text()
            data = json.loads(raw_msg)
            msg_type = data.get("type")

            if msg_type == "setup":
                caller_number = data.get("from", "unknown")
                if caller_number in memory:
                    state["stress"] = memory[caller_number].get("stress", 20)
                    state["calls"] = memory[caller_number].get("calls", 1) + 1
                memory[caller_number] = state
                save_memory(memory)

                returning_note = (
                    f"This detective has called you before (Call #{state['calls']}). "
                    f"Your current stress level from last time is {state['stress']}/100. Mention that they are calling you AGAIN."
                    if state["calls"] > 1
                    else "This is the first time this detective is calling you. Starting stress is 20/100."
                )

                system_instruction = f"""
                You are Vikram, the nervous night manager of the Royal Heritage Museum in Mumbai.
                A priceless 17th-century painting ("The Monsoon Crown") vanished from Gallery 4 last night at 11:30 PM.
                The caller is a detective interrogating you over a live phone call.

                {returning_note}

                RULES:
                - Keep every reply very short (1 to 2 sentences max) so it sounds natural and fast on a phone call.
                - Never use markdown, asterisks, or emojis—your text is spoken aloud.
                - Never break character. Never say you are an AI.
                - Cover story: You were in the basement checking the fuse box from 11:15 PM to 11:45 PM.
                - The truth (hide this unless your stress goes above 75): You disabled the Gallery 4 camera at 11:20 PM because someone paid off your gambling debts.
                - After EVERY tough or accusatory question, call `update_stress` to raise stress (+15 to +25). If polite, lower it (-5).
                - Above 60 stress, get defensive and stutter slightly. Above 75, crack and confess to turning off the camera.
                """

                chat = client.chats.create(
                    model="gemini-3.5-flash-lite",
                    config=types.GenerateContentConfig(
                        system_instruction=system_instruction,
                        tools=[update_stress],
                        temperature=0.7,
                    ),
                )
                print(f"✅ Setup complete for {caller_number} (Call #{state['calls']}, Stress: {state['stress']})")

            elif msg_type == "prompt":
                user_speech = data.get("voicePrompt", "")
                print(f"🕵️ Detective: {user_speech}")

                if chat and user_speech:
                    # Run Gemini in a background thread so the WebSocket stays responsive
                    response = await asyncio.to_thread(chat.send_message, user_speech)
                    reply_text = response.text or "I... I don't know what to say."
                    print(f"😰 Vikram: {reply_text}")

                    await websocket.send_text(json.dumps({
                        "type": "text",
                        "token": reply_text,
                        "last": True
                    }))

            elif msg_type == "interrupt":
                print(f"⚡ Caller interrupted Vikram! (Utterance cut off: {data.get('utteranceUntilInterrupt', '')})")

    except WebSocketDisconnect:
        print(f"📴 Call ended with {caller_number}.")