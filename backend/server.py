from fastapi import FastAPI, APIRouter, HTTPException, Depends, Request, Response
from fastapi.responses import JSONResponse, FileResponse
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
from pymongo import ReturnDocument
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field, ConfigDict, EmailStr
from typing import List, Optional, Dict, Any
import uuid
from datetime import datetime, timezone, timedelta
import bcrypt
import jwt
import asyncio
import re
import hashlib
import secrets
import time
import resend
import base64
import httpx
from io import BytesIO
from reportlab.lib.pagesizes import letter, A4
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader

# Import the procedural geometry engine
from geometry_engine import generate_sacred_geometry_svg, generate_sacred_geometry_png, TRADITION_COLORS

# Import shared config and admin routes
import config
from admin_routes import admin_router, set_db as set_admin_db, init_resend

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# Validate all required environment variables
config.load_config()

# Initialize Resend after config is loaded
init_resend()

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# Environment variables
EMERGENT_LLM_KEY = os.environ.get('EMERGENT_LLM_KEY')
STRIPE_API_KEY = os.environ.get('STRIPE_API_KEY')

# Create the main app
app = FastAPI(title="MandalaMuse API")

# Create a router with the /api prefix
api_router = APIRouter(prefix="/api")

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# ============== MODELS ==============

class UserCreate(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)
    name: str = Field(min_length=1, max_length=80)

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class UserResponse(BaseModel):
    model_config = ConfigDict(extra="ignore")
    user_id: str
    email: str
    name: str
    picture: Optional[str] = None
    credits: int = 10
    # Accounts made before email verification existed have no flag and count as verified.
    email_verified: bool = True
    created_at: datetime

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse

class ArtworkCreate(BaseModel):
    intention: str = Field(min_length=1, max_length=300)
    tradition: str = "vedic"  # vedic, hermetic, minimalist, art_nouveau, sci_fi_mystic
    geometry_framework: str = "flower_of_life"  # seed_of_life, flower_of_life, golden_ratio, metatron, vesica_piscis, yin_yang, sri_yantra
    symmetry_type: int = 8  # 4, 6, 8, 12
    color_palette: str = "cosmic"  # cosmic, earthy, ethereal, monochrome, custom
    custom_colors: Optional[List[str]] = None
    print_size: str = "square"  # square, portrait, landscape
    generation_mode: str = "vector"  # vector (procedural SVG) or ai (OpenAI GPT Image)
    output_profile: str = "sigil"  # sigil (bold hierarchical) or blueprint (hairline technical)
    stroke_linecap: str = "round"  # butt, round, square - how line ends are drawn
    stroke_linejoin: str = "round"  # miter, round, bevel - how line corners are drawn

class ArtworkResponse(BaseModel):
    model_config = ConfigDict(extra="ignore")
    artwork_id: str
    user_id: str
    intention: str
    tradition: str
    geometry_framework: str
    symmetry_type: int
    color_palette: str
    main_image_base64: str
    svg_data: Optional[str] = None  # SVG string for vector mode
    social_crop_base64: Optional[str] = None
    meaning_card: Dict[str, Any]
    generation_mode: str = "vector"
    created_at: datetime

class PresetCreate(BaseModel):
    name: str
    intention: str
    tradition: str
    geometry_framework: str
    symmetry_type: int
    color_palette: str
    custom_colors: Optional[List[str]] = None

class PresetResponse(BaseModel):
    model_config = ConfigDict(extra="ignore")
    preset_id: str
    user_id: str
    name: str
    intention: str
    tradition: str
    geometry_framework: str
    symmetry_type: int
    color_palette: str
    custom_colors: Optional[List[str]] = None
    created_at: datetime

class CheckoutRequest(BaseModel):
    package_id: str  # starter, creator, unlimited
    origin_url: str

class CheckoutResponse(BaseModel):
    url: str
    session_id: str

# Credit packages
CREDIT_PACKAGES = {
    "starter": {"credits": 10, "price": 5.00, "name": "Starter Pack"},
    "creator": {"credits": 30, "price": 12.00, "name": "Creator Pack"},
    "unlimited": {"credits": 100, "price": 35.00, "name": "Studio Pack"},  # id kept for existing transactions
}

# ============== AUTH HELPERS ==============

def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')

def verify_password(password: str, hashed: str) -> bool:
    return bcrypt.checkpw(password.encode('utf-8'), hashed.encode('utf-8'))

def create_jwt_token(user_id: str, email: str) -> str:
    payload = {
        "user_id": user_id,
        "email": email,
        "exp": datetime.now(timezone.utc) + timedelta(days=7)
    }
    return jwt.encode(payload, config.JWT_SECRET, algorithm=config.JWT_ALGORITHM)

async def get_current_user(request: Request) -> dict:
    # Check cookie first
    session_token = request.cookies.get("session_token")
    
    # Then check Authorization header
    if not session_token:
        auth_header = request.headers.get("Authorization")
        if auth_header and auth_header.startswith("Bearer "):
            session_token = auth_header.split(" ")[1]
    
    if not session_token:
        raise HTTPException(status_code=401, detail="Not authenticated")
    
    # Try JWT first
    try:
        payload = jwt.decode(session_token, config.JWT_SECRET, algorithms=[config.JWT_ALGORITHM])
        user = await db.users.find_one({"user_id": payload["user_id"]}, {"_id": 0})
        if user:
            return user
    except jwt.InvalidTokenError:
        pass
    
    # Try session token (Google OAuth)
    session = await db.user_sessions.find_one({"session_token": session_token}, {"_id": 0})
    if session:
        expires_at = session.get("expires_at")
        if isinstance(expires_at, str):
            expires_at = datetime.fromisoformat(expires_at)
        if expires_at.tzinfo is None:
            expires_at = expires_at.replace(tzinfo=timezone.utc)
        if expires_at < datetime.now(timezone.utc):
            raise HTTPException(status_code=401, detail="Session expired")
        
        user = await db.users.find_one({"user_id": session["user_id"]}, {"_id": 0})
        if user:
            return user
    
    raise HTTPException(status_code=401, detail="Invalid token")

