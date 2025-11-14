from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pymongo import MongoClient
from pydantic import BaseModel
from typing import List, Optional, Dict
import os
from dotenv import load_dotenv
import random
import uuid
from datetime import datetime

load_dotenv()

app = FastAPI()

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# MongoDB setup
MONGO_URL = os.environ.get('MONGO_URL', 'mongodb://localhost:27017/')
client = MongoClient(MONGO_URL)
db = client['eurovision_db']

# Collections
countries_collection = db['countries']
contests_collection = db['contests']
history_collection = db['history']
careers_collection = db['careers']

# Models
class Candidate(BaseModel):
    id: str
    name: str
    age: int
    fame_level: str  # "young_prodigy", "national_star", "international_star"
    song_title: str
    song_style: str
    song_description: str
    base_score: int

class Country(BaseModel):
    id: str
    name: str
    code: str
    main_styles: List[str]
    candidates: List[Candidate]
    cultural_affinity: List[str]  # Country codes with cultural affinity

class ContestEntry(BaseModel):
    country_code: str
    country_name: str
    candidate: Candidate
    semifinal: Optional[int] = None
    qualified: bool = False
    is_big_five: bool = False
    is_host: bool = False

class VoteResult(BaseModel):
    country_code: str
    jury_points: int
    public_points: int
    total_points: int

class Contest(BaseModel):
    id: str
    year: int
    host_country: str
    entries: List[ContestEntry]
    semifinal1_results: Optional[List[VoteResult]] = None
    semifinal2_results: Optional[List[VoteResult]] = None
    final_results: Optional[List[VoteResult]] = None
    winner: Optional[str] = None
    status: str  # "setup", "semifinal1", "semifinal2", "final", "completed"

class Career(BaseModel):
    id: str
    player_name: str
    country_code: str
    candidate: Candidate
    budget: int
    current_edition: int
    editions_history: List[Dict]
    total_wins: int
    best_position: int

