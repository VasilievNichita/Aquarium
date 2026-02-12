from fastapi import FastAPI, APIRouter, HTTPException, Depends, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field, EmailStr
from typing import List, Optional
import uuid
from datetime import datetime, timezone, timedelta
import jwt
import bcrypt
import random

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# JWT Config
JWT_SECRET = os.environ.get('JWT_SECRET', 'oceanpoints_secret_key_2024')
JWT_ALGORITHM = "HS256"
JWT_EXPIRATION_HOURS = 24

security = HTTPBearer()

# Create the main app
app = FastAPI()
api_router = APIRouter(prefix="/api")

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# ============== FISH DATA ==============
FISH_DATABASE = [
    # Common (40% drop rate) - 10 points each
    {"id": "fish_1", "name": "Голубой Неон", "name_en": "Blue Neon", "rarity": "common", "points": 10, "drop_rate": 0.067,
     "description": "Маленькая яркая рыбка из тропических рек Южной Америки.",
     "history": "Открыта в 1934 году в джунглях Амазонки французским исследователем Августом Рабо.",
     "image": "https://images.unsplash.com/photo-1520302630591-fd1c66edc19d?w=400"},
    {"id": "fish_2", "name": "Гуппи", "name_en": "Guppy", "rarity": "common", "points": 10, "drop_rate": 0.067,
     "description": "Одна из самых популярных аквариумных рыбок в мире.",
     "history": "Названа в честь Роберта Гуппи, который привёз её в Англию в 1866 году.",
     "image": "https://images.unsplash.com/photo-1522069169874-c58ec4b76be5?w=400"},
    {"id": "fish_3", "name": "Данио Рерио", "name_en": "Zebrafish", "rarity": "common", "points": 10, "drop_rate": 0.067,
     "description": "Полосатая рыбка, похожая на маленькую зебру.",
     "history": "Используется в научных исследованиях благодаря прозрачным эмбрионам.",
     "image": "https://images.unsplash.com/photo-1544551763-46a013bb70d5?w=400"},
    {"id": "fish_4", "name": "Меченосец", "name_en": "Swordtail", "rarity": "common", "points": 10, "drop_rate": 0.067,
     "description": "Рыбка с характерным мечевидным хвостом у самцов.",
     "history": "Родом из Мексики и Центральной Америки. Популярна с 1864 года.",
     "image": "https://images.unsplash.com/photo-1571752726703-5e7d1f6a986d?w=400"},
    {"id": "fish_5", "name": "Пецилия", "name_en": "Platy", "rarity": "common", "points": 10, "drop_rate": 0.067,
     "description": "Миролюбивая и неприхотливая рыбка разных окрасов.",
     "history": "Выведено более 100 цветовых вариаций за последние 100 лет.",
     "image": "https://images.unsplash.com/photo-1535591273668-578e31182c4f?w=400"},
    {"id": "fish_6", "name": "Барбус", "name_en": "Barb", "rarity": "common", "points": 10, "drop_rate": 0.066,
     "description": "Активная стайная рыбка с яркими полосками.",
     "history": "Происходит из рек Юго-Восточной Азии.",
     "image": "https://images.unsplash.com/photo-1524704654690-b56c05c78a00?w=400"},

    # Uncommon (30% drop rate) - 25 points each
    {"id": "fish_7", "name": "Скалярия", "name_en": "Angelfish", "rarity": "uncommon", "points": 25, "drop_rate": 0.05,
     "description": "Элегантная рыба с длинными плавниками, похожая на ангела.",
     "history": "Королева аквариумов с 1920-х годов. Родом из Амазонки.",
     "image": "https://images.unsplash.com/photo-1571752726703-5e7d1f6a986d?w=400"},
    {"id": "fish_8", "name": "Моллинезия", "name_en": "Molly", "rarity": "uncommon", "points": 25, "drop_rate": 0.05,
     "description": "Мирная живородящая рыбка чёрного или серебристого цвета.",
     "history": "Популярна благодаря способности жить в солёной и пресной воде.",
     "image": "https://images.unsplash.com/photo-1559715541-d4fc97b8d6dd?w=400"},
    {"id": "fish_9", "name": "Тетра", "name_en": "Tetra", "rarity": "uncommon", "points": 25, "drop_rate": 0.05,
     "description": "Яркая стайная рыбка с характерным блеском.",
     "history": "Семейство насчитывает более 150 видов из Южной Америки.",
     "image": "https://images.unsplash.com/photo-1520302630591-fd1c66edc19d?w=400"},
    {"id": "fish_10", "name": "Гурами", "name_en": "Gourami", "rarity": "uncommon", "points": 25, "drop_rate": 0.05,
     "description": "Лабиринтовая рыба, способная дышать атмосферным воздухом.",
     "history": "В Азии используется как пищевая рыба уже тысячи лет.",
     "image": "https://images.unsplash.com/photo-1544551763-46a013bb70d5?w=400"},
    {"id": "fish_11", "name": "Коридорас", "name_en": "Corydoras", "rarity": "uncommon", "points": 25, "drop_rate": 0.05,
     "description": "Милый донный сомик с усиками.",
     "history": "Более 170 видов обитают в реках Южной Америки.",
     "image": "https://images.unsplash.com/photo-1522069169874-c58ec4b76be5?w=400"},
    {"id": "fish_12", "name": "Петушок", "name_en": "Betta", "rarity": "uncommon", "points": 25, "drop_rate": 0.05,
     "description": "Бойцовая рыбка с роскошными плавниками.",
     "history": "В Таиланде их разводили для боёв более 150 лет назад.",
     "image": "https://images.unsplash.com/photo-1520302630591-fd1c66edc19d?w=400"},

    # Rare (20% drop rate) - 50 points each
    {"id": "fish_13", "name": "Дискус", "name_en": "Discus", "rarity": "rare", "points": 50, "drop_rate": 0.04,
     "description": "Король пресноводных аквариумов с дисковидным телом.",
     "history": "Считается одной из самых красивых аквариумных рыб. Очень требовательна к уходу.",
     "image": "https://images.unsplash.com/photo-1768826117310-9a248609080d?w=400"},
    {"id": "fish_14", "name": "Апистограмма", "name_en": "Apistogramma", "rarity": "rare", "points": 50, "drop_rate": 0.04,
     "description": "Карликовая цихлида с яркой окраской.",
     "history": "Насчитывается более 90 видов, большинство из Амазонки.",
     "image": "https://images.unsplash.com/photo-1599962765546-4c627fd0b8b8?w=400"},
    {"id": "fish_15", "name": "Рамирези", "name_en": "Ram Cichlid", "rarity": "rare", "points": 50, "drop_rate": 0.04,
     "description": "Бабочка цихлид с переливающимися цветами.",
     "history": "Названа в честь Мануэля Рамиреса, первого импортёра.",
     "image": "https://images.unsplash.com/photo-1571752726703-5e7d1f6a986d?w=400"},
    {"id": "fish_16", "name": "Расбора", "name_en": "Rasbora", "rarity": "rare", "points": 50, "drop_rate": 0.04,
     "description": "Изящная стайная рыбка из Юго-Восточной Азии.",
     "history": "Популярна в аквапейзажинге за спокойный нрав.",
     "image": "https://images.unsplash.com/photo-1535591273668-578e31182c4f?w=400"},
    {"id": "fish_17", "name": "Отоцинклюс", "name_en": "Otocinclus", "rarity": "rare", "points": 50, "drop_rate": 0.04,
     "description": "Маленький сомик-водорослеед.",
     "history": "Незаменимый помощник в борьбе с водорослями.",
     "image": "https://images.unsplash.com/photo-1524704654690-b56c05c78a00?w=400"},

    # Epic (7% drop rate) - 100 points each
    {"id": "fish_18", "name": "Арована", "name_en": "Arowana", "rarity": "epic", "points": 100, "drop_rate": 0.0175,
     "description": "Древняя рыба-дракон с серебристой чешуёй.",
     "history": "Считается символом удачи и богатства в Азии. Существует 200 млн лет.",
     "image": "https://images.unsplash.com/photo-1544551763-46a013bb70d5?w=400"},
    {"id": "fish_19", "name": "Флауэрхорн", "name_en": "Flowerhorn", "rarity": "epic", "points": 100, "drop_rate": 0.0175,
     "description": "Гибридная цихлида с характерной шишкой на голове.",
     "history": "Выведена в Малайзии в 1990-х. Символ фэн-шуй.",
     "image": "https://images.unsplash.com/photo-1559715541-d4fc97b8d6dd?w=400"},
    {"id": "fish_20", "name": "Скат Мотылёк", "name_en": "Motoro Stingray", "rarity": "epic", "points": 100, "drop_rate": 0.0175,
     "description": "Пресноводный скат с узором в горошек.",
     "history": "Обитает в реках Южной Америки. Требует огромный аквариум.",
     "image": "https://images.unsplash.com/photo-1520302630591-fd1c66edc19d?w=400"},
    {"id": "fish_21", "name": "Пираруку", "name_en": "Arapaima", "rarity": "epic", "points": 100, "drop_rate": 0.0175,
     "description": "Гигантская рыба Амазонки длиной до 3 метров.",
     "history": "Одна из крупнейших пресноводных рыб. Живое ископаемое.",
     "image": "https://images.unsplash.com/photo-1522069169874-c58ec4b76be5?w=400"},

    # Legendary (2.5% drop rate) - 250 points each
    {"id": "fish_22", "name": "Платиновая Арована", "name_en": "Platinum Arowana", "rarity": "legendary", "points": 250, "drop_rate": 0.00625,
     "description": "Редчайшая белая арована без единого пятна.",
     "history": "Стоимость достигает $400,000. Одна из дорогейших рыб мира.",
     "image": "https://images.unsplash.com/photo-1768826117310-9a248609080d?w=400"},
    {"id": "fish_23", "name": "Королевский Дискус", "name_en": "Royal Discus", "rarity": "legendary", "points": 250, "drop_rate": 0.00625,
     "description": "Дискус редкой селекции с королевским узором.",
     "history": "Результат десятилетий селекционной работы лучших заводчиков.",
     "image": "https://images.unsplash.com/photo-1599962765546-4c627fd0b8b8?w=400"},
    {"id": "fish_24", "name": "Зебровая Плеко", "name_en": "Zebra Pleco", "rarity": "legendary", "points": 250, "drop_rate": 0.00625,
     "description": "Сомик с контрастным чёрно-белым узором.",
     "history": "Находится под угрозой исчезновения. Запрещён к вывозу из Бразилии.",
     "image": "https://images.unsplash.com/photo-1571752726703-5e7d1f6a986d?w=400"},
    {"id": "fish_25", "name": "Пеппермит Ангел", "name_en": "Peppermint Angel", "rarity": "legendary", "points": 250, "drop_rate": 0.00625,
     "description": "Морской ангел с полосками как у леденца.",
     "history": "Обитает на глубине более 100 метров. Крайне редок в аквариумах.",
     "image": "https://images.unsplash.com/photo-1535591273668-578e31182c4f?w=400"},

    # Mythical (0.5% drop rate) - 500 points each
    {"id": "fish_26", "name": "Призрачный Нож", "name_en": "Ghost Knifefish", "rarity": "mythical", "points": 500, "drop_rate": 0.00125,
     "description": "Мистическая рыба, плавающая волнообразно как привидение.",
     "history": "Генерирует слабое электрическое поле для навигации в темноте.",
     "image": "https://images.unsplash.com/photo-1544551763-46a013bb70d5?w=400"},
    {"id": "fish_27", "name": "Кристальный Дракон", "name_en": "Crystal Dragon", "rarity": "mythical", "points": 500, "drop_rate": 0.00125,
     "description": "Прозрачная рыба с видимыми внутренними органами.",
     "history": "Легенда гласит, что её чешуя сверкает как драгоценные камни при лунном свете.",
     "image": "https://images.unsplash.com/photo-1559715541-d4fc97b8d6dd?w=400"},
    {"id": "fish_28", "name": "Небесный Феникс", "name_en": "Celestial Phoenix", "rarity": "mythical", "points": 500, "drop_rate": 0.00125,
     "description": "Золотая рыба с плавниками, похожими на языки пламени.",
     "history": "По легенде, приносит удачу и исполняет желания владельца.",
     "image": "https://images.unsplash.com/photo-1768826117310-9a248609080d?w=400"},
    {"id": "fish_29", "name": "Бездна", "name_en": "The Abyss", "rarity": "mythical", "points": 500, "drop_rate": 0.00125,
     "description": "Глубоководная рыба с биолюминесцентным свечением.",
     "history": "Обитает на глубине 3000 метров. Никто не видел её живой.",
     "image": "https://images.unsplash.com/photo-1520302630591-fd1c66edc19d?w=400"},
]