# ============== AUTH ROUTES ==============

def _email_query(email: str) -> dict:
    """Case-insensitive match, so Name@x.com and name@x.com are the same account."""
    return {"email": {"$regex": f"^{re.escape(email.strip())}$", "$options": "i"}}


@api_router.post("/auth/register", response_model=TokenResponse)
async def register(user_data: UserCreate, request: Request):
    # Each new account gets free credits, so limit sign-ups per visitor to slow down credit farming.
    if _too_many_reset_requests(f"register-ip:{_client_ip(request)}", limit=5, window_seconds=3600):
        raise HTTPException(status_code=429, detail="Too many new accounts from this network. Please try again later.")
    user_data.email = user_data.email.lower().strip()
    existing = await db.users.find_one(_email_query(user_data.email))
    if existing:
        raise HTTPException(
            status_code=400, 
            detail=f"An account with this email already exists. Please log in instead, or use a different email address."
        )
    
    user_id = f"user_{uuid.uuid4().hex[:12]}"
    user_doc = {
        "user_id": user_id,
        "email": user_data.email,
        "name": user_data.name,
        "password_hash": hash_password(user_data.password),
        "picture": None,
        # The 10 free credits arrive when the email is verified (see /auth/verify-email),
        # so throwaway addresses can't collect free AI generations.
        "credits": 0,
        "email_verified": False,
        "created_at": datetime.now(timezone.utc).isoformat()
    }
    await db.users.insert_one(user_doc)
    await _send_verification_email(user_id, user_data.email, user_data.name)
    
    token = create_jwt_token(user_id, user_data.email)
    user_doc.pop("password_hash", None)
    user_doc.pop("_id", None)
    user_doc["created_at"] = datetime.fromisoformat(user_doc["created_at"])
    
    return TokenResponse(access_token=token, user=UserResponse(**user_doc))

@api_router.post("/auth/login", response_model=TokenResponse)
async def login(credentials: UserLogin):
    user = await db.users.find_one({"email": credentials.email}, {"_id": 0}) or await db.users.find_one(_email_query(credentials.email), {"_id": 0})
    if not user or not user.get("password_hash") or not verify_password(credentials.password, user["password_hash"]):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    token = create_jwt_token(user["user_id"], user["email"])
    user.pop("password_hash", None)
    if isinstance(user["created_at"], str):
        user["created_at"] = datetime.fromisoformat(user["created_at"])
    
    return TokenResponse(access_token=token, user=UserResponse(**user))

@api_router.post("/auth/session")
async def process_session(request: Request, response: Response):
    """Process Google OAuth session_id"""
    body = await request.json()
    session_id = body.get("session_id")
    
    if not session_id:
        raise HTTPException(status_code=400, detail="session_id required")
    
    # Call Emergent Auth to get session data
    async with httpx.AsyncClient() as client:
        resp = await client.get(
            "https://demobackend.emergentagent.com/auth/v1/env/oauth/session-data",
            headers={"X-Session-ID": session_id}
        )
        if resp.status_code != 200:
            raise HTTPException(status_code=401, detail="Invalid session")
        
        session_data = resp.json()
    
    # Check if user exists
    email = session_data["email"]
    user = await db.users.find_one({"email": email}, {"_id": 0})
    
    is_new_user = False
    if not user:
        # Create new user
        user_id = f"user_{uuid.uuid4().hex[:12]}"
        user = {
            "user_id": user_id,
            "email": email,
            "name": session_data.get("name", "User"),
            "picture": session_data.get("picture"),
            "credits": 10,
            "email_verified": True,  # Google has verified this address
            "signup_bonus_granted": True,
            "created_at": datetime.now(timezone.utc).isoformat()
        }
        await db.users.insert_one(user)
        
        # Log initial credits for audit trail
        await db.credit_history.insert_one({
            "user_id": user_id,
            "type": "signup_bonus",
            "amount": 10,
            "balance_after": 10,
            "description": "Welcome bonus - 10 free credits (Google sign-in)",
            "reference_id": None,
            "reference_type": "registration",
            "created_at": datetime.now(timezone.utc)
        })
    else:
        user_id = user["user_id"]
        # Update picture/name if needed
        await db.users.update_one(
            {"user_id": user_id},
            {"$set": {"picture": session_data.get("picture"), "name": session_data.get("name", user["name"])}}
        )
    
    # Store session
    session_token = session_data["session_token"]
    expires_at = datetime.now(timezone.utc) + timedelta(days=7)
    
    await db.user_sessions.update_one(
        {"user_id": user_id},
        {"$set": {
            "session_token": session_token,
            "expires_at": expires_at.isoformat(),
            "created_at": datetime.now(timezone.utc).isoformat()
        }},
        upsert=True
    )
    
    # Set cookie
    response.set_cookie(
        key="session_token",
        value=session_token,
        httponly=True,
        secure=True,
        samesite="none",
        path="/",
        max_age=7*24*60*60
    )
    
    user = await db.users.find_one({"user_id": user_id}, {"_id": 0})
    user.pop("password_hash", None)
    if isinstance(user["created_at"], str):
        user["created_at"] = datetime.fromisoformat(user["created_at"])
    
    # Generate JWT token for API calls (Google OAuth users need this too)
    jwt_token = create_jwt_token(user_id, email)
    
    return {"access_token": jwt_token, "user": UserResponse(**user)}

@api_router.get("/auth/me", response_model=UserResponse)
async def get_me(user: dict = Depends(get_current_user)):
    user.pop("password_hash", None)
    if isinstance(user["created_at"], str):
        user["created_at"] = datetime.fromisoformat(user["created_at"])
    return UserResponse(**user)

@api_router.post("/auth/logout")
async def logout(request: Request, response: Response):
    session_token = request.cookies.get("session_token")
    if session_token:
        await db.user_sessions.delete_one({"session_token": session_token})
    response.delete_cookie("session_token", path="/")
    return {"message": "Logged out"}