# Eurovision countries data with cultural affinities
EUROVISION_COUNTRIES = [
    {"name": "Albania", "code": "AL", "main_styles": ["pop", "folk"], "affinity": ["IT", "GR"]},
    {"name": "Armenia", "code": "AM", "main_styles": ["pop", "rock"], "affinity": ["GR", "RU"]},
    {"name": "Australia", "code": "AU", "main_styles": ["pop", "rock"], "affinity": ["GB", "SE"]},
    {"name": "Austria", "code": "AT", "main_styles": ["pop", "jazz"], "affinity": ["DE", "CH"]},
    {"name": "Azerbaijan", "code": "AZ", "main_styles": ["pop", "folk"], "affinity": ["TR", "RU"]},
    {"name": "Belgium", "code": "BE", "main_styles": ["pop", "edm"], "affinity": ["NL", "FR"]},
    {"name": "Bulgaria", "code": "BG", "main_styles": ["pop", "folk"], "affinity": ["GR", "RO"]},
    {"name": "Croatia", "code": "HR", "main_styles": ["pop", "rock"], "affinity": ["SI", "BA"]},
    {"name": "Cyprus", "code": "CY", "main_styles": ["pop", "folk"], "affinity": ["GR", "IL"]},
    {"name": "Czech Republic", "code": "CZ", "main_styles": ["pop", "rock"], "affinity": ["SK", "PL"]},
    {"name": "Denmark", "code": "DK", "main_styles": ["pop", "edm"], "affinity": ["SE", "NO"]},
    {"name": "Estonia", "code": "EE", "main_styles": ["pop", "rock"], "affinity": ["FI", "LV"]},
    {"name": "Finland", "code": "FI", "main_styles": ["rock", "metal"], "affinity": ["SE", "EE"]},
    {"name": "France", "code": "FR", "main_styles": ["pop", "chanson"], "affinity": ["CH", "BE"], "big_five": True},
    {"name": "Georgia", "code": "GE", "main_styles": ["pop", "folk"], "affinity": ["AM", "AZ"]},
    {"name": "Germany", "code": "DE", "main_styles": ["pop", "rock"], "affinity": ["AT", "CH"], "big_five": True},
    {"name": "Greece", "code": "GR", "main_styles": ["pop", "folk"], "affinity": ["CY", "AL"]},
    {"name": "Iceland", "code": "IS", "main_styles": ["pop", "indie"], "affinity": ["NO", "DK"]},
    {"name": "Ireland", "code": "IE", "main_styles": ["pop", "folk"], "affinity": ["GB", "MT"]},
    {"name": "Israel", "code": "IL", "main_styles": ["pop", "edm"], "affinity": ["CY", "GR"]},
    {"name": "Italy", "code": "IT", "main_styles": ["pop", "rock"], "affinity": ["SM", "AL"], "big_five": True},
    {"name": "Latvia", "code": "LV", "main_styles": ["pop", "rock"], "affinity": ["EE", "LT"]},
    {"name": "Lithuania", "code": "LT", "main_styles": ["pop", "rock"], "affinity": ["LV", "PL"]},
    {"name": "Malta", "code": "MT", "main_styles": ["pop", "ballad"], "affinity": ["IT", "GB"]},
    {"name": "Moldova", "code": "MD", "main_styles": ["pop", "folk"], "affinity": ["RO", "UA"]},
    {"name": "Netherlands", "code": "NL", "main_styles": ["pop", "edm"], "affinity": ["BE", "DE"]},
    {"name": "North Macedonia", "code": "MK", "main_styles": ["pop", "folk"], "affinity": ["GR", "AL"]},
    {"name": "Norway", "code": "NO", "main_styles": ["pop", "edm"], "affinity": ["SE", "DK"]},
    {"name": "Poland", "code": "PL", "main_styles": ["pop", "rock"], "affinity": ["LT", "CZ"]},
    {"name": "Portugal", "code": "PT", "main_styles": ["pop", "fado"], "affinity": ["ES", "BR"]},
    {"name": "Romania", "code": "RO", "main_styles": ["pop", "folk"], "affinity": ["MD", "BG"]},
    {"name": "Russia", "code": "RU", "main_styles": ["pop", "rock"], "affinity": ["UA", "BY"]},
    {"name": "San Marino", "code": "SM", "main_styles": ["pop", "rock"], "affinity": ["IT"]},
    {"name": "Serbia", "code": "RS", "main_styles": ["pop", "folk"], "affinity": ["BA", "ME"]},
    {"name": "Slovenia", "code": "SI", "main_styles": ["pop", "rock"], "affinity": ["HR", "AT"]},
    {"name": "Spain", "code": "ES", "main_styles": ["pop", "flamenco"], "affinity": ["PT", "AD"], "big_five": True},
    {"name": "Sweden", "code": "SE", "main_styles": ["pop", "edm"], "affinity": ["NO", "FI"]},
    {"name": "Switzerland", "code": "CH", "main_styles": ["pop", "rock"], "affinity": ["DE", "IT", "FR"]},
    {"name": "Ukraine", "code": "UA", "main_styles": ["pop", "folk"], "affinity": ["RU", "PL"]},
    {"name": "United Kingdom", "code": "GB", "main_styles": ["pop", "rock"], "affinity": ["IE", "MT"], "big_five": True},
]

MUSIC_STYLES = [
    "pop", "rock", "edm", "ballad", "folk", "rap", "jazz", 
    "indie", "metal", "chanson", "flamenco", "fado"
]

FIRST_NAMES = [
    "Alessandro", "Sophie", "Dimitri", "Luna", "Marco", "Elena", "Viktor",
    "Aria", "Stefan", "Nina", "Luca", "Maya", "Ivan", "Zara", "Andreas",
    "Katarina", "Mikhail", "Isabelle", "Johan", "Anastasia", "Rafael",
    "Valentina", "Erik", "Natalia", "Felix", "Sophia", "Andrei", "Camilla",
    "Cristian", "Marina", "Gabriel", "Aurora", "Nikolas", "Elsa", "David",
    "Olga", "Thomas", "Lara", "Anton", "Julia"
]