RARITY_COLORS = {
    "common": "#06b6d4",      # cyan
    "uncommon": "#22c55e",    # green
    "rare": "#a855f7",        # purple
    "epic": "#f97316",        # orange
    "legendary": "#eab308",   # gold
    "mythical": "#f43f5e"     # rose/pink
}

RARITY_ORDER = ["common", "uncommon", "rare", "epic", "legendary", "mythical"]

# ============== MODELS ==============
class UserCreate(BaseModel):
    username: str = Field(..., min_length=3, max_length=20)
    email: EmailStr
    password: str = Field(..., min_length=6)

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class UserResponse(BaseModel):
    id: str
    username: str
    email: str
    points: int
    spins_available: int
    last_spin_reset: str
    fish_collected: List[str]
    created_at: str

class FishResponse(BaseModel):
    id: str
    name: str
    name_en: str
    rarity: str
    points: int
    description: str
    history: str
    image: str
    color: str

class AquariumFish(BaseModel):
    id: str
    fish_id: str
    name: str
    rarity: str
    image: str
    color: str
    position_x: float
    position_y: float
    speed: float
    direction: int
    size: float

class LeaderboardEntry(BaseModel):
    rank: int
    username: str
    points: int
    fish_count: int
    rarest_fish: Optional[str]

class CaseResult(BaseModel):
    fish: FishResponse
    points_earned: int
    is_new: bool
    total_points: int

