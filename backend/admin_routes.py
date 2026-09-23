"""
MandalaMuse Admin Portal API Routes
Provides admin authentication, user management, artwork viewing,
bug reports, email functionality, and payment management.
"""

from fastapi import APIRouter, HTTPException, Depends, Request
from pydantic import BaseModel, EmailStr, Field
from typing import List, Optional, Dict, Any
from datetime import datetime, timezone
from motor.motor_asyncio import AsyncIOMotorClient
import jwt
import asyncio
import resend
import logging

logger = logging.getLogger(__name__)

# Admin Router
admin_router = APIRouter(prefix="/api/admin", tags=["admin"])

# Shared config — populated by config.load_config() in server.py
import config

# Resend is initialized after config.load_config() via init_resend()
def init_resend():
    if config.RESEND_API_KEY:
        resend.api_key = config.RESEND_API_KEY

# Database reference (will be set from server.py)
db = None

def set_db(database):
    global db
    db = database

# ============== MODELS ==============

class AdminLogin(BaseModel):
    email: EmailStr
    password: str

class AdminTokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    is_admin: bool = True

class UserUpdateCredits(BaseModel):
    credits: int
    reason: str = "Admin adjustment"

class GiftCreditsRequest(BaseModel):
    user_id: str
    credits: int
    reason: str = "Admin gift"

class RefundRequest(BaseModel):
    transaction_id: str
    reason: str = "Admin refund"

class BugReportCreate(BaseModel):
    title: str
    description: str
    page_url: Optional[str] = None
    browser_info: Optional[str] = None

class BugReportUpdate(BaseModel):
    status: str  # open, in_progress, resolved, closed
    admin_notes: Optional[str] = None

class EmailRequest(BaseModel):
    recipient_email: EmailStr
    subject: str
    html_content: str

class BulkEmailRequest(BaseModel):
    recipient_emails: List[EmailStr]
    subject: str
    html_content: str

class UserSelectionEmailRequest(BaseModel):
    user_ids: List[str]
    subject: str
    html_content: str

# ============== AUTH HELPERS ==============

def create_admin_token(email: str) -> str:
    payload = {
        "email": email,
        "is_admin": True,
        "exp": datetime.now(timezone.utc).timestamp() + (7 * 24 * 60 * 60)  # 7 days
    }
    return jwt.encode(payload, config.JWT_SECRET, algorithm=config.JWT_ALGORITHM)

async def verify_admin(request: Request) -> dict:
    """Verify admin authentication from JWT token."""
    auth_header = request.headers.get("Authorization")
    if not auth_header or not auth_header.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Admin authentication required")
    
    token = auth_header.split(" ")[1]
    try:
        payload = jwt.decode(token, config.JWT_SECRET, algorithms=[config.JWT_ALGORITHM])
        if not payload.get("is_admin"):
            raise HTTPException(status_code=403, detail="Admin access required")
        return payload
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid admin token")

# ============== AUTH ROUTES ==============

@admin_router.post("/login", response_model=AdminTokenResponse)
async def admin_login(credentials: AdminLogin):
    """Admin login with credentials from environment variables."""
    if credentials.email != config.ADMIN_EMAIL or credentials.password != config.ADMIN_PASSWORD:
        raise HTTPException(status_code=401, detail="Invalid admin credentials")
    
    token = create_admin_token(credentials.email)
    return AdminTokenResponse(access_token=token)

@admin_router.get("/verify")
async def verify_admin_token(admin: dict = Depends(verify_admin)):
    """Verify admin token is valid."""
    return {"status": "valid", "email": admin.get("email")}

# ============== DASHBOARD ROUTES ==============

