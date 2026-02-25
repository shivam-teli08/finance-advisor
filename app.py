import os

from dotenv import load_dotenv
from flask import Flask
from flask_sqlalchemy import SQLAlchemy

load_dotenv()

db = SQLAlchemy()
app = Flask(__name__)

app.config["SQLALCHEMY_DATABASE_URI"] = os.getenv("SQLALCHEMY_DATABASE_URI")
if not app.config["SQLALCHEMY_DATABASE_URI"]:
    raise RuntimeError("SQLALCHEMY_DATABASE_URI is not set")

app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.config["JWT_SECRET_KEY"] = os.getenv("JWT_SECRET_KEY", "dev-secret")
app.config["JWT_EXPIRES_MINUTES"] = int(os.getenv("JWT_EXPIRES_MINUTES", "60"))

db.init_app(app)

# API routes
from src.models.userauth import User, UserProfile
from src.routes.users import users_bp

app.register_blueprint(users_bp, url_prefix="/api/users")

with app.app_context():
    db.create_all()