LAST_NAMES = [
    "Anderson", "Popescu", "Novak", "Silva", "Müller", "Rossi", "Ivanov",
    "Larsson", "Garcia", "Schmidt", "Kowalski", "Nielsen", "Papadopoulos",
    "Jansen", "Petrov", "Kovács", "Fernandez", "Bianchi", "Smirnov",
    "Hansen", "Gonzalez", "Fischer", "Dubois", "Ricci", "Sokolov"
]

# Helper functions
def generate_candidate(country_data: dict, style: str = None) -> Candidate:
    """Generate a fictional candidate for a country"""
    if style is None:
        style = random.choice(country_data["main_styles"])
    
    fame_level = random.choice(["young_prodigy", "national_star", "international_star"])
    age = random.randint(18, 45)
    
    # Base score influenced by fame level
    base_scores = {
        "young_prodigy": random.randint(50, 70),
        "national_star": random.randint(65, 85),
        "international_star": random.randint(80, 95)
    }
    
    candidate = Candidate(
        id=str(uuid.uuid4()),
        name=f"{random.choice(FIRST_NAMES)} {random.choice(LAST_NAMES)}",
        age=age,
        fame_level=fame_level,
        song_title=generate_song_title(style),
        song_style=style,
        song_description=generate_song_description(style),
        base_score=base_scores[fame_level]
    )
    
    return candidate

def generate_song_title(style: str) -> str:
    """Generate a song title based on style"""
    titles = {
        "pop": ["Light Up Tonight", "Dancing Stars", "Forever Young", "Shine On"],
        "rock": ["Breaking Free", "Wild Hearts", "Thunder Road", "Revolution"],
        "edm": ["Electric Dreams", "Pulse", "Neon Lights", "Unity"],
        "ballad": ["My Heart's Echo", "Till The End", "Eternal Love", "Goodbye"],
        "folk": ["Ancient Winds", "Home", "Mountain Song", "Rivers Flow"],
        "rap": ["Rise Up", "My Story", "Champion", "No Limits"],
        "jazz": ["Midnight Blues", "Smooth Sailing", "City Lights", "Velvet"],
    }
    return random.choice(titles.get(style, ["The Song", "My Voice", "Tonight"]))

def generate_song_description(style: str) -> str:
    """Generate a song description based on style"""
    descriptions = {
        "pop": "An upbeat, catchy melody with modern production and infectious chorus",
        "rock": "A powerful anthem with electric guitars and driving drums",
        "edm": "High-energy electronic beats with euphoric drops and synthesizers",
        "ballad": "An emotional, heartfelt song with soaring vocals and orchestral backing",
        "folk": "Traditional melodies with authentic instruments and cultural heritage",
        "rap": "Dynamic verses with clever wordplay and strong beats",
        "jazz": "Sophisticated composition with improvisation and smooth instrumentation",
    }
    return descriptions.get(style, "A unique musical performance")

def calculate_voting_score(candidate: Candidate, voting_country_code: str, 
                          performance_country_code: str, countries_map: dict) -> int:
    """Calculate voting score based on various factors"""
    base = candidate.base_score
    
    # Don't vote for yourself
    if voting_country_code == performance_country_code:
        return 0
    
    # Cultural affinity bonus
    voting_country = countries_map.get(voting_country_code)
    if voting_country and performance_country_code in voting_country.get("affinity", []):
        base += random.randint(10, 25)
    
    # Style preference (some randomness)
    base += random.randint(-15, 15)
    
    # Fame level bonus
    if candidate.fame_level == "international_star":
        base += random.randint(5, 15)
    
    return max(0, min(100, base))