# ============== PASSWORD RESET ==============

RESET_TOKEN_TTL = timedelta(hours=1)
FRONTEND_URL = os.environ.get("FRONTEND_URL", "https://urbantechmuse.com").rstrip("/")
_reset_attempts: Dict[str, List[float]] = {}


class ForgotPasswordRequest(BaseModel):
    email: EmailStr


class ResetPasswordRequest(BaseModel):
    token: str = Field(min_length=20, max_length=200)
    password: str = Field(min_length=8, max_length=128)


def _client_ip(request: Request) -> str:
    """Visitor IP. The app runs behind a proxy, so the first X-Forwarded-For entry is the visitor;
    request.client.host alone would be the proxy and every visitor would share one limit."""
    forwarded = request.headers.get("x-forwarded-for", "")
    if forwarded:
        return forwarded.split(",")[0].strip()
    return request.client.host if request.client else "unknown"


def _hash_reset_token(token: str) -> str:
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def _too_many_reset_requests(key: str, limit: int = 5, window_seconds: int = 3600) -> bool:
    now = time.time()
    recent = [t for t in _reset_attempts.get(key, []) if now - t < window_seconds]
    recent.append(now)
    _reset_attempts[key] = recent
    return len(recent) > limit


GENERIC_RESET_MESSAGE = "If an account exists for that email, we've sent a link to reset your password."


@api_router.post("/auth/forgot-password")
async def forgot_password(body: ForgotPasswordRequest, request: Request):
    """Email a one-time reset link. Always answers the same way, so it can't be used to check which emails have accounts."""
    client_ip = _client_ip(request)
    email = body.email.lower().strip()
    if _too_many_reset_requests(f"ip:{client_ip}") or _too_many_reset_requests(f"email:{email}", limit=3):
        raise HTTPException(status_code=429, detail="Too many requests. Please try again later.")

    user = await db.users.find_one({"email": body.email}, {"_id": 0})
    if not user:
        user = await db.users.find_one({"email": {"$regex": f"^{re.escape(email)}$", "$options": "i"}}, {"_id": 0})
    if user:
        token = secrets.token_urlsafe(32)
        await db.password_resets.delete_many({"user_id": user["user_id"]})
        await db.password_resets.insert_one({
            "user_id": user["user_id"],
            "token_hash": _hash_reset_token(token),
            "expires_at": datetime.now(timezone.utc) + RESET_TOKEN_TTL,
            "created_at": datetime.now(timezone.utc),
        })
        link = f"{FRONTEND_URL}/reset-password?token={token}"
        html = (
            "<p>Hi,</p>"
            "<p>Someone asked to reset the password for your MandalaMuse account. "
            "If it was you, use this link within the next hour:</p>"
            f'<p><a href="{link}">Reset my password</a></p>'
            "<p>If you didn't ask for this, you can ignore this email. Your password won't change.</p>"
        )
        if config.RESEND_API_KEY and config.RESEND_API_KEY != "placeholder":
            try:
                await asyncio.to_thread(resend.Emails.send, {
                    "from": config.SENDER_EMAIL,
                    "to": [user["email"]],
                    "subject": "Reset your MandalaMuse password",
                    "html": html,
                })
            except Exception as e:
                logger.error(f"Password reset email failed: {e}")
        else:
            logger.warning("RESEND_API_KEY not set: password reset email not sent")

    return {"success": True, "message": GENERIC_RESET_MESSAGE}


@api_router.post("/auth/reset-password")
async def reset_password(body: ResetPasswordRequest, request: Request):
    client_ip = _client_ip(request)
    if _too_many_reset_requests(f"reset-ip:{client_ip}", limit=10):
        raise HTTPException(status_code=429, detail="Too many attempts. Please try again later.")

    record = await db.password_resets.find_one({"token_hash": _hash_reset_token(body.token)}, {"_id": 0})
    expires_at = record.get("expires_at") if record else None
    if isinstance(expires_at, datetime) and expires_at.tzinfo is None:
        expires_at = expires_at.replace(tzinfo=timezone.utc)
    if not record or not expires_at or expires_at < datetime.now(timezone.utc):
        raise HTTPException(status_code=400, detail="This reset link is invalid or has expired. Please request a new one.")

    await db.users.update_one(
        {"user_id": record["user_id"]},
        {"$set": {"password_hash": hash_password(body.password), "password_changed_at": datetime.now(timezone.utc).isoformat()}},
    )
    # One-time use, and sign out other browser sessions (Google sign-in sessions)
    await db.password_resets.delete_many({"user_id": record["user_id"]})
    await db.user_sessions.delete_many({"user_id": record["user_id"]})
    return {"success": True, "message": "Your password has been updated. You can sign in now."}


# ============== EMAIL VERIFICATION ==============

SIGNUP_BONUS_CREDITS = 10
VERIFY_TOKEN_TTL = timedelta(hours=48)


async def _send_verification_email(user_id: str, email: str, name: str) -> None:
    """Email a one-time link that verifies the address and adds the free starter credits."""
    token = secrets.token_urlsafe(32)
    await db.email_verifications.delete_many({"user_id": user_id})
    await db.email_verifications.insert_one({
        "user_id": user_id,
        "token_hash": _hash_reset_token(token),
        "expires_at": datetime.now(timezone.utc) + VERIFY_TOKEN_TTL,
        "created_at": datetime.now(timezone.utc),
    })
    link = f"{FRONTEND_URL}/verify-email?token={token}"
    safe_name = (name or "there").replace("<", "").replace(">", "")
    html = (
        f"<p>Hi {safe_name},</p>"
        "<p>Welcome to MandalaMuse. Confirm your email to get your "
        f"{SIGNUP_BONUS_CREDITS} free credits:</p>"
        f'<p><a href="{link}">Verify my email</a></p>'
        "<p>The link works for 48 hours. If you didn't create an account, you can ignore this email.</p>"
    )
    if config.RESEND_API_KEY and config.RESEND_API_KEY != "placeholder":
        try:
            await asyncio.to_thread(resend.Emails.send, {
                "from": config.SENDER_EMAIL,
                "to": [email],
                "subject": "Verify your email for 10 free MandalaMuse credits",
                "html": html,
            })
        except Exception as e:
            logger.error(f"Verification email failed: {e}")
    else:
        logger.warning("RESEND_API_KEY not set: verification email not sent")


