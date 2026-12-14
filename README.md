# 📞 Suspect on Line 2

An interactive mystery voice AI agent built for the **Twilio Voice AI Hackathon (Track 2: The Voice-First NPC)**.

Callers play a detective interrogating **Vikram**, the nervous night manager of the Royal Heritage Museum in Mumbai, after a priceless 17th-century painting (*The Monsoon Crown*) vanishes from Gallery 4.

## ✨ Key Features
- **Real-Time Voice & Interruptions:** Powered by **Twilio Conversation Relay**, handling live speech-to-text, text-to-speech, turn-taking, and mid-sentence caller interruptions over WebSockets.
- **Dynamic Stress Engine (Tool Calling):** Google Gemini (`gemini-3.5-flash-lite`) calls a Python `update_stress` tool after every tough question, dynamically adjusting Vikram's stress score (0–100). Above 60, he gets defensive and stutters; above 75, he cracks and confesses.
- **Persistent Caller Memory:** Saves each caller's phone number, call count, and Vikram's stress level in `memory.json`. If you hang up and call back, Vikram remembers you and picks up right where the interrogation left off.

## 🛠️ Architecture
1. Caller dials the Twilio phone number.
2. Twilio hits the `/twiml` FastAPI endpoint, which returns TwiML connecting the call to **Conversation Relay** (`wss://<host>/ws`).
3. Conversation Relay streams transcribed caller speech as JSON over the WebSocket to `main.py`.
4. FastAPI passes the prompt to **Google Gemini** (`gemini-3.5-flash-lite`) along with Vikram's persona, caller history, and the `update_stress` tool.
5. Gemini executes the stress tool if needed and streams the spoken response back to Twilio Conversation Relay.

## 🚀 Run Locally
1. Clone the repository:
   ```bash
   git clone [https://github.com/Shivam92026/suspect-on-line-2.git](https://github.com/Shivam92026/suspect-on-line-2.git)
   cd suspect-on-line-2
   ```
2. Create a virtual environment and install dependencies:
   ```bash
   python -m venv venv
   venv\Scripts\activate
   pip install -r requirements.txt
   ```
3. Create a `.env` file in the root folder and add your Google AI Studio key:
   ```env
   GEMINI_API_KEY=your_api_key_here
   ```
4. Test Vikram's logic in the terminal (no phone call needed):
   ```bash
   python test_vikram.py
   ```
5. Start the live Twilio WebSocket server:
   ```bash
   uvicorn main:app --reload
   ```

## 📄 License
This project is licensed under the MIT License — see the [LICENSE](LICENSE) file for details.