class SpinStatus(BaseModel):
    spins_available: int
    next_reset: str
    hours_until_reset: float

class AddSpinsRequest(BaseModel):
    user_id: str
    amount: int = 1

# ============== AUTH HELPERS ==============
def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()

def verify_password(password: str, hashed: str) -> bool:
    return bcrypt.checkpw(password.encode(), hashed.encode())

def create_token(user_id: str) -> str:
    payload = {
        "user_id": user_id,
        "exp": datetime.now(timezone.utc) + timedelta(hours=JWT_EXPIRATION_HOURS)
    }
    return jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGORITHM)

async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
    try:
        payload = jwt.decode(credentials.credentials, JWT_SECRET, algorithms=[JWT_ALGORITHM])
        user_id = payload.get("user_id")
        if not user_id:
            raise HTTPException(status_code=401, detail="Invalid token")
        
        user = await db.users.find_one({"id": user_id}, {"_id": 0})
        if not user:
            raise HTTPException(status_code=401, detail="User not found")
        return user
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token expired")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token")

# ============== AUTH ENDPOINTS ==============
@api_router.post("/auth/register")
async def register(user_data: UserCreate):
    # Check existing user
    existing = await db.users.find_one({"$or": [
        {"email": user_data.email},
        {"username": user_data.username}
    ]})
    if existing:
        if existing.get("email") == user_data.email:
            raise HTTPException(status_code=400, detail="Email already registered")
        raise HTTPException(status_code=400, detail="Username already taken")
    
    # Create user
    now = datetime.now(timezone.utc)
    user = {
        "id": str(uuid.uuid4()),
        "username": user_data.username,
        "email": user_data.email,
        "password": hash_password(user_data.password),
        "points": 0,
        "spins_available": 3,
        "last_spin_reset": now.isoformat(),
        "fish_collected": [],
        "created_at": now.isoformat()
    }
    await db.users.insert_one(user)
    
    token = create_token(user["id"])
    user_response = {k: v for k, v in user.items() if k not in ["password", "_id"]}
    return {"token": token, "user": user_response}