class VerifyEmailRequest(BaseModel):
    token: str = Field(min_length=20, max_length=200)


@api_router.post("/auth/verify-email")
async def verify_email(body: VerifyEmailRequest, request: Request):
    if _too_many_reset_requests(f"verify-ip:{_client_ip(request)}", limit=20):
        raise HTTPException(status_code=429, detail="Too many attempts. Please try again later.")
    record = await db.email_verifications.find_one({"token_hash": _hash_reset_token(body.token)}, {"_id": 0})
    expires_at = record.get("expires_at") if record else None
    if isinstance(expires_at, datetime) and expires_at.tzinfo is None:
        expires_at = expires_at.replace(tzinfo=timezone.utc)
    if not record or not expires_at or expires_at < datetime.now(timezone.utc):
        raise HTTPException(status_code=400, detail="This verification link is invalid or has expired. Sign in and send a new one.")

    user_id = record["user_id"]
    await db.users.update_one({"user_id": user_id}, {"$set": {"email_verified": True}})
    # Add the starter credits once: only the request that sets the flag gets them.
    granted = await db.users.find_one_and_update(
        {"user_id": user_id, "signup_bonus_granted": {"$ne": True}},
        {"$set": {"signup_bonus_granted": True}, "$inc": {"credits": SIGNUP_BONUS_CREDITS}},
        projection={"_id": 0, "credits": 1},
        return_document=ReturnDocument.BEFORE,
    )
    await db.email_verifications.delete_many({"user_id": user_id})
    if granted:
        await db.credit_history.insert_one({
            "user_id": user_id,
            "type": "signup_bonus",
            "amount": SIGNUP_BONUS_CREDITS,
            "balance_after": granted.get("credits", 0) + SIGNUP_BONUS_CREDITS,
            "description": f"Welcome bonus - {SIGNUP_BONUS_CREDITS} free credits (email verified)",
            "reference_id": None,
            "reference_type": "registration",
            "created_at": datetime.now(timezone.utc),
        })
    return {"success": True, "credits_added": SIGNUP_BONUS_CREDITS if granted else 0}


@api_router.post("/auth/resend-verification")
async def resend_verification(user: dict = Depends(get_current_user)):
    if user.get("email_verified", True):
        return {"success": True, "message": "Your email is already verified."}
    if _too_many_reset_requests(f"verify-resend:{user['user_id']}", limit=3):
        raise HTTPException(status_code=429, detail="Too many emails sent. Please wait an hour and try again.")
    await _send_verification_email(user["user_id"], user["email"], user.get("name", ""))
    return {"success": True, "message": "We sent a new verification link to your email."}

# ============== ARTWORK GENERATION ==============

def generate_meaning_card(intention: str, tradition: str, geometry: str, symmetry: int, output_profile: str = "sigil") -> dict:
    """Generate meaning card with symbolism and ritual prompt.
    
    Args:
        output_profile: 'sigil' or 'blueprint' - affects the title display
    """
    
    # Dynamic title based on output profile
    mode_suffix = "Blueprint" if output_profile == "blueprint" else "Sigil"
    
    tradition_meanings = {
        "vedic": {
            "title": f"Vedic {mode_suffix}",
            "description": "Rooted in ancient Hindu and Buddhist traditions, this design channels the cosmic order through precise geometric patterns.",
            "ritual": "Light a candle, sit comfortably, and gaze softly at the center. Breathe deeply and allow the pattern to guide your awareness inward."
        },
        "hermetic": {
            "title": f"Hermetic {mode_suffix}",
            "description": "Drawing from Western esoteric traditions, this piece embodies the principle 'As above, so below' through interconnected sacred forms.",
            "ritual": "Place this art in your sacred space. Trace the lines with your finger while speaking your intention aloud three times."
        },
        "minimalist": {
            "title": f"Minimalist {mode_suffix}",
            "description": "Stripped to essential forms, this design creates space for pure intention without distraction.",
            "ritual": "Use as a focus point for silent meditation. Let the simplicity clear your mind of complexity."
        },
        "art_nouveau": {
            "title": f"Art Nouveau {mode_suffix}",
            "description": "Organic curves meet sacred geometry, celebrating the divine in nature's forms.",
            "ritual": "Display where natural light touches it. Observe how shadows transform the piece throughout the day."
        },
        "sci_fi_mystic": {
            "title": f"Cosmic {mode_suffix}",
            "description": "Futuristic sacred geometry bridging ancient wisdom with cosmic consciousness.",
            "ritual": "Visualize this pattern as a portal. Imagine stepping through into your highest potential."
        }
    }
    
    geometry_meanings = {
        "seed_of_life": "The Seed of Life represents the seven days of creation, containing the blueprint of the universe.",
        "flower_of_life": "The Flower of Life holds the patterns of creation, connecting all living things through sacred proportion.",
        "golden_spiral": "The Golden Spiral reflects nature's growth pattern, found in galaxies, shells, and flowers.",
        "golden_ratio": "The Golden Spiral reflects nature's growth pattern, found in galaxies, shells, and flowers.",
        "metatron": "Metatron's Cube contains all Platonic solids, representing the architecture of the cosmos.",
        "vesica_piscis": "The Vesica Piscis is the space where two circles meet: the meeting of opposites from which new forms are born.",
        "yin_yang": "Yin and Yang hold two forces in one circle, each containing a seed of the other, in constant balance.",
        "sri_yantra": "The Sri Yantra's interlocking triangles join the masculine and feminine, rising and descending, around a single center point.",
        "sigil_hexagonal": "The hexagonal sigil builds on six-fold order, the structure of honeycombs and snowflakes, around a dual center.",
        "sigil_core": "The core sigil is built from the golden ratio itself, each circle scaled by phi from the last.",
        "nested_mandala": "Nested rings scaled by the golden ratio draw the eye inward, layer by layer, toward the center.",
        "torus_knot": "The torus knot is one unbroken line looping around a ring: continuous flow with no beginning and no end."
    }
    
    symmetry_meanings = {
        4: "Four-fold symmetry grounds energy, connecting to the four elements and cardinal directions.",
        6: "Six-fold symmetry creates harmony and balance, echoing the hexagonal patterns in nature.",
        8: "Eight-fold symmetry represents infinity and cosmic order, amplifying manifestation energy.",
        12: "Twelve-fold symmetry connects to celestial cycles, the zodiac, and universal completion."
    }
    
    tradition_info = tradition_meanings.get(tradition, tradition_meanings["vedic"])
    
    return {
        "title": tradition_info["title"],
        "intention": intention,
        "description": tradition_info["description"],
        "geometry_meaning": geometry_meanings.get(geometry, "Sacred geometric patterns hold universal wisdom."),
        "symmetry_meaning": symmetry_meanings.get(symmetry, "Symmetry creates balance and harmony."),
        "ritual_prompt": tradition_info["ritual"],
        "affirmation": f"I am aligned with {intention}. This sacred geometry amplifies my intention and connects me to universal flow."
    }