@admin_router.get("/dashboard/stats")
async def get_dashboard_stats(admin: dict = Depends(verify_admin)):
    """Get dashboard statistics."""
    total_users = await db.users.count_documents({})
    total_artworks = await db.artworks.count_documents({})
    total_transactions = await db.payment_transactions.count_documents({}) if "payment_transactions" in await db.list_collection_names() else 0
    open_bugs = await db.bug_reports.count_documents({"status": {"$in": ["open", "in_progress"]}}) if "bug_reports" in await db.list_collection_names() else 0
    
    # Filter for real (non-test) users
    test_exclude_filters = [
        {"email": {"$not": {"$regex": "@test\\.", "$options": "i"}}},
        {"email": {"$not": {"$regex": "@test$", "$options": "i"}}},
        {"email": {"$not": {"$regex": "@example\\.", "$options": "i"}}},
        {"email": {"$not": {"$regex": "@example$", "$options": "i"}}},
        {"email": {"$not": {"$regex": "@mandala-test\\.", "$options": "i"}}},
        {"email": {"$not": {"$regex": "@mandalamuse-test\\.", "$options": "i"}}},
        {"email": {"$not": {"$regex": "@mandalamuse\\.com$", "$options": "i"}}},
        {"email": {"$not": {"$regex": "^test[_-]", "$options": "i"}}},
        {"email": {"$not": {"$regex": "_test@", "$options": "i"}}},
        {"email": {"$not": {"$regex": "_test_", "$options": "i"}}},
        {"email": {"$not": {"$regex": "^verify_", "$options": "i"}}},
        {"email": {"$not": {"$regex": "^blueprint_", "$options": "i"}}},
        {"email": {"$not": {"$regex": "^studio_", "$options": "i"}}},
        {"email": {"$not": {"$regex": "^mobile_", "$options": "i"}}},
        {"email": {"$not": {"$regex": "^oauth_", "$options": "i"}}},
        {"email": {"$not": {"$regex": "^dashboard_", "$options": "i"}}},
        {"email": {"$not": {"$regex": "^terms_", "$options": "i"}}},
    ]
    real_user_query = {"$and": test_exclude_filters}
    real_users = await db.users.count_documents(real_user_query)
    
    # Recent signups (last 7 days) - created_at is stored as ISO string
    from datetime import timedelta
    seven_days_ago = (datetime.now(timezone.utc) - timedelta(days=7)).isoformat()
    recent_signups = await db.users.count_documents({
        "$and": test_exclude_filters + [{"created_at": {"$gte": seven_days_ago}}]
    })
    
    # Total credits across all users
    pipeline = [{"$group": {"_id": None, "total_credits": {"$sum": "$credits"}}}]
    credits_result = await db.users.aggregate(pipeline).to_list(1)
    total_credits = credits_result[0]["total_credits"] if credits_result else 0
    
    # Revenue (completed transactions)
    if "payment_transactions" in await db.list_collection_names():
        revenue_pipeline = [
            {"$match": {"payment_status": "paid"}},
            {"$group": {"_id": None, "total": {"$sum": "$amount"}}}
        ]
        revenue_result = await db.payment_transactions.aggregate(revenue_pipeline).to_list(1)
        total_revenue = revenue_result[0]["total"] if revenue_result else 0
    else:
        total_revenue = 0
    
    return {
        "total_users": real_users,
        "total_users_all": total_users,
        "total_artworks": total_artworks,
        "total_transactions": total_transactions,
        "open_bugs": open_bugs,
        "recent_signups": recent_signups,
        "total_credits": total_credits,
        "total_revenue": total_revenue
    }

# ============== USER MANAGEMENT ROUTES ==============

@admin_router.get("/users")
async def list_users(
    skip: int = 0,
    limit: int = 50,
    search: Optional[str] = None,
    filter_type: Optional[str] = None,  # 'all', 'real', 'test'
    admin: dict = Depends(verify_admin)
):
    """List all users with pagination, search, and filtering."""
    query = {}
    if search:
        query = {
            "$or": [
                {"email": {"$regex": search, "$options": "i"}},
                {"name": {"$regex": search, "$options": "i"}}
            ]
        }
    
    # Apply test account filter at database level for better performance
    # Patterns that identify test/automated accounts
    test_domain_patterns = ['@test\\.', '@test$', '@example\\.', '@example$', '@mandala-test\\.', '@mandalamuse-test\\.', '@mandalamuse\\.com$']
    test_prefix_patterns = ['^test[_-]', '_test@', '_test_', 'testing[_-]', '^verify_', '^blueprint_', '^yinyang_', '^studio_', '^mobile_', '^oauth_', '^dashboard_', '^final_', '^terms_']
    if filter_type == 'real':
        # Exclude test accounts
        email_filters = [{"email": {"$not": {"$regex": pattern, "$options": "i"}}} for pattern in test_domain_patterns + test_prefix_patterns]
        if query:
            query = {"$and": [query, {"$and": email_filters}]}
        else:
            query = {"$and": email_filters}
    elif filter_type == 'test':
        # Only test accounts
        email_filters = [{"email": {"$regex": pattern, "$options": "i"}} for pattern in test_domain_patterns + test_prefix_patterns]
        if query:
            query = {"$and": [query, {"$or": email_filters}]}
        else:
            query = {"$or": email_filters}
    
    users = await db.users.find(query, {"_id": 0, "hashed_password": 0, "password_hash": 0}).sort("created_at", -1).skip(skip).limit(limit).to_list(limit)
    total = await db.users.count_documents(query)
    
    return {"users": users, "total": total, "skip": skip, "limit": limit}

