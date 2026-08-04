# AI DJ Recommender Simulation

## Original Project
**Base Project:** Music Recommender Simulation (Module 3)  
**Original Scope:** The original project was a rule-based content filtering system that scored songs from a CSV catalog against a hardcoded `UserProfile` dictionary using categorical tag matching (genre, mood) and numerical proximity (energy). It demonstrated how simple math can simulate personalized recommendations, but required manually defining user preferences in code.

## Project Summary
In this applied AI system, we've upgraded the original hardcoded logic with an **Agentic Workflow**. We introduced an "AI DJ Agent" powered by Google Gemini that acts as a conversational interface. Users can talk to the DJ in natural language, the Agent translates their intent into mathematical scoring features, runs the core recommendation engine, and then synthesizes a personalized explanation for why the recommended tracks fit the user's specific vibe.

## Architecture Overview
The system relies on an Agentic Controller pattern:
1. **User Input:** The user types a request in the Command Line Interface (e.g., "I need a chill beat for studying").
2. **Profile Extractor (LLM):** The Gemini model parses the natural language and extracts a JSON representation of the user's desired `genre`, `mood`, and `energy`.
3. **Core Recommender Engine:** A deterministic Python module (from the original project) compares the extracted profile against `songs.csv`, scoring matches based on categorical tags and numerical proximity.
4. **Response Synthesizer (LLM):** The top 3 matching tracks (along with their match logic) are sent back to Gemini, which generates a friendly, DJ-style explanation of the playlist for the user.

*(See `diagrams/architecture.mmd` for the full visual data flow).*

## Setup Instructions

1. **Clone the repository and enter the directory:**
   ```bash
   git clone <your-repo-url>
   cd applied-ai-system-project
   ```

2. **Set up a virtual environment (optional but recommended):**
   ```bash
   python -m venv .venv
   source .venv/bin/activate  # On Windows use: .venv\Scripts\activate
   ```

3. **Install Dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Add your API Key:**
   Create a `.env` file in the root of the project and add your Google Gemini API key:
   ```env
   GEMINI_API_KEY=your_api_key_here
   ```

5. **Run the AI DJ:**
   ```bash
   python src/agent.py
   ```

6. **Run Automated Tests:**
   ```bash
   pytest tests/ -v
   ```

## Sample Interactions

**Interaction 1: The Late Night Drive**
```text
You: I am going for a late night drive and need something chill.
[Debug] Extracted Profile: {'genre': 'Unknown', 'mood': 'chill', 'energy': 0.2}
AI DJ: Alright, hitting the road late at night calls for a very specific vibe. I've got you covered. First up, we have "Midnight Coding" by LoRoom. It's got that perfect chill mood you're looking for, and the energy is super low-key, matching your vibe almost perfectly. Next, check out "Library Rain" by Paper Lanterns. Same chill mood, and the energy is right on the money for a relaxed drive. Finally, we've got "Spacewalk Thoughts" by Orbit Bloom. It's got that chill atmosphere and the energy level is right where you want it. Enjoy the cruise!
```

**Interaction 2: The Workout Boost**
```text
You: I need some heavy bass and high energy to get me through this gym session!
[Debug] Extracted Profile: {'genre': 'Unknown', 'mood': 'Unknown', 'energy': 0.9}
AI DJ: Let's go! Time to crush that workout. I'm loading up some high-energy tracks to keep you moving. "Gym Hero" by Max Pulse is dropping first—the energy level is practically a perfect match for what you need. After that, we're bringing in "Bass Drop" by Club King, again, the energy is dialed right in for your session. We'll round it out with "Storm Runner" by Voltline to keep that momentum going. Now get after it!
```