def simulate_votes(entries: List[ContestEntry], countries_map: dict, 
                  vote_type: str = "mixed") -> Dict[str, VoteResult]:
    """Simulate voting for a set of entries"""
    results = {}
    
    for entry in entries:
        results[entry.country_code] = VoteResult(
            country_code=entry.country_code,
            jury_points=0,
            public_points=0,
            total_points=0
        )
    
    # Each participating country votes
    for voting_country in entries:
        # Calculate scores for all entries
        scores = []
        for entry in entries:
            score = calculate_voting_score(
                entry.candidate,
                voting_country.country_code,
                entry.country_code,
                countries_map
            )
            scores.append((entry.country_code, score))
        
        # Sort by score and assign points
        scores.sort(key=lambda x: x[1], reverse=True)
        points = [12, 10, 8, 7, 6, 5, 4, 3, 2, 1]
        
        for i, (country_code, _) in enumerate(scores[:10]):
            if vote_type in ["jury", "mixed"]:
                results[country_code].jury_points += points[i]
            if vote_type in ["public", "mixed"]:
                # Public votes can differ slightly
                public_variation = random.randint(-2, 2)
                public_points = max(0, points[i] + public_variation)
                results[country_code].public_points += public_points
    
    # Calculate totals
    for result in results.values():
        result.total_points = result.jury_points + result.public_points
    
    return results

# API Endpoints
@app.get("/api/health")
async def health_check():
    return {"status": "ok", "message": "Eurovision Simulator API is running"}

@app.get("/api/countries")
async def get_countries():
    """Get all Eurovision countries"""
    return {"countries": EUROVISION_COUNTRIES}

@app.post("/api/countries/{country_code}/generate-candidates")
async def generate_candidates_for_country(country_code: str, count: int = 5):
    """Generate fictional candidates for a specific country"""
    country_data = next((c for c in EUROVISION_COUNTRIES if c["code"] == country_code), None)
    if not country_data:
        raise HTTPException(status_code=404, detail="Country not found")
    
    candidates = []
    for _ in range(count):
        candidate = generate_candidate(country_data)
        candidates.append(candidate.dict())
    
    return {"country_code": country_code, "candidates": candidates}

@app.post("/api/countries/generate-all-candidates")
async def generate_all_candidates():
    """Generate candidates for all countries using smart AI selection"""
    all_data = {}
    
    for country in EUROVISION_COUNTRIES:
        candidates = []
        # Generate 3-5 candidates per country
        num_candidates = random.randint(3, 5)
        for _ in range(num_candidates):
            candidate = generate_candidate(country)
            candidates.append(candidate.dict())
        
        all_data[country["code"]] = {
            "country": country,
            "candidates": candidates
        }
    
    return {"message": "Candidates generated for all countries", "data": all_data}

@app.post("/api/contest/create")
async def create_contest(year: int, host_country: str = None):
    """Create a new contest"""
    # Determine host country
    if not host_country:
        # Check last winner from history
        last_contest = history_collection.find_one(sort=[("year", -1)])
        host_country = last_contest["winner"] if last_contest else "SE"  # Default Sweden
    
    contest_id = str(uuid.uuid4())
    
    # Initialize contest
    contest = {
        "id": contest_id,
        "year": year,
        "host_country": host_country,
        "entries": [],
        "status": "setup",
        "created_at": datetime.utcnow()
    }
    
    contests_collection.insert_one(contest)
    
    return {"message": "Contest created", "contest_id": contest_id, "host_country": host_country}

@app.post("/api/contest/{contest_id}/add-entry")
async def add_contest_entry(contest_id: str, entry: ContestEntry):
    """Add an entry to the contest"""
    contest = contests_collection.find_one({"id": contest_id})
    if not contest:
        raise HTTPException(status_code=404, detail="Contest not found")
    
    # Determine if Big Five or Host
    country_data = next((c for c in EUROVISION_COUNTRIES if c["code"] == entry.country_code), None)
    entry.is_big_five = country_data.get("big_five", False) if country_data else False
    entry.is_host = entry.country_code == contest["host_country"]
    
    # Assign to semifinal if not Big Five or Host
    if not entry.is_big_five and not entry.is_host:
        current_entries = contest.get("entries", [])
        sf1_count = sum(1 for e in current_entries if e.get("semifinal") == 1)
        sf2_count = sum(1 for e in current_entries if e.get("semifinal") == 2)
        entry.semifinal = 1 if sf1_count <= sf2_count else 2
    else:
        entry.qualified = True
    
    contests_collection.update_one(
        {"id": contest_id},
        {"$push": {"entries": entry.dict()}}
    )
    
    return {"message": "Entry added to contest", "entry": entry.dict()}

