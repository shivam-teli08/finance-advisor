from datetime import datetime, timedelta, timezone

import jwt
from flask import current_app, jsonify,request,g
from werkzeug.security import check_password_hash, generate_password_hash

from app import db
from src.models.userauth import User, UserProfile


class UserController:
    def _create_token(self, user):
        now = datetime.now(timezone.utc)
        exp = now + timedelta(minutes=current_app.config["JWT_EXPIRES_MINUTES"])
        payload = {
            "sub": str(user.id),
            "email": user.email,
            "iat": int(now.timestamp()),
            "exp": int(exp.timestamp()),
        }
        return jwt.encode(payload, current_app.config["JWT_SECRET_KEY"], algorithm="HS256")

    def signup(self):
        data = request.get_json(silent=True) or {}
        name = (data.get("name") or "").strip()
        email = (data.get("email") or "").strip().lower()
        password = data.get("password") or ""
        risk_level = (data.get("risk_level") or "").strip().lower()
        monthly_income = data.get("monthly_income")
        target_income = data.get("target_income")
        interests = data.get("interests") or []

        if not all([name, email, password, risk_level, monthly_income, target_income]):
            return jsonify({"message": "required fields missing"}), 400

        if risk_level not in {"low", "medium", "high"}:
            return jsonify({"message": "risk_level must be low, medium, high"}), 400

        if not isinstance(interests, list) or not interests:
            return jsonify({"message": "interests must be non-empty array"}), 400

        normalized_interests = sorted({str(i).strip().lower() for i in interests if str(i).strip()})
        if not normalized_interests:
            return jsonify({"message": "interests must contain valid values"}), 400

        try:
            monthly_income = float(monthly_income)
            target_income = float(target_income)
        except (TypeError, ValueError):
            return jsonify({"message": "monthly_income and target_income must be numbers"}), 400

        if User.query.filter_by(email=email).first():
            return jsonify({"message": "email already registered"}), 409

        user = User(
            name=name,
            email=email,
            password=generate_password_hash(password),
            interests=normalized_interests,
        )
        db.session.add(user)
        db.session.flush()

        db.session.add(
            UserProfile(
                user_id=user.id,
                risk_level=risk_level,
                monthly_income=monthly_income,
                target_income=target_income,
            )
        )

        db.session.commit()

        token = self._create_token(user)
        return jsonify({"message": "signup successful", "token": token}), 201

    def login(self):
        data = request.get_json(silent=True) or {}
        email = (data.get("email") or "").strip().lower()
        password = data.get("password") or ""

        if not email or not password:
            return jsonify({"message": "email and password required"}), 400

        user = User.query.filter_by(email=email).first()
        if not user or not check_password_hash(user.password, password):
            return jsonify({"message": "invalid email or password"}), 401

        token = self._create_token(user)
        return jsonify({"message": "login successful", "token": token}), 200