@api_router.post("/auth/login")
async def login(credentials: UserLogin):
    user = await db.users.find_one({"email": credentials.email}, {"_id": 0})
    if not user or not verify_password(credentials.password, user["password"]):
        raise HTTPException(status_code=401, detail="Invalid email or password")
    
    token = create_token(user["id"])
    user_response = {k: v for k, v in user.items() if k not in ["password", "_id"]}
    return {"token": token, "user": user_response}

@api_router.get("/auth/me")
async def get_me(user: dict = Depends(get_current_user)):
    return {k: v for k, v in user.items() if k not in ["password", "_id"]}

# ============== FISH ENDPOINTS ==============
@api_router.get("/fish", response_model=List[FishResponse])
async def get_all_fish():
    return [{
        **fish,
        "color": RARITY_COLORS[fish["rarity"]]
    } for fish in FISH_DATABASE]

@api_router.get("/fish/{fish_id}", response_model=FishResponse)
async def get_fish(fish_id: str):
    fish = next((f for f in FISH_DATABASE if f["id"] == fish_id), None)
    if not fish:
        raise HTTPException(status_code=404, detail="Fish not found")
    return {**fish, "color": RARITY_COLORS[fish["rarity"]]}

# ============== AQUARIUM ENDPOINTS ==============
async def get_or_generate_aquarium():
    """Get current aquarium fish or generate new ones if expired"""
    aquarium = await db.aquarium.find_one({"type": "current"}, {"_id": 0})
    now = datetime.now(timezone.utc)
    
    # Check if aquarium needs refresh (every hour)
    if aquarium:
        last_update = datetime.fromisoformat(aquarium["updated_at"])
        if (now - last_update).total_seconds() < 3600:  # 1 hour
            return aquarium["fish"]
    
    # Generate new aquarium with 8-12 random fish
    num_fish = random.randint(8, 12)
    aquarium_fish = []
    
    for i in range(num_fish):
        fish = random.choice(FISH_DATABASE)
        aquarium_fish.append({
            "id": f"aq_{uuid.uuid4().hex[:8]}",
            "fish_id": fish["id"],
            "name": fish["name"],
            "rarity": fish["rarity"],
            "image": fish["image"],
            "color": RARITY_COLORS[fish["rarity"]],
            "position_x": random.uniform(5, 85),
            "position_y": random.uniform(10, 80),
            "speed": random.uniform(15, 40),
            "direction": random.choice([-1, 1]),
            "size": random.uniform(0.8, 1.5)
        })
    
    # Save to DB
    await db.aquarium.update_one(
        {"type": "current"},
        {"$set": {"fish": aquarium_fish, "updated_at": now.isoformat()}},
        upsert=True
    )
    
    return aquarium_fish