@admin_router.get("/users/{user_id}")
async def get_user_details(user_id: str, admin: dict = Depends(verify_admin)):
    """Get detailed user information."""
    user = await db.users.find_one({"user_id": user_id}, {"_id": 0, "hashed_password": 0})
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Get user's artwork count
    artwork_count = await db.artworks.count_documents({"user_id": user_id})
    
    # Get user's transactions
    transactions = []
    if "payment_transactions" in await db.list_collection_names():
        transactions = await db.payment_transactions.find(
            {"user_id": user_id}, {"_id": 0}
        ).sort("created_at", -1).limit(10).to_list(10)
    
    return {
        "user": user,
        "artwork_count": artwork_count,
        "recent_transactions": transactions
    }

@admin_router.patch("/users/{user_id}/credits")
async def update_user_credits(
    user_id: str,
    update: UserUpdateCredits,
    admin: dict = Depends(verify_admin)
):
    """Update user credits (add or set)."""
    user = await db.users.find_one({"user_id": user_id})
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Update credits
    result = await db.users.update_one(
        {"user_id": user_id},
        {"$set": {"credits": update.credits}}
    )
    
    # Log the credit adjustment
    await db.credit_adjustments.insert_one({
        "adjustment_id": f"adj_{datetime.now(timezone.utc).timestamp()}",
        "user_id": user_id,
        "previous_credits": user.get("credits", 0),
        "new_credits": update.credits,
        "reason": update.reason,
        "admin_email": admin.get("email"),
        "created_at": datetime.now(timezone.utc)
    })
    
    return {"success": True, "new_credits": update.credits}

@admin_router.post("/gift-credits")
async def gift_credits(request: GiftCreditsRequest, admin: dict = Depends(verify_admin)):
    """Gift credits to a user."""
    user = await db.users.find_one({"user_id": request.user_id})
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    current_credits = user.get("credits", 0)
    new_credits = current_credits + request.credits
    
    # Safeguard: Cap credits at 1000 to prevent accidental over-allocation
    if new_credits > 1000:
        raise HTTPException(
            status_code=400, 
            detail=f"Credit limit exceeded. Maximum allowed is 1000. Current: {current_credits}, Requested: {request.credits}"
        )
    
    await db.users.update_one(
        {"user_id": request.user_id},
        {"$set": {"credits": new_credits}}
    )
    
    # Log the gift in admin adjustments
    await db.credit_adjustments.insert_one({
        "adjustment_id": f"gift_{datetime.now(timezone.utc).timestamp()}",
        "user_id": request.user_id,
        "previous_credits": current_credits,
        "new_credits": new_credits,
        "credits_added": request.credits,
        "reason": request.reason,
        "type": "gift",
        "admin_email": admin.get("email"),
        "created_at": datetime.now(timezone.utc)
    })
    
    # Also log in user's credit history for transparency
    await db.credit_history.insert_one({
        "user_id": request.user_id,
        "type": "admin_gift",
        "amount": request.credits,
        "balance_after": new_credits,
        "description": f"Credits gifted by admin: {request.reason or 'No reason provided'}",
        "reference_id": None,
        "reference_type": "admin_gift",
        "created_at": datetime.now(timezone.utc)
    })
    
    return {"success": True, "previous_credits": current_credits, "new_credits": new_credits}

# ============== ARTWORK VIEWING ROUTES ==============