async def generate_sacred_art(params: ArtworkCreate) -> str:
    """Generate sacred geometry art using OpenAI GPT Image"""
    from emergentintegrations.llm.openai.image_generation import OpenAIImageGeneration
    
    # Build detailed prompt
    color_descriptions = {
        "cosmic": "deep space blues, cosmic purples, and starlight golds",
        "earthy": "warm terracotta, forest greens, and golden browns",
        "ethereal": "soft whites, pale blues, and silvery iridescence",
        "monochrome": "elegant black and white with shades of gray"
    }
    
    tradition_style = {
        "vedic": "intricate Vedic yantra style with precise geometric lines, Sanskrit-inspired patterns",
        "hermetic": "Western esoteric style with alchemical symbols, Hermetic geometric forms",
        "minimalist": "clean minimalist style with elegant simplicity, zen-like clarity",
        "art_nouveau": "flowing Art Nouveau style with organic curves meeting geometry, botanical elements",
        "sci_fi_mystic": "futuristic cosmic style with holographic elements, sci-fi sacred geometry"
    }
    
    geometry_desc = {
        "seed_of_life": "based on the Seed of Life pattern with seven overlapping circles",
        "flower_of_life": "incorporating the Flower of Life lattice with hexagonal symmetry",
        "golden_ratio": "following golden ratio spirals and Fibonacci proportions",
        "metatron": "using Metatron's Cube framework with interconnected platonic solids"
    }
    
    prompt = f"""Create a stunning sacred geometry mandala artwork for the intention: "{params.intention}".

Style: {tradition_style.get(params.tradition, tradition_style['vedic'])}
Geometry: {geometry_desc.get(params.geometry_framework, geometry_desc['flower_of_life'])}
Symmetry: {params.symmetry_type}-fold radial symmetry emanating from the center
Colors: {color_descriptions.get(params.color_palette, color_descriptions['cosmic'])}

The artwork should be:
- Highly detailed with intricate line work
- Perfectly symmetrical and balanced
- Suitable for spiritual practice and meditation
- Print-quality with clean edges
- Centered composition with the main mandala filling the frame
- Professional sacred geometry art quality"""

    image_gen = OpenAIImageGeneration(api_key=EMERGENT_LLM_KEY)
    images = await image_gen.generate_images(
        prompt=prompt,
        model="gpt-image-1",
        number_of_images=1
    )
    
    if images and len(images) > 0:
        return base64.b64encode(images[0]).decode('utf-8')
    raise HTTPException(status_code=500, detail="Failed to generate artwork")

@api_router.post("/artworks/generate", response_model=ArtworkResponse)
async def generate_artwork(params: ArtworkCreate, user: dict = Depends(get_current_user)):
    """Generate sacred geometry artwork - vector (procedural) or AI mode"""
    
    params.intention = params.intention.strip()
    if not params.intention:
        raise HTTPException(status_code=400, detail="Please enter an intention")

    # Take the credit before generating, in one step: two quick clicks can't both spend the last credit.
    before = await db.users.find_one_and_update(
        {"user_id": user["user_id"], "credits": {"$gte": 1}},
        {"$inc": {"credits": -1}},
        projection={"_id": 0, "credits": 1},
        return_document=ReturnDocument.BEFORE,
    )
    if not before:
        if user.get("email_verified", True) is False:
            raise HTTPException(status_code=402, detail="Verify your email to get your 10 free credits. Check your inbox, or resend the link from your gallery.")
        raise HTTPException(status_code=402, detail="Insufficient credits")
    balance_after = before.get("credits", 1) - 1
    try:
        return await _generate_and_save(params, user, balance_after)
    except Exception:
        # Generation failed: give the credit back.
        await db.users.update_one({"user_id": user["user_id"]}, {"$inc": {"credits": 1}})
        raise


