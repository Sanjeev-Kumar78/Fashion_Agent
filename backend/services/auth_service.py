"""
Authentication Service for CAFE Backend
Handles user registration, login, and JWT token management
"""
from datetime import datetime, timedelta
from typing import Optional
import jwt
import bcrypt
from bson import ObjectId

from config import config
from database import db_instance


class AuthService:
    """Service for handling user authentication"""

    def __init__(self):
        self.db = db_instance.db
        self.users_collection = self.db.users
        self.secret_key = config.JWT_SECRET_KEY
        self.algorithm = "HS256"
        self.access_token_expire_minutes = 60 * 24 * 7  # 7 days

    def _hash_password(self, password: str) -> str:
        """Hash a password using bcrypt"""
        salt = bcrypt.gensalt()
        hashed = bcrypt.hashpw(password.encode('utf-8'), salt)
        return hashed.decode('utf-8')

    def _verify_password(self, password: str, hashed: str) -> bool:
        """Verify a password against its hash"""
        return bcrypt.checkpw(password.encode('utf-8'), hashed.encode('utf-8'))

    def _create_access_token(self, data: dict, expires_delta: Optional[timedelta] = None) -> str:
        """Create a JWT access token"""
        to_encode = data.copy()
        if expires_delta:
            expire = datetime.utcnow() + expires_delta
        else:
            expire = datetime.utcnow() + timedelta(minutes=self.access_token_expire_minutes)

        to_encode.update({"exp": expire})
        encoded_jwt = jwt.encode(
            to_encode, self.secret_key, algorithm=self.algorithm)
        return encoded_jwt

    def verify_token(self, token: str) -> Optional[dict]:
        """Verify and decode a JWT token"""
        try:
            payload = jwt.decode(token, self.secret_key,
                                 algorithms=[self.algorithm])
            return payload
        except jwt.ExpiredSignatureError:
            return None
        except jwt.InvalidTokenError:
            return None

    def register_user(self, email: str, password: str, name: str) -> dict:
        """Register a new user"""
        # Check if user already exists
        existing_user = self.users_collection.find_one({"email": email})
        if existing_user:
            raise ValueError("User with this email already exists")

        # Hash password
        hashed_password = self._hash_password(password)

        # Create user document
        user_doc = {
            "email": email,
            "name": name,
            "password": hashed_password,
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow(),
        }

        # Insert into database
        result = self.users_collection.insert_one(user_doc)
        user_id = str(result.inserted_id)

        # Create access token
        access_token = self._create_access_token(
            data={"sub": user_id, "email": email, "name": name}
        )

        return {
            "user": {
                "id": user_id,
                "email": email,
                "name": name,
            },
            "access_token": access_token,
            "token_type": "bearer"
        }

    def login_user(self, email: str, password: str) -> dict:
        """Login a user and return JWT token"""
        # Find user by email
        user = self.users_collection.find_one({"email": email})
        if not user:
            raise ValueError("Invalid email or password")

        # Verify password
        if not self._verify_password(password, user["password"]):
            raise ValueError("Invalid email or password")

        user_id = str(user["_id"])

        # Create access token
        access_token = self._create_access_token(
            data={"sub": user_id, "email": user["email"], "name": user["name"]}
        )

        # Update last login
        self.users_collection.update_one(
            {"_id": user["_id"]},
            {"$set": {"last_login": datetime.utcnow()}}
        )

        return {
            "user": {
                "id": user_id,
                "email": user["email"],
                "name": user["name"],
            },
            "access_token": access_token,
            "token_type": "bearer"
        }

    def get_current_user(self, token: str) -> Optional[dict]:
        """Get current user from token"""
        payload = self.verify_token(token)
        if not payload:
            return None

        user_id = payload.get("sub")
        if not user_id:
            return None

        try:
            user = self.users_collection.find_one({"_id": ObjectId(user_id)})
            if not user:
                return None

            return {
                "id": str(user["_id"]),
                "email": user["email"],
                "name": user["name"],
            }
        except Exception:
            return None

    def update_user(self, user_id: str, updates: dict) -> bool:
        """Update user information"""
        allowed_updates = {}

        if "name" in updates:
            allowed_updates["name"] = updates["name"]
        if "password" in updates:
            allowed_updates["password"] = self._hash_password(
                updates["password"])

        if not allowed_updates:
            return False

        allowed_updates["updated_at"] = datetime.utcnow()

        result = self.users_collection.update_one(
            {"_id": ObjectId(user_id)},
            {"$set": allowed_updates}
        )

        return result.modified_count > 0


# Global instance
auth_service = AuthService()
