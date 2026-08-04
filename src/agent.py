import os
import json
import requests
from dotenv import load_dotenv

from recommender import load_songs, recommend_songs

# Load environment variables
load_dotenv()

def generate_with_gemini(system_instruction: str, user_input: str, response_mime_type: str = "text/plain") -> str:
    """Helper function to call the Gemini REST API directly to avoid complex library dependencies."""
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        return "Error: GEMINI_API_KEY not found in .env file."
        
    api_url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-3.5-flash:generateContent?key={api_key}"
    headers = {'Content-Type': 'application/json'}
    
    payload = {
        "system_instruction": {
            "parts": {"text": system_instruction}
        },
        "contents": [{
            "parts": [{"text": user_input}]
        }],
        "generationConfig": {
            "responseMimeType": response_mime_type
        }
    }
    
    try:
        response = requests.post(api_url, headers=headers, json=payload)
        response.raise_for_status()
        data = response.json()
        return data['candidates'][0]['content']['parts'][0]['text']
    except Exception as e:
        print(f"[API Error] Failed to generate content: {e}")
        return ""

def parse_llm_json(response_text: str) -> dict:
    """Parses LLM output safely, handling markdown and truncated JSON."""
    try:
        clean_text = response_text.strip()
        if clean_text.startswith("```json"):
            clean_text = clean_text[7:]
        elif clean_text.startswith("```"):
            clean_text = clean_text[3:]
        if clean_text.endswith("```"):
            clean_text = clean_text[:-3]
        clean_text = clean_text.strip()
        
        # If the model randomly truncates the output, fix the JSON structure
        if not clean_text.endswith("}"):
            clean_text += "\n}"
            
        profile = json.loads(clean_text)
        return profile
    except Exception as e:
        print(f"[Debug] Failed to parse JSON. Raw LLM Output: {repr(response_text)}")
        return {"genre": "Unknown", "mood": "Unknown", "energy": 0.5}

def extract_user_profile(user_input: str) -> dict:
    """Uses Gemini to extract genre, mood, and target_energy from natural language."""
    system_instruction = (
        "You are a music profile extractor. Extract the user's preferred genre, mood, and target energy (0.0 to 1.0) "
        "from their request. Return ONLY a JSON object with keys: 'genre', 'mood', and 'energy'. "
        "If you are unsure about energy, default to 0.5."
    )
    
    response_text = generate_with_gemini(system_instruction, user_input, "application/json")
    return parse_llm_json(response_text)

def generate_dj_response(user_input: str, recommended_songs: list) -> str:
    """Uses Gemini to generate a friendly DJ response based on recommendations."""
    
    song_details = ""
    for idx, (song, score, reason) in enumerate(recommended_songs, 1):
        song_details += f"{idx}. {song['title']} by {song['artist']} (Genre: {song['genre']}, Mood: {song['mood']}, Energy: {song['energy']})\n"
        song_details += f"   Match Reason: {reason}\n"

    system_instruction = (
        "You are an energetic and helpful AI DJ. The user has asked for music recommendations. "
        "Your Recommender Engine has found the following matches based on their vibe.\n\n"
        f"Recommended Songs:\n{song_details}\n\n"
        "Write a short, engaging response to the user. Explain why these tracks fit their request perfectly. "
        "Keep it conversational and fun. Do not just list the math scores, translate the 'Match Reason' into human terms."
    )
    
    response_text = generate_with_gemini(system_instruction, user_input)
    if not response_text:
        return "I've got some great tracks lined up, but my DJ microphone is acting up (API Error). Check the raw scores!"
        
    return response_text

def main():
    print("🎵 Loading Music Catalog...")
    # Using relative path from the script execution location
    songs = load_songs("data/songs.csv")
    print(f"Loaded {len(songs)} songs. The AI DJ is ready to spin some tracks!\n")
    print("=" * 50)
    print("🎧 AI DJ: What kind of vibe are you looking for today? (Type 'quit' to exit)")
    print("=" * 50)

    while True:
        try:
            user_input = input("\nYou: ")
        except (KeyboardInterrupt, EOFError):
            break
            
        if user_input.lower() in ['quit', 'exit', 'q']:
            print("🎧 AI DJ: Catch you later! Keep the music playing.")
            break
            
        print("🎧 AI DJ: Let me think about that...")
        
        # 1. Extract Profile
        profile = extract_user_profile(user_input)
        print(f"[Debug] Extracted Profile: {profile}")
        
        # 2. Get Recommendations
        recommendations = recommend_songs(profile, songs, k=3)
        
        if not recommendations:
            print("🎧 AI DJ: I couldn't find any tracks that fit that vibe in my crate. Try something else!")
            continue
            
        # 3. Generate DJ Response
        dj_response = generate_dj_response(user_input, recommendations)
        
        print("\n" + dj_response + "\n")
        print("-" * 50)

if __name__ == "__main__":
    main()