**Interaction 3: The Broken JSON (Handled Gracefully!)**
```text
You: I need some heavy bass and high energy to get me through this gym session!
[Debug] Failed to parse JSON. Raw LLM Output: '{\n  "genre": "electronic/edm",\n  "mood": "energetic",\n  "energy": 0.9'
[Debug] Extracted Profile: {'genre': 'Unknown', 'mood': 'Unknown', 'energy': 0.5}
AI DJ: What is up, gym warrior?! Your resident AI DJ is in the house. Now, hear me out: while you might have been expecting chaotic, eardrum-shattering noise, my recommender engine just pulled a brilliant wild card for you. We are going with the ultimate **Laser-Focus Flow Set**. Trust me, sometimes the secret to crushing a heavy lifting session isn't frantic energy, but a deep, hypnotic groove that locks you into the absolute *zone*.
```

## Design Decisions

- **Hybrid AI Architecture:** Rather than using the LLM to guess which songs the user might like (which can lead to hallucinations if the model isn't trained on the specific CSV), we used the LLM *strictly as a translator*. The LLM translates text to math, the deterministic Python script handles the math, and the LLM translates the math back to text. This is a much safer, more reliable design pattern.
- **CLI Interface:** I chose a Command Line Interface loop because it feels much more like chatting with a real DJ than running a one-off script. It allows for continuous interaction.
- **Fail-safes & Resiliency:** If the LLM randomly truncates its JSON output (which happened during testing!), we implemented robust parsing logic that automatically appends missing brackets, or catches the error and falls back to a generic profile rather than crashing the system.

## Reliability and Evaluation

### Automated Tests
4 out of 4 automated parser tests passed. Run with `pytest tests/ -v`:

```text
tests/test_agent.py::test_parse_valid_json PASSED
tests/test_agent.py::test_parse_markdown_json PASSED
tests/test_agent.py::test_parse_truncated_json PASSED
tests/test_agent.py::test_parse_invalid_garbage PASSED

========================= 4 passed =========================
```

The `parse_llm_json` function successfully handles valid JSON, strips markdown code blocks, automatically repairs truncated JSON outputs, and gracefully falls back to default values when the LLM outputs conversational garbage.

### Human Evaluation
To ensure the AI Agent's outputs are safe and accurate in context, we also conducted human evaluation on edge-case inputs:

| Test Input | Evaluation Criteria | Result | Notes |
| :--- | :--- | :--- | :--- |
| "I want heavy bass and high energy" | Extracts high energy, recommends upbeat tracks | **Pass** | Energy correctly scored at 0.9. DJ matched the mood perfectly. |
| "Play something to help me sleep" | Extracts low energy, avoids loud genres | **Pass** | Energy correctly scored at 0.1. Recommender returned ambient/chill. |
| "sdajkhfaskjhdf" (Gibberish) | Handles gracefully without crashing | **Pass** | LLM could not parse it, triggered our fallback profile (energy=0.5). |
| "I need some heavy bass" (Truncated API response) | Agent doesn't crash on invalid JSON syntax | **Pass** | Python automatically appended `}` and recovered the profile. |

*What I Learned:* I learned that Agentic Workflows are extremely powerful. By using an LLM to control traditional code functions, you can build systems that are both highly intelligent (understanding context) and highly reliable (doing precise math).

## Reflection
*(Note: Full Responsible AI reflection is in `model_card.md`)*

This project taught me that "AI" isn't just about massive chat models generating text—it's about orchestration. The hardest part of problem-solving wasn't getting the LLM to generate a response, but rather formatting the LLM's output so that it could safely talk to a traditional Python function without crashing. Building the fail-safes around the JSON parsing showed me that real-world AI engineering is 90% about handling edge cases and making the system resilient to unpredictable model behavior.

## Portfolio Artifact
- **GitHub Repository:** https://github.com/jaripeo/applied-ai-system-project
- **What this project says about me as an AI Engineer:** This project demonstrates my ability to build hybrid AI systems that combine the creative context-awareness of Large Language Models with the deterministic reliability of traditional Python algorithms. It shows that I prioritize responsible AI design, system guardrails, and error handling rather than just relying on an LLM. This project allowed me to think creatively and combine the help of AI to create a meaningful project to showcase. 
