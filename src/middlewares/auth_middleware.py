from functools import wraps

import jwt 
from flask import current_app,jsonify,request,g

def jwt_required(fn):
    @wraps(fn)
    def wrapper(*args,**kwargs):
        auth_header= request.headers.get('Authorization',"")
        if not auth_header.startswith("Bearer"):
            return jsonify({"message":"missing bearer token"}),401
        token = auth_header.split(" ",1)[1].strip()
        try:
            payload = jwt.decode(
                token,
                current_app.config["JWT_SECRET_KEY"],
                algorithms=["HS256"]
            )
            g.user_id = int(payload["sub"])
            g.user_email = payload["email"]
        except jwt.ExpiredSignatureError:
            return jsonify({"message": "token expired"}), 401
        except jwt.InvalidTokenError:
            return jsonify({"message": "invalid token"}), 401
        return fn(*args,**kwargs)
    return wrapper