async def _generate_and_save(params: ArtworkCreate, user: dict, balance_after: int) -> ArtworkResponse:

    logger.info(f"Generating artwork for user {user['user_id']} with intention: {params.intention}, mode: {params.generation_mode}")
    
    svg_data = None
    main_image_base64 = None
    
    if params.generation_mode == "vector":
        # Use procedural geometry engine (instant, mathematically precise)
        try:
            svg_string, svg_base64 = generate_sacred_geometry_svg(
                intention=params.intention,
                tradition=params.tradition,
                geometry_framework=params.geometry_framework,
                symmetry_type=params.symmetry_type,
                color_palette=params.color_palette,
                canvas_size=1024,
                output_profile=params.output_profile,  # sigil or blueprint
                stroke_linecap=params.stroke_linecap,
                stroke_linejoin=params.stroke_linejoin
            )
            svg_data = svg_string
            logger.info(f"SVG generated: {len(svg_string)} chars, has lines: {'<line' in svg_string}")
            
            # Also generate PNG for better compatibility
            _, png_base64 = generate_sacred_geometry_png(
                intention=params.intention,
                tradition=params.tradition,
                geometry_framework=params.geometry_framework,
                symmetry_type=params.symmetry_type,
                color_palette=params.color_palette,
                canvas_size=1024,
                scale=2.0,  # 2048px output
                output_profile=params.output_profile,  # sigil or blueprint
                stroke_linecap=params.stroke_linecap,
                stroke_linejoin=params.stroke_linejoin
            )
            main_image_base64 = png_base64  # PNG for image display
            logger.info(f"Vector geometry generated successfully (SVG + PNG) - Profile: {params.output_profile}, Linecap: {params.stroke_linecap}, Linejoin: {params.stroke_linejoin}")
        except Exception as e:
            logger.error(f"Vector generation failed: {e}")
            raise HTTPException(status_code=500, detail="Vector generation failed. Your credit was not used; please try again.")
    else:
        # Use AI generation (slower, more artistic)
        main_image_base64 = await generate_sacred_art(params)
    
    # Generate meaning card with output profile for correct title
    meaning_card = generate_meaning_card(
        params.intention,
        params.tradition,
        params.geometry_framework,
        params.symmetry_type,
        output_profile=params.output_profile  # Pass profile for title selection
    )
    
    # Create artwork record
    artwork_id = f"art_{uuid.uuid4().hex[:12]}"
    artwork_doc = {
        "artwork_id": artwork_id,
        "user_id": user["user_id"],
        "intention": params.intention,
        "tradition": params.tradition,
        "geometry_framework": params.geometry_framework,
        "symmetry_type": params.symmetry_type,
        "color_palette": params.color_palette,
        "custom_colors": params.custom_colors,
        "main_image_base64": main_image_base64,
        "svg_data": svg_data,
        "social_crop_base64": main_image_base64,
        "meaning_card": meaning_card,
        "generation_mode": params.generation_mode,
        "created_at": datetime.now(timezone.utc).isoformat()
    }
    
    await db.artworks.insert_one(artwork_doc)
    
    # The credit was already taken before generating (see generate_artwork).
    # Log credit usage for audit trail
    await db.credit_history.insert_one({
        "user_id": user["user_id"],
        "type": "usage",
        "amount": -1,
        "balance_after": balance_after,
        "description": f"Artwork generation: {params.geometry_framework}",
        "reference_id": artwork_id,
        "reference_type": "artwork",
        "created_at": datetime.now(timezone.utc)
    })
    
    artwork_doc.pop("_id", None)
    artwork_doc["created_at"] = datetime.fromisoformat(artwork_doc["created_at"])
    
    return ArtworkResponse(**artwork_doc)

@api_router.get("/artworks")
async def get_artworks(user: dict = Depends(get_current_user)):
    """Get user's artwork gallery - returns metadata only for performance"""
    artworks = await db.artworks.find(
        {"user_id": user["user_id"]},
        {
            "_id": 0,
            "artwork_id": 1,
            "user_id": 1,
            "intention": 1,
            "tradition": 1,
            "geometry_framework": 1,
            "symmetry_type": 1,
            "color_palette": 1,
            "meaning_card": 1,
            "created_at": 1,
            "main_image_base64": 1  # Keep for now since frontend displays thumbnails
        }
    ).sort("created_at", -1).to_list(100)
    
    for art in artworks:
        if isinstance(art["created_at"], str):
            art["created_at"] = datetime.fromisoformat(art["created_at"])
    
    return [ArtworkResponse(**art) for art in artworks]

@api_router.get("/artworks/{artwork_id}", response_model=ArtworkResponse)
async def get_artwork(artwork_id: str, user: dict = Depends(get_current_user)):
    """Get single artwork"""
    artwork = await db.artworks.find_one(
        {"artwork_id": artwork_id, "user_id": user["user_id"]},
        {"_id": 0}
    )
    if not artwork:
        raise HTTPException(status_code=404, detail="Artwork not found")
    
    if isinstance(artwork["created_at"], str):
        artwork["created_at"] = datetime.fromisoformat(artwork["created_at"])
    
    return ArtworkResponse(**artwork)

@api_router.delete("/artworks/{artwork_id}")
async def delete_artwork(artwork_id: str, user: dict = Depends(get_current_user)):
    """Delete artwork"""
    result = await db.artworks.delete_one(
        {"artwork_id": artwork_id, "user_id": user["user_id"]}
    )
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Artwork not found")
    return {"message": "Artwork deleted"}

# ============== EXPORT ROUTES ==============

@api_router.get("/artworks/{artwork_id}/export/png")
async def export_png(artwork_id: str, user: dict = Depends(get_current_user)):
    """Export artwork as PNG (base64)"""
    artwork = await db.artworks.find_one(
        {"artwork_id": artwork_id, "user_id": user["user_id"]},
        {"_id": 0, "main_image_base64": 1}
    )
    if not artwork:
        raise HTTPException(status_code=404, detail="Artwork not found")
    
    return {"image_base64": artwork["main_image_base64"], "format": "png"}

@api_router.get("/artworks/{artwork_id}/export/svg")
async def export_svg(artwork_id: str, user: dict = Depends(get_current_user)):
    """Export artwork as SVG (clean vector paths)"""
    artwork = await db.artworks.find_one(
        {"artwork_id": artwork_id, "user_id": user["user_id"]},
        {"_id": 0, "svg_data": 1, "generation_mode": 1}
    )
    if not artwork:
        raise HTTPException(status_code=404, detail="Artwork not found")
    
    if not artwork.get("svg_data"):
        raise HTTPException(status_code=400, detail="SVG not available for AI-generated artwork. Use vector mode for SVG export.")
    
    svg_base64 = base64.b64encode(artwork["svg_data"].encode('utf-8')).decode('utf-8')
    return {"svg_base64": svg_base64, "svg_string": artwork["svg_data"], "format": "svg"}

