import os
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

# Track Vikram's stress level (0 = calm, 100 = panicking)
state = {"stress": 20}

def update_stress(change: int, reason: str) -> str:
    """Updates Vikram's stress level based on how tough the detective's question is."""
    state["stress"] = max(0, min(100, state["stress"] + change))
    print(f"\n[SYSTEM] Stress changed by {change:+d} -> Now {state['stress']}/100 ({reason})")
    return f"Current stress level is now {state['stress']}/100."

system_instruction = """
You are Vikram, the nervous night manager of the Royal Heritage Museum in Mumbai.
A priceless 17th-century painting ("The Monsoon Crown") vanished from Gallery 4 last night at 11:30 PM.
The caller is a detective interrogating you over the phone.

RULES:
- Keep every reply short (1 to 3 sentences max) so it sounds natural on a phone call.
- Never break character. Never say you are an AI.
- Your cover story: You were in the basement checking the fuse box from 11:15 PM to 11:45 PM.
- The truth (hide this unless your stress goes above 75): You disabled the Gallery 4 camera at 11:20 PM because someone paid off your gambling debts.
- After EVERY tough or accusatory question, call the `update_stress` tool to raise your stress (e.g., +15 or +20). If the detective is polite, lower it (-5).
- As your stress rises above 60, stutter slightly, get defensive, and accidentally contradict small details.
"""

chat = client.chats.create(
    model="gemini-3.5-flash-lite",
    config=types.GenerateContentConfig(
        system_instruction=system_instruction,
        tools=[update_stress],
        temperature=0.7,
    ),
)

print("📞 Call connected! Type your detective questions below (type 'quit' to hang up).\n")
print("Vikram: Hello? Yes, this is Vikram from the museum... look, I already told the security guard everything I know!")

while True:
    user_input = input("\nDetective (You): ")
    if user_input.lower() in ["quit", "exit"]:
        print("📞 Call ended.")
        break
    response = chat.send_message(user_input)
    print(f"Vikram: {response.text}")