@api_router.get("/aquarium")
async def get_aquarium():
    fish = await get_or_generate_aquarium()
    aquarium = await db.aquarium.find_one({"type": "current"}, {"_id": 0})
    next_refresh = datetime.fromisoformat(aquarium["updated_at"]) + timedelta(hours=1)
    return {
        "fish": fish,
        "next_refresh": next_refresh.isoformat()
    }

# ============== CASE OPENING ==============
def roll_fish() -> dict:
    """Roll for a fish based on drop rates"""
    roll = random.random()
    cumulative = 0
    
    for fish in FISH_DATABASE:
        cumulative += fish["drop_rate"]
        if roll <= cumulative:
            return fish
    
    # Fallback to random common fish
    return random.choice([f for f in FISH_DATABASE if f["rarity"] == "common"])

@api_router.get("/case/status")
async def get_case_status(user: dict = Depends(get_current_user)):
    now = datetime.now(timezone.utc)
    last_reset = datetime.fromisoformat(user["last_spin_reset"])
    
    # Reset spins if 24 hours passed
    if (now - last_reset).total_seconds() >= 86400:  # 24 hours
        await db.users.update_one(
            {"id": user["id"]},
            {"$set": {"spins_available": 3, "last_spin_reset": now.isoformat()}}
        )
        spins = 3
        last_reset = now
    else:
        spins = user["spins_available"]
    
    next_reset = last_reset + timedelta(hours=24)
    hours_until = max(0, (next_reset - now).total_seconds() / 3600)
    
    return {
        "spins_available": spins,
        "next_reset": next_reset.isoformat(),
        "hours_until_reset": round(hours_until, 1)
    }