@api_router.get("/artworks/{artwork_id}/export/pdf")
async def export_pdf(artwork_id: str, user: dict = Depends(get_current_user)):
    """Export artwork as PDF poster with meaning card"""
    artwork = await db.artworks.find_one(
        {"artwork_id": artwork_id, "user_id": user["user_id"]},
        {"_id": 0}
    )
    if not artwork:
        raise HTTPException(status_code=404, detail="Artwork not found")
    
    # Create PDF
    buffer = BytesIO()
    c = canvas.Canvas(buffer, pagesize=A4)
    width, height = A4
    
    # Add image
    img_data = base64.b64decode(artwork["main_image_base64"])
    img = ImageReader(BytesIO(img_data))
    img_size = min(width - 100, height - 300)
    x = (width - img_size) / 2
    c.drawImage(img, x, height - img_size - 50, width=img_size, height=img_size)
    
    # Add meaning card text
    meaning = artwork["meaning_card"]
    y = height - img_size - 80
    
    c.setFont("Helvetica-Bold", 16)
    c.drawCentredString(width/2, y, meaning["title"])
    
    c.setFont("Helvetica", 10)
    y -= 25
    c.drawCentredString(width/2, y, f"Intention: {meaning['intention']}")
    
    y -= 20
    c.setFont("Helvetica", 9)
    # Word wrap description
    desc = meaning["description"]
    lines = [desc[i:i+80] for i in range(0, len(desc), 80)]
    for line in lines:
        c.drawCentredString(width/2, y, line)
        y -= 12
    
    y -= 10
    c.setFont("Helvetica-Oblique", 9)
    ritual = meaning["ritual_prompt"]
    lines = [ritual[i:i+80] for i in range(0, len(ritual), 80)]
    for line in lines:
        c.drawCentredString(width/2, y, line)
        y -= 12
    
    c.save()
    
    pdf_base64 = base64.b64encode(buffer.getvalue()).decode('utf-8')
    return {"pdf_base64": pdf_base64, "format": "pdf"}

# ============== PRESETS ROUTES ==============

@api_router.post("/presets", response_model=PresetResponse)
async def create_preset(preset: PresetCreate, user: dict = Depends(get_current_user)):
    """Save energy preset"""
    preset_id = f"preset_{uuid.uuid4().hex[:12]}"
    preset_doc = {
        "preset_id": preset_id,
        "user_id": user["user_id"],
        **preset.model_dump(),
        "created_at": datetime.now(timezone.utc).isoformat()
    }
    await db.presets.insert_one(preset_doc)
    preset_doc.pop("_id", None)
    preset_doc["created_at"] = datetime.fromisoformat(preset_doc["created_at"])
    return PresetResponse(**preset_doc)

@api_router.get("/presets", response_model=List[PresetResponse])
async def get_presets(user: dict = Depends(get_current_user)):
    """Get user's presets"""
    presets = await db.presets.find(
        {"user_id": user["user_id"]},
        {"_id": 0}
    ).to_list(100)
    
    for p in presets:
        if isinstance(p["created_at"], str):
            p["created_at"] = datetime.fromisoformat(p["created_at"])
    
    return [PresetResponse(**p) for p in presets]

@api_router.delete("/presets/{preset_id}")
async def delete_preset(preset_id: str, user: dict = Depends(get_current_user)):
    """Delete preset"""
    result = await db.presets.delete_one(
        {"preset_id": preset_id, "user_id": user["user_id"]}
    )
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Preset not found")
    return {"message": "Preset deleted"}

# ============== PAYMENT ROUTES ==============

@api_router.post("/payments/checkout", response_model=CheckoutResponse)
async def create_checkout(checkout: CheckoutRequest, user: dict = Depends(get_current_user)):
    """Create Stripe checkout session"""
    from emergentintegrations.payments.stripe.checkout import (
        StripeCheckout, CheckoutSessionRequest
    )
    
    package = CREDIT_PACKAGES.get(checkout.package_id)
    if not package:
        raise HTTPException(status_code=400, detail="Invalid package")
    
    success_url = f"{checkout.origin_url}/payment/callback?session_id={{CHECKOUT_SESSION_ID}}"
    cancel_url = f"{checkout.origin_url}/credits"
    
    stripe_checkout = StripeCheckout(
        api_key=STRIPE_API_KEY,
        webhook_url=f"{checkout.origin_url}/api/webhook/stripe"
    )
    
    request = CheckoutSessionRequest(
        amount=package["price"],
        currency="usd",
        success_url=success_url,
        cancel_url=cancel_url,
        metadata={
            "user_id": user["user_id"],
            "package_id": checkout.package_id,
            "credits": str(package["credits"])
        }
    )
    
    session = await stripe_checkout.create_checkout_session(request)
    
    # Create payment transaction record
    await db.payment_transactions.insert_one({
        "transaction_id": f"txn_{uuid.uuid4().hex[:12]}",
        "session_id": session.session_id,
        "user_id": user["user_id"],
        "package_id": checkout.package_id,
        "amount": package["price"],
        "currency": "usd",
        "credits": package["credits"],
        "payment_status": "pending",
        "created_at": datetime.now(timezone.utc).isoformat()
    })
    
    return CheckoutResponse(url=session.url, session_id=session.session_id)