@admin_router.get("/artworks")
async def list_artworks(
    skip: int = 0,
    limit: int = 20,
    user_id: Optional[str] = None,
    filter_type: Optional[str] = None,  # 'all', 'real', 'test'
    admin: dict = Depends(verify_admin)
):
    """List all artworks with optional user filter. Excludes large data fields for performance."""
    query = {}
    if user_id:
        query["user_id"] = user_id
    
    # Exclude ALL large image fields for list view
    # Thumbnails will be loaded separately via /admin/artworks/{id}/thumbnail
    projection = {
        "_id": 0,
        "svg_data": 0,
        "main_image_base64": 0,
        "meaning_card": 0,
        "png_base64": 0,
        "social_crop_base64": 0,
        "poster_base64": 0
    }
    
    artworks = await db.artworks.find(query, projection).sort("created_at", -1).skip(skip).limit(limit).to_list(limit)
    total = await db.artworks.count_documents(query)
    
    # Batch fetch user info to avoid N+1 queries
    user_ids = list(set(a.get("user_id") for a in artworks if a.get("user_id")))
    if user_ids:
        users = await db.users.find(
            {"user_id": {"$in": user_ids}}, 
            {"_id": 0, "user_id": 1, "email": 1, "name": 1}
        ).to_list(len(user_ids))
        user_map = {u["user_id"]: u for u in users}
        for artwork in artworks:
            user_info = user_map.get(artwork.get("user_id"))
            artwork["user_info"] = user_info
            artwork["user_email"] = user_info.get("email") if user_info else None
    
    # Apply test account filter if specified (server-side filtering)
    if filter_type and filter_type != 'all':
        import re
        test_re = re.compile(r'@test\b|@example\b|@mandala-test\.|@mandalamuse-test\.|@mandalamuse\.com$|^test[_-]|_test@|_test_|testing[_-]|^verify_|^blueprint_|^yinyang_|^studio_|^mobile_|^oauth_|^dashboard_|^final_|^terms_', re.IGNORECASE)
        
        def is_test_account(email):
            if not email:
                return False
            return bool(test_re.search(email))
        
        if filter_type == 'real':
            artworks = [a for a in artworks if not is_test_account(a.get("user_email"))]
        elif filter_type == 'test':
            artworks = [a for a in artworks if is_test_account(a.get("user_email"))]
    
    return {"artworks": artworks, "total": total, "skip": skip, "limit": limit}

@admin_router.get("/artworks/{artwork_id}")
async def get_artwork_details(artwork_id: str, admin: dict = Depends(verify_admin)):
    """Get detailed artwork information for troubleshooting."""
    artwork = await db.artworks.find_one({"artwork_id": artwork_id}, {"_id": 0})
    if not artwork:
        raise HTTPException(status_code=404, detail="Artwork not found")
    
    user = await db.users.find_one({"user_id": artwork.get("user_id")}, {"_id": 0, "email": 1, "name": 1})
    
    return {"artwork": artwork, "user_info": user}

@admin_router.get("/artworks/{artwork_id}/thumbnail")
async def get_artwork_thumbnail(artwork_id: str, admin: dict = Depends(verify_admin)):
    """Get artwork thumbnail image (compressed for fast loading)."""
    import base64
    from io import BytesIO
    
    artwork = await db.artworks.find_one(
        {"artwork_id": artwork_id}, 
        {"_id": 0, "main_image_base64": 1, "svg_data": 1}
    )
    if not artwork:
        raise HTTPException(status_code=404, detail="Artwork not found")
    
    # Return the main image if available
    if artwork.get("main_image_base64"):
        # For now, return the full image - in production you'd want to compress this
        return {"thumbnail": artwork["main_image_base64"], "type": "png"}
    
    # If no PNG, try to return a placeholder or SVG
    if artwork.get("svg_data"):
        return {"thumbnail": base64.b64encode(artwork["svg_data"].encode()).decode(), "type": "svg"}
    
    return {"thumbnail": None, "type": None}

# ============== BUG REPORTS ROUTES ==============

@admin_router.get("/bug-reports")
async def list_bug_reports(
    skip: int = 0,
    limit: int = 50,
    status: Optional[str] = None,
    admin: dict = Depends(verify_admin)
):
    """List all bug reports."""
    query = {}
    if status:
        query["status"] = status
    
    # Ensure collection exists
    if "bug_reports" not in await db.list_collection_names():
        return {"bug_reports": [], "total": 0, "skip": skip, "limit": limit}
    
    reports = await db.bug_reports.find(query, {"_id": 0}).sort("created_at", -1).skip(skip).limit(limit).to_list(limit)
    total = await db.bug_reports.count_documents(query)
    
    # Batch fetch user info to avoid N+1 queries
    user_ids = list(set(r.get("user_id") for r in reports if r.get("user_id")))
    if user_ids:
        users = await db.users.find(
            {"user_id": {"$in": user_ids}}, 
            {"_id": 0, "user_id": 1, "email": 1, "name": 1}
        ).to_list(len(user_ids))
        user_map = {u["user_id"]: u for u in users}
        for report in reports:
            if report.get("user_id"):
                report["user_info"] = user_map.get(report["user_id"])
    
    return {"bug_reports": reports, "total": total, "skip": skip, "limit": limit}