@api_router.post("/case/open")
async def open_case(user: dict = Depends(get_current_user)):
    # Check spins
    status = await get_case_status(user)
    if status["spins_available"] <= 0:
        raise HTTPException(status_code=400, detail="No spins available")
    
    # Roll for fish
    fish = roll_fish()
    is_new = fish["id"] not in user.get("fish_collected", [])
    
    # Update user
    update_data = {
        "$inc": {"spins_available": -1, "points": fish["points"]}
    }
    if is_new:
        update_data["$addToSet"] = {"fish_collected": fish["id"]}
    
    await db.users.update_one({"id": user["id"]}, update_data)
    
    # Get updated user
    updated_user = await db.users.find_one({"id": user["id"]}, {"_id": 0})
    
    # Record opening
    await db.case_openings.insert_one({
        "id": str(uuid.uuid4()),
        "user_id": user["id"],
        "fish_id": fish["id"],
        "points_earned": fish["points"],
        "timestamp": datetime.now(timezone.utc).isoformat()
    })
    
    return {
        "fish": {**fish, "color": RARITY_COLORS[fish["rarity"]]},
        "points_earned": fish["points"],
        "is_new": is_new,
        "total_points": updated_user["points"],
        "spins_remaining": updated_user["spins_available"]
    }

@api_router.get("/case/reel")
async def get_case_reel():
    """Generate a reel of fish for animation (client determines winner)"""
    reel = []
    for _ in range(30):
        fish = roll_fish()
        reel.append({
            "id": fish["id"],
            "name": fish["name"],
            "rarity": fish["rarity"],
            "image": fish["image"],
            "color": RARITY_COLORS[fish["rarity"]]
        })
    return {"reel": reel}

# Test endpoint to add spins
@api_router.post("/case/add-spins")
async def add_spins(request: AddSpinsRequest):
    result = await db.users.update_one(
        {"id": request.user_id},
        {"$inc": {"spins_available": request.amount}}
    )
    if result.modified_count == 0:
        raise HTTPException(status_code=404, detail="User not found")
    return {"message": f"Added {request.amount} spins", "user_id": request.user_id}

# ============== LEADERBOARD ==============
@api_router.get("/leaderboard")
async def get_leaderboard():
    users = await db.users.find({}, {"_id": 0, "password": 0}).sort("points", -1).limit(50).to_list(50)
    
    leaderboard = []
    for i, user in enumerate(users):
        # Find rarest fish
        rarest = None
        rarest_idx = -1
        for fish_id in user.get("fish_collected", []):
            fish = next((f for f in FISH_DATABASE if f["id"] == fish_id), None)
            if fish:
                idx = RARITY_ORDER.index(fish["rarity"])
                if idx > rarest_idx:
                    rarest_idx = idx
                    rarest = fish["name"]
        
        leaderboard.append({
            "rank": i + 1,
            "username": user["username"],
            "points": user["points"],
            "fish_count": len(user.get("fish_collected", [])),
            "rarest_fish": rarest
        })
    
    return leaderboard

# ============== USER COLLECTION ==============
@api_router.get("/user/collection")
async def get_user_collection(user: dict = Depends(get_current_user)):
    collected = []
    for fish_id in user.get("fish_collected", []):
        fish = next((f for f in FISH_DATABASE if f["id"] == fish_id), None)
        if fish:
            collected.append({**fish, "color": RARITY_COLORS[fish["rarity"]]})
    
    # Sort by rarity
    collected.sort(key=lambda f: RARITY_ORDER.index(f["rarity"]), reverse=True)
    
    return {
        "fish": collected,
        "total": len(collected),
        "points": user["points"]
    }

# Include router
app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()