@api_router.get("/payments/status/{session_id}")
async def get_payment_status(session_id: str, user: dict = Depends(get_current_user)):
    """Check payment status and credit user if successful"""
    from emergentintegrations.payments.stripe.checkout import StripeCheckout
    
    # Check if already processed
    txn = await db.payment_transactions.find_one(
        {"session_id": session_id, "user_id": user["user_id"]},
        {"_id": 0}
    )
    
    if not txn:
        raise HTTPException(status_code=404, detail="Transaction not found")
    
    if txn["payment_status"] == "paid":
        return {"status": "complete", "payment_status": "paid", "credits_added": txn["credits"]}
    
    # Check with Stripe
    stripe_checkout = StripeCheckout(api_key=STRIPE_API_KEY, webhook_url="")
    status = await stripe_checkout.get_checkout_status(session_id)
    
    if status.payment_status == "paid":
        # Mark the transaction paid in one step; only the request that wins this adds the credits,
        # so two status checks at the same time can't credit the same payment twice.
        claimed = await db.payment_transactions.update_one(
            {"session_id": session_id, "user_id": user["user_id"], "payment_status": {"$ne": "paid"}},
            {"$set": {"payment_status": "paid", "completed_at": datetime.now(timezone.utc).isoformat()}}
        )
        if claimed.modified_count == 0:
            return {"status": "complete", "payment_status": "paid", "credits_added": txn["credits"]}

        updated_user = await db.users.find_one_and_update(
            {"user_id": user["user_id"]},
            {"$inc": {"credits": txn["credits"]}},
            projection={"_id": 0, "credits": 1},
            return_document=ReturnDocument.AFTER,
        )
        new_balance = (updated_user or {}).get("credits", 0)
        
        # Log credit purchase for audit trail
        await db.credit_history.insert_one({
            "user_id": user["user_id"],
            "type": "purchase",
            "amount": txn["credits"],
            "balance_after": new_balance,
            "description": f"Credit purchase - {txn.get('package_id', 'unknown')} pack",
            "reference_id": session_id,
            "reference_type": "payment",
            "created_at": datetime.now(timezone.utc)
        })
        
        return {"status": "complete", "payment_status": "paid", "credits_added": txn["credits"]}
    
    return {"status": status.status, "payment_status": status.payment_status}

@api_router.post("/webhook/stripe")
async def stripe_webhook(request: Request):
    """Handle Stripe webhooks"""
    # For now, just acknowledge - we rely on polling
    return {"received": True}

# ============== BUG REPORT ROUTES (USER FACING) ==============

class BugReportCreate(BaseModel):
    title: str
    description: str
    page_url: Optional[str] = None
    browser_info: Optional[str] = None
    screenshot_base64: Optional[str] = None

@api_router.post("/bug-reports")
async def create_bug_report(report: BugReportCreate, request: Request):
    """Submit a bug report (works for both authenticated and anonymous users)."""
    user_id = None
    user_email = None
    
    # Try to get user if authenticated
    try:
        user = await get_current_user(request)
        user_id = user.get("user_id")
        user_email = user.get("email")
    except Exception:
        pass
    
    report_data = {
        "report_id": f"bug_{uuid.uuid4().hex[:12]}",
        "title": report.title,
        "description": report.description,
        "page_url": report.page_url,
        "browser_info": report.browser_info,
        "screenshot_base64": report.screenshot_base64,
        "user_id": user_id,
        "user_email": user_email,
        "status": "open",
        "created_at": datetime.now(timezone.utc)
    }
    
    await db.bug_reports.insert_one(report_data)
    
    return {"success": True, "report_id": report_data["report_id"]}

@api_router.get("/bug-reports/my")
async def get_my_bug_reports(user: dict = Depends(get_current_user)):
    """Get user's own bug reports."""
    reports = await db.bug_reports.find(
        {"user_id": user["user_id"]},
        {"_id": 0}
    ).sort("created_at", -1).to_list(50)
    
    return {"reports": reports}

# ============== CREDIT HISTORY ROUTES ==============

@api_router.get("/credits/history")
async def get_credit_history(
    user: dict = Depends(get_current_user),
    limit: int = 50,
    offset: int = 0
):
    """Get user's credit usage history for transparency and tracking."""
    history = await db.credit_history.find(
        {"user_id": user["user_id"]},
        {"_id": 0}
    ).sort("created_at", -1).skip(offset).limit(limit).to_list(limit)
    
    # Get total count for pagination
    total = await db.credit_history.count_documents({"user_id": user["user_id"]})
    
    # Convert datetime objects to ISO strings for JSON serialization
    for item in history:
        if isinstance(item.get("created_at"), datetime):
            item["created_at"] = item["created_at"].isoformat()
    
    return {
        "history": history,
        "total": total,
        "limit": limit,
        "offset": offset,
        "current_credits": user.get("credits", 0)
    }

@api_router.get("/credits/summary")
async def get_credit_summary(user: dict = Depends(get_current_user)):
    """Get a summary of credit usage statistics."""
    user_id = user["user_id"]
    
    # Total credits used (negative amounts)
    usage_pipeline = [
        {"$match": {"user_id": user_id, "amount": {"$lt": 0}}},
        {"$group": {"_id": None, "total_used": {"$sum": {"$abs": "$amount"}}}}
    ]
    usage_result = await db.credit_history.aggregate(usage_pipeline).to_list(1)
    total_used = usage_result[0]["total_used"] if usage_result else 0
    
    # Total credits added (positive amounts)
    added_pipeline = [
        {"$match": {"user_id": user_id, "amount": {"$gt": 0}}},
        {"$group": {"_id": None, "total_added": {"$sum": "$amount"}}}
    ]
    added_result = await db.credit_history.aggregate(added_pipeline).to_list(1)
    total_added = added_result[0]["total_added"] if added_result else 0
    
    # Count by type
    type_pipeline = [
        {"$match": {"user_id": user_id}},
        {"$group": {"_id": "$type", "count": {"$sum": 1}}}
    ]
    type_result = await db.credit_history.aggregate(type_pipeline).to_list(100)
    type_counts = {item["_id"]: item["count"] for item in type_result}
    
    # Artwork count
    artwork_count = await db.artworks.count_documents({"user_id": user_id})
    
    return {
        "current_credits": user.get("credits", 0),
        "total_used": total_used,
        "total_added": total_added,
        "artwork_count": artwork_count,
        "transaction_counts": type_counts
    }

# ============== ROOT ROUTES ==============

@api_router.get("/")
async def root():
    return {"message": "MandalaMuse API", "version": "1.0.0"}

@api_router.get("/health")
async def health():
    return {"status": "healthy"}

# Include the router
app.include_router(api_router)

# Include admin router and set database reference
set_admin_db(db)
app.include_router(admin_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()