@admin_router.get("/bug-reports/{report_id}")
async def get_bug_report(report_id: str, admin: dict = Depends(verify_admin)):
    """Get bug report details."""
    report = await db.bug_reports.find_one({"report_id": report_id}, {"_id": 0})
    if not report:
        raise HTTPException(status_code=404, detail="Bug report not found")
    
    if report.get("user_id"):
        user = await db.users.find_one({"user_id": report["user_id"]}, {"_id": 0, "email": 1, "name": 1})
        report["user_info"] = user
    
    return report

@admin_router.patch("/bug-reports/{report_id}")
async def update_bug_report(
    report_id: str,
    update: BugReportUpdate,
    admin: dict = Depends(verify_admin)
):
    """Update bug report status."""
    report = await db.bug_reports.find_one({"report_id": report_id})
    if not report:
        raise HTTPException(status_code=404, detail="Bug report not found")
    
    update_data = {
        "status": update.status,
        "updated_at": datetime.now(timezone.utc),
        "updated_by": admin.get("email")
    }
    if update.admin_notes:
        update_data["admin_notes"] = update.admin_notes
    
    await db.bug_reports.update_one(
        {"report_id": report_id},
        {"$set": update_data}
    )
    
    return {"success": True, "new_status": update.status}

# ============== TRANSACTIONS & REFUNDS ==============

@admin_router.get("/transactions")
async def list_transactions(
    skip: int = 0,
    limit: int = 50,
    user_id: Optional[str] = None,
    status: Optional[str] = None,
    admin: dict = Depends(verify_admin)
):
    """List all payment transactions."""
    if "payment_transactions" not in await db.list_collection_names():
        return {"transactions": [], "total": 0, "skip": skip, "limit": limit}
    
    query = {}
    if user_id:
        query["user_id"] = user_id
    if status:
        query["payment_status"] = status
    
    transactions = await db.payment_transactions.find(query, {"_id": 0}).sort("created_at", -1).skip(skip).limit(limit).to_list(limit)
    total = await db.payment_transactions.count_documents(query)
    
    # Batch fetch user info to avoid N+1 queries
    user_ids = list(set(t.get("user_id") for t in transactions if t.get("user_id")))
    if user_ids:
        users = await db.users.find(
            {"user_id": {"$in": user_ids}}, 
            {"_id": 0, "user_id": 1, "email": 1, "name": 1}
        ).to_list(len(user_ids))
        user_map = {u["user_id"]: u for u in users}
        for tx in transactions:
            if tx.get("user_id"):
                tx["user_info"] = user_map.get(tx["user_id"])
    
    return {"transactions": transactions, "total": total, "skip": skip, "limit": limit}

@admin_router.post("/refund")
async def process_refund(request: RefundRequest, admin: dict = Depends(verify_admin)):
    """Process a refund for a transaction."""
    if "payment_transactions" not in await db.list_collection_names():
        raise HTTPException(status_code=404, detail="No transactions found")
    
    transaction = await db.payment_transactions.find_one({"transaction_id": request.transaction_id})
    if not transaction:
        raise HTTPException(status_code=404, detail="Transaction not found")
    
    if transaction.get("refunded"):
        raise HTTPException(status_code=400, detail="Transaction already refunded")
    
    # For now, we'll mark it as refunded in our system
    # In production, you'd call Stripe's refund API here
    await db.payment_transactions.update_one(
        {"transaction_id": request.transaction_id},
        {
            "$set": {
                "refunded": True,
                "refund_reason": request.reason,
                "refunded_at": datetime.now(timezone.utc),
                "refunded_by": admin.get("email")
            }
        }
    )
    
    # Deduct credits if they were already added
    credits_to_deduct = transaction.get("credits_added") or transaction.get("credits", 0)
    if credits_to_deduct and transaction.get("user_id"):
        user = await db.users.find_one({"user_id": transaction["user_id"]})
        if user:
            new_credits = max(0, user.get("credits", 0) - credits_to_deduct)
            await db.users.update_one(
                {"user_id": transaction["user_id"]},
                {"$set": {"credits": new_credits}}
            )
            
            # Log in credit history
            await db.credit_history.insert_one({
                "user_id": transaction["user_id"],
                "type": "refund",
                "amount": -credits_to_deduct,
                "balance_after": new_credits,
                "description": f"Refund: {request.reason or 'Admin refund'}",
                "reference_id": request.transaction_id,
                "reference_type": "refund",
                "created_at": datetime.now(timezone.utc)
            })
    
    return {"success": True, "message": f"Refund processed. {credits_to_deduct} credits deducted from user."}

