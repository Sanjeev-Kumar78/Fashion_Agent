"""
Utility functions and helpers for the backend
"""
from datetime import datetime
from typing import Optional
import hashlib


def generate_hash(text: str) -> str:
    """Generate SHA256 hash of text"""
    return hashlib.sha256(text.encode()).hexdigest()


def format_date(date: Optional[datetime]) -> Optional[str]:
    """Format datetime to ISO string"""
    if date:
        return date.isoformat()
    return None


def validate_image_type(filename: str) -> bool:
    """Validate if file is an image"""
    allowed_extensions = {'.jpg', '.jpeg', '.png', '.webp', '.heic'}
    return any(filename.lower().endswith(ext) for ext in allowed_extensions)


def calculate_percentage(value: float, min_val: float = 0.0, max_val: float = 1.0) -> int:
    """Convert float score to percentage"""
    normalized = (value - min_val) / (max_val - min_val)
    return int(normalized * 100)