@app.post("/api/contest/{contest_id}/simulate-semifinal/{semifinal_num}")
async def simulate_semifinal(contest_id: str, semifinal_num: int):
    """Simulate a semifinal and determine qualifiers"""
    contest = contests_collection.find_one({"id": contest_id})
    if not contest:
        raise HTTPException(status_code=404, detail="Contest not found")
    
    # Get entries for this semifinal
    entries = [ContestEntry(**e) for e in contest["entries"] if e.get("semifinal") == semifinal_num]
    
    if not entries:
        raise HTTPException(status_code=400, detail="No entries in this semifinal")
    
    # Create countries map
    countries_map = {c["code"]: c for c in EUROVISION_COUNTRIES}
    
    # Simulate votes
    vote_results = simulate_votes(entries, countries_map)
    
    # Sort by total points
    sorted_results = sorted(vote_results.items(), key=lambda x: x[1].total_points, reverse=True)
    
    # Top 10 qualify
    qualifiers = [country_code for country_code, _ in sorted_results[:10]]
    
    # Update contest with results and qualifiers
    result_field = f"semifinal{semifinal_num}_results"
    results_list = [result.dict() for _, result in sorted_results]
    
    contests_collection.update_one(
        {"id": contest_id},
        {"$set": {result_field: results_list}}
    )
    
    # Mark qualifiers
    for entry in contest["entries"]:
        if entry["country_code"] in qualifiers:
            contests_collection.update_one(
                {"id": contest_id, "entries.country_code": entry["country_code"]},
                {"$set": {"entries.$.qualified": True}}
            )
    
    return {
        "message": f"Semifinal {semifinal_num} completed",
        "results": results_list,
        "qualifiers": qualifiers
    }

@app.post("/api/contest/{contest_id}/simulate-final")
async def simulate_final(contest_id: str):
    """Simulate the grand final"""
    contest = contests_collection.find_one({"id": contest_id})
    if not contest:
        raise HTTPException(status_code=404, detail="Contest not found")
    
    # Get qualified entries (Big Five + Host + Semifinal qualifiers)
    entries = [ContestEntry(**e) for e in contest["entries"] if e.get("qualified", False)]
    
    if len(entries) < 20:
        raise HTTPException(status_code=400, detail="Not enough qualified entries for final")
    
    # Create countries map
    countries_map = {c["code"]: c for c in EUROVISION_COUNTRIES}
    
    # Simulate votes
    vote_results = simulate_votes(entries, countries_map)
    
    # Sort by total points
    sorted_results = sorted(vote_results.items(), key=lambda x: x[1].total_points, reverse=True)
    
    # Winner is top country
    winner_code = sorted_results[0][0]
    winner_name = next((e.country_name for e in entries if e.country_code == winner_code), "Unknown")
    
    # Update contest with final results
    results_list = [result.dict() for _, result in sorted_results]
    
    contests_collection.update_one(
        {"id": contest_id},
        {
            "$set": {
                "final_results": results_list,
                "winner": winner_code,
                "status": "completed"
            }
        }
    )
    
    # Save to history
    history_entry = {
        "id": str(uuid.uuid4()),
        "year": contest["year"],
        "winner": winner_code,
        "winner_name": winner_name,
        "host_country": contest["host_country"],
        "final_results": results_list,
        "created_at": datetime.utcnow()
    }
    history_collection.insert_one(history_entry)
    
    return {
        "message": "Final completed",
        "winner": {"code": winner_code, "name": winner_name},
        "results": results_list
    }

@app.get("/api/contest/{contest_id}")
async def get_contest(contest_id: str):
    """Get contest details"""
    contest = contests_collection.find_one({"id": contest_id})
    if not contest:
        raise HTTPException(status_code=404, detail="Contest not found")
    
    contest["_id"] = str(contest["_id"])
    return contest

