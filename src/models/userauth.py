from datetime import datetime

from sqlalchemy import Enum
from sqlalchemy.dialects.postgresql import ARRAY

from app import db


class User(db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(255), unique=True, nullable=False, index=True)
    password = db.Column(db.String(255), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    interests = db.Column(ARRAY(db.String(100)), nullable=False, default=list)

    profile = db.relationship("UserProfile", backref="user", uselist=False, cascade="all, delete-orphan")


class UserProfile(db.Model):
    __tablename__ = "user_profiles"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), unique=True, nullable=False)
    risk_level = db.Column(
        Enum("low", "medium", "high", name="risk_level_enum"),
        nullable=False,
    )
    monthly_income = db.Column(db.Numeric(12, 2), nullable=False)
    target_income = db.Column(db.Numeric(12, 2), nullable=False)
