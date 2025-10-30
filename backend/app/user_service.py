from datetime import datetime, timedelta
from typing import Optional
import secrets
from app.database import get_database
from app.models import UserInDB, NotificationPreferences, User
from bson import ObjectId


class UserService:
    """Service for managing users in MongoDB"""
    
    @staticmethod
    async def create_or_update_user(github_user: dict) -> UserInDB:
        """Create or update user from GitHub data"""
        db = get_database()
        
        # Check if user exists
        existing_user = await db.users.find_one({"github_id": str(github_user["id"])})
        
        now = datetime.utcnow()
        
        if existing_user:
            # Update existing user
            update_data = {
                "username": github_user["login"],
                "avatar_url": github_user["avatar_url"],
                "bio": github_user.get("bio"),
                "location": github_user.get("location"),
                "updated_at": now
            }
            
            # Only update email if provided and not already verified
            if github_user.get("email") and not existing_user.get("email_verified"):
                update_data["email"] = github_user["email"]
            
            await db.users.update_one(
                {"github_id": str(github_user["id"])},
                {"$set": update_data}
            )
            
            # Fetch updated user
            user_data = await db.users.find_one({"github_id": str(github_user["id"])})
        else:
            # Create new user
            user_data = {
                "github_id": str(github_user["id"]),
                "username": github_user["login"],
                "email": github_user.get("email"),
                "avatar_url": github_user["avatar_url"],
                "bio": github_user.get("bio"),
                "location": github_user.get("location"),
                "joined_date": github_user["created_at"],
                "email_verified": False,
                "notifications": NotificationPreferences().model_dump(),
                "created_at": now,
                "updated_at": now
            }
            
            result = await db.users.insert_one(user_data)
            user_data["_id"] = result.inserted_id
        
        return UserInDB(**user_data)
    
    @staticmethod
    async def get_user_by_github_id(github_id: str) -> Optional[UserInDB]:
        """Get user by GitHub ID"""
        db = get_database()
        user_data = await db.users.find_one({"github_id": github_id})
        return UserInDB(**user_data) if user_data else None
    
    @staticmethod
    async def get_user_by_id(user_id: str) -> Optional[UserInDB]:
        """Get user by MongoDB ID"""
        db = get_database()
        user_data = await db.users.find_one({"_id": ObjectId(user_id)})
        return UserInDB(**user_data) if user_data else None
    
    @staticmethod
    async def update_user_email(github_id: str, email: str) -> Optional[UserInDB]:
        """Update user email"""
        db = get_database()
        
        await db.users.update_one(
            {"github_id": github_id},
            {
                "$set": {
                    "email": email,
                    "email_verified": False,  # Reset verification on email change
                    "updated_at": datetime.utcnow()
                }
            }
        )
        
        return await UserService.get_user_by_github_id(github_id)
    
    @staticmethod
    async def update_user_profile(github_id: str, username: Optional[str] = None, email: Optional[str] = None) -> Optional[UserInDB]:
        """Update user profile (username and/or email)"""
        db = get_database()
        
        update_data = {"updated_at": datetime.utcnow()}
        
        if username:
            update_data["username"] = username
        
        if email:
            update_data["email"] = email
            update_data["email_verified"] = False  # Reset verification on email change
        
        await db.users.update_one(
            {"github_id": github_id},
            {"$set": update_data}
        )
        
        return await UserService.get_user_by_github_id(github_id)
    
    @staticmethod
    async def update_notification_preferences(github_id: str, preferences: NotificationPreferences) -> Optional[UserInDB]:
        """Update user notification preferences"""
        db = get_database()
        
        await db.users.update_one(
            {"github_id": github_id},
            {
                "$set": {
                    "notifications": preferences.model_dump(),
                    "updated_at": datetime.utcnow()
                }
            }
        )
        
        return await UserService.get_user_by_github_id(github_id)
    
    @staticmethod
    async def verify_user_email(github_id: str) -> Optional[UserInDB]:
        """Mark user email as verified"""
        db = get_database()
        
        await db.users.update_one(
            {"github_id": github_id},
            {
                "$set": {
                    "email_verified": True,
                    "updated_at": datetime.utcnow()
                }
            }
        )
        
        return await UserService.get_user_by_github_id(github_id)
    
    @staticmethod
    async def create_email_confirmation_token(github_id: str) -> str:
        """Create email confirmation token"""
        db = get_database()
        
        # Generate secure token
        token = secrets.token_urlsafe(32)
        
        # Delete any existing tokens for this user
        await db.email_confirmations.delete_many({"github_id": github_id})
        
        # Create new confirmation record
        confirmation_data = {
            "token": token,
            "github_id": github_id,
            "created_at": datetime.utcnow(),
            "expires_at": datetime.utcnow() + timedelta(hours=24)
        }
        
        await db.email_confirmations.insert_one(confirmation_data)
        
        return token
    
    @staticmethod
    async def verify_email_token(token: str) -> Optional[str]:
        """Verify email confirmation token and return github_id"""
        db = get_database()
        
        confirmation = await db.email_confirmations.find_one({
            "token": token,
            "expires_at": {"$gt": datetime.utcnow()}
        })
        
        if confirmation:
            # Delete the used token
            await db.email_confirmations.delete_one({"token": token})
            return confirmation["github_id"]
        
        return None
    
    @staticmethod
    async def get_users_with_notification_enabled(notification_type: str) -> list[UserInDB]:
        """Get all users with specific notification enabled"""
        db = get_database()
        
        query = {
            "email_verified": True,
            f"notifications.{notification_type}": True
        }
        
        users = []
        async for user_data in db.users.find(query):
            users.append(UserInDB(**user_data))
        
        return users