@app.get("/api/history")
async def get_history():
    """Get contest history"""
    history = list(history_collection.find().sort("year", -1).limit(50))
    for item in history:
        item["_id"] = str(item["_id"])
    return {"history": history}

@app.get("/api/history/stats")
async def get_statistics():
    """Get overall statistics"""
    history = list(history_collection.find())
    
    # Count wins by country
    wins_by_country = {}
    for item in history:
        winner = item["winner"]
        wins_by_country[winner] = wins_by_country.get(winner, 0) + 1
    
    # Sort by wins
    top_winners = sorted(wins_by_country.items(), key=lambda x: x[1], reverse=True)[:10]
    
    return {
        "total_contests": len(history),
        "top_winners": [{"country": code, "wins": count} for code, count in top_winners]
    }

@app.post("/api/career/create")
async def create_career(player_name: str, country_code: str = None):
    """Create a new career mode game"""
    # If no country specified, select randomly
    if not country_code:
        country_code = random.choice([c["code"] for c in EUROVISION_COUNTRIES])
    
    country_data = next((c for c in EUROVISION_COUNTRIES if c["code"] == country_code), None)
    if not country_data:
        raise HTTPException(status_code=404, detail="Country not found")
    
    # Generate candidate
    candidate = generate_candidate(country_data)
    
    career_id = str(uuid.uuid4())
    career = {
        "id": career_id,
        "player_name": player_name,
        "country_code": country_code,
        "country_name": country_data["name"],
        "candidate": candidate.dict(),
        "budget": 100000,  # Starting budget
        "current_edition": 1,
        "editions_history": [],
        "total_wins": 0,
        "best_position": 999,
        "created_at": datetime.utcnow()
    }
    
    careers_collection.insert_one(career)
    
    return {"message": "Career created", "career": career}

@app.get("/api/career/{career_id}")
async def get_career(career_id: str):
    """Get career details"""
    career = careers_collection.find_one({"id": career_id})
    if not career:
        raise HTTPException(status_code=404, detail="Career not found")
    
    career["_id"] = str(career["_id"])
    return career

@app.post("/api/career/{career_id}/invest")
async def invest_in_career(career_id: str, investment_type: str, amount: int):
    """Invest budget in production, promotion, etc."""
    career = careers_collection.find_one({"id": career_id})
    if not career:
        raise HTTPException(status_code=404, detail="Career not found")
    
    if career["budget"] < amount:
        raise HTTPException(status_code=400, detail="Insufficient budget")
    
    # Deduct budget
    new_budget = career["budget"] - amount
    
    # Increase candidate base score based on investment
    score_increase = amount // 5000  # 1 point per 5000 invested
    candidate = Candidate(**career["candidate"])
    candidate.base_score = min(100, candidate.base_score + score_increase)
    
    careers_collection.update_one(
        {"id": career_id},
        {
            "$set": {
                "budget": new_budget,
                "candidate": candidate.dict()
            }
        }
    )
    
    return {
        "message": f"Invested {amount} in {investment_type}",
        "new_budget": new_budget,
        "candidate_score": candidate.base_score
    }

@app.post("/api/random-event")
async def trigger_random_event():
    """Trigger a random event (scandal, technical problem, etc.)"""
    events = [
        {"type": "scandal", "description": "Un scandale médiatique éclate!", "score_impact": -15},
        {"type": "technical", "description": "Problème technique sur scène", "score_impact": -10},
        {"type": "viral", "description": "La chanson devient virale!", "score_impact": 20},
        {"type": "celebrity", "description": "Une célébrité soutient votre candidat", "score_impact": 15},
        {"type": "controversy", "description": "Controverse sur les paroles", "score_impact": -8},
    ]
    
    # 20% chance of event
    if random.random() < 0.2:
        event = random.choice(events)
        return {"triggered": True, "event": event}
    
    return {"triggered": False}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)
