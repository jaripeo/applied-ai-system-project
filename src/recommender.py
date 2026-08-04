import csv
from typing import List, Dict, Tuple, Optional
from dataclasses import dataclass

from typing import List, Dict, Tuple, Optional
from dataclasses import dataclass

@dataclass
class Song:
    """
    Represents a song and its attributes.
    Required by tests/test_recommender.py
    """
    id: int
    title: str
    artist: str
    genre: str
    mood: str
    energy: float
    tempo_bpm: float
    valence: float
    danceability: float
    acousticness: float

@dataclass
class UserProfile:
    """
    Represents a user's taste preferences.
    Required by tests/test_recommender.py
    """
    favorite_genre: str
    favorite_mood: str
    target_energy: float
    likes_acoustic: bool

class Recommender:
    """
    OOP implementation of the recommendation logic.
    Required by tests/test_recommender.py
    """
    def __init__(self, songs: List[Song]):
        self.songs = songs

    def recommend(self, user: UserProfile, k: int = 5) -> List[Song]:
        # TODO: Implement recommendation logic
        return self.songs[:k]

    def explain_recommendation(self, user: UserProfile, song: Song) -> str:
        # TODO: Implement explanation logic
        return "Explanation placeholder"

def load_songs(csv_path: str) -> List[Dict]:
    """
    Loads songs from a CSV file.
    Required by src/main.py
    """
    # TODO: Implement CSV loading logic
    print(f"Loading songs from {csv_path}...")
    songs = []
    with open(csv_path, mode='r', encoding='utf-8') as file:
        reader = csv.DictReader(file)
        for row in reader:
            # Convert string numbers into floats
            row['energy'] = float(row['energy'])
            row['tempo_bpm'] = float(row['tempo_bpm'])
            row['valence'] = float(row['valence'])
            row['acousticness'] = float(row['acousticness'])
            
            songs.append(row)
    
    return songs

def score_song(user_prefs: Dict, song: Dict) -> Tuple[float, List[str]]:
    """
    Scores a single song against user preferences.
    Required by recommend_songs() and src/main.py
    """
    # TODO: Implement scoring logic using your Algorithm Recipe from Phase 2.
    # Expected return format: (score, reasons)
    score = 0.0
    reasons = []

    # 1. Genre Match (Decreased to 0.5 points)
    if song.get("genre") == user_prefs.get("genre"):
        score += 0.5  # Was 2.0
        reasons.append("Genre match")

    # 2. Mood Match (+1.0 point)
    if song.get("mood") == user_prefs.get("mood"):
        score += 1.0
        reasons.append("Mood match")

    # 3. Energy Proximity (Doubled weight to 3.0)
    if "energy" in user_prefs:
        energy_diff = abs(user_prefs["energy"] - song["energy"])
        energy_score = (1.0 - energy_diff) * 3.0  # Was 1.5
        score += energy_score
        reasons.append(f"Energy closeness ({energy_score:.2f} pts)")

    return score, reasons

def recommend_songs(user_prefs: Dict, songs: List[Dict], k: int = 5) -> List[Tuple[Dict, float, str]]:
    """
    Functional implementation of the recommendation logic.
    Required by src/main.py
    """
    # TODO: Implement scoring and ranking logic
    # Expected return format: (song_dict, score, explanation)
    scored_songs = []
    
    for song in songs:
        score, reasons = score_song(user_prefs, song)
        
        # Format the explanation cleanly
        if reasons:
            explanation = " + ".join(reasons)
        else:
            explanation = "No strong matches"
            
        scored_songs.append((song, score, explanation))
    
    # Sort the list based on the score (which is index 1 of the tuple)
    # reverse=True ensures the highest scores are at the top
    scored_songs.sort(key=lambda x: x[1], reverse=True)
    
    # Return only the top 'k' songs
    return scored_songs[:k]