# ============== EMAIL ROUTES ==============

@admin_router.post("/email/send")
async def send_email(request: EmailRequest, admin: dict = Depends(verify_admin)):
    """Send email to a single recipient."""
    if not config.RESEND_API_KEY or config.RESEND_API_KEY == 'placeholder':
        # Mock email for development
        logger.info(f"[MOCK EMAIL] To: {request.recipient_email}, Subject: {request.subject}")
        return {"success": True, "message": "Email sent (mocked)", "mocked": True}
    
    params = {
        "from": config.SENDER_EMAIL,
        "to": [request.recipient_email],
        "subject": request.subject,
        "html": request.html_content
    }
    
    try:
        email = await asyncio.to_thread(resend.Emails.send, params)
        
        # Log the email
        await db.email_logs.insert_one({
            "log_id": f"email_{datetime.now(timezone.utc).timestamp()}",
            "recipient": request.recipient_email,
            "subject": request.subject,
            "sent_by": admin.get("email"),
            "email_id": email.get("id"),
            "created_at": datetime.now(timezone.utc)
        })
        
        return {"success": True, "email_id": email.get("id")}
    except Exception as e:
        logger.error(f"Failed to send email: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to send email: {str(e)}")

@admin_router.post("/email/bulk")
async def send_bulk_email(request: BulkEmailRequest, admin: dict = Depends(verify_admin)):
    """Send email to multiple recipients."""
    results = {"sent": 0, "failed": 0, "errors": []}
    
    for email_addr in request.recipient_emails:
        if not config.RESEND_API_KEY or config.RESEND_API_KEY == 'placeholder':
            logger.info(f"[MOCK EMAIL] To: {email_addr}, Subject: {request.subject}")
            results["sent"] += 1
            continue
        
        params = {
            "from": config.SENDER_EMAIL,
            "to": [email_addr],
            "subject": request.subject,
            "html": request.html_content
        }
        
        try:
            await asyncio.to_thread(resend.Emails.send, params)
            results["sent"] += 1
        except Exception as e:
            results["failed"] += 1
            results["errors"].append({"email": email_addr, "error": str(e)})
    
    # Log bulk email
    await db.email_logs.insert_one({
        "log_id": f"bulk_{datetime.now(timezone.utc).timestamp()}",
        "type": "bulk",
        "recipient_count": len(request.recipient_emails),
        "subject": request.subject,
        "sent_by": admin.get("email"),
        "results": results,
        "created_at": datetime.now(timezone.utc)
    })
    
    return {"success": True, "results": results, "mocked": not config.RESEND_API_KEY or config.RESEND_API_KEY == 'placeholder'}

@admin_router.post("/email/to-users")
async def send_email_to_users(request: UserSelectionEmailRequest, admin: dict = Depends(verify_admin)):
    """Send email to selected users by user_id."""
    # Get user emails
    users = await db.users.find(
        {"user_id": {"$in": request.user_ids}},
        {"_id": 0, "email": 1}
    ).to_list(len(request.user_ids))
    
    emails = [u["email"] for u in users if u.get("email")]
    
    if not emails:
        raise HTTPException(status_code=400, detail="No valid email addresses found")
    
    # Use bulk email endpoint logic
    bulk_request = BulkEmailRequest(
        recipient_emails=emails,
        subject=request.subject,
        html_content=request.html_content
    )
    
    return await send_bulk_email(bulk_request, admin)

@admin_router.get("/email/logs")
async def get_email_logs(
    skip: int = 0,
    limit: int = 50,
    admin: dict = Depends(verify_admin)
):
    """Get email sending logs."""
    if "email_logs" not in await db.list_collection_names():
        return {"logs": [], "total": 0}
    
    logs = await db.email_logs.find({}, {"_id": 0}).sort("created_at", -1).skip(skip).limit(limit).to_list(limit)
    total = await db.email_logs.count_documents({})
    
    return {"logs": logs, "total": total, "skip": skip, "limit": limit}
