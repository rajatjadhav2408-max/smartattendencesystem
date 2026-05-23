import jwt
import datetime
import os
from flask_bcrypt import Bcrypt
from functools import wraps
from flask import request, jsonify

bcrypt = Bcrypt()

# FIX #3: Crash on startup if SECRET_KEY is not set — never fall back to a weak default
SECRET_KEY = os.environ.get('SECRET_KEY')
if not SECRET_KEY:
    raise RuntimeError(
        "SECRET_KEY environment variable is not set! "
        "Set it with: export SECRET_KEY='your-strong-random-key'"
    )

def encode_auth_token(user_id):
    try:
        now = datetime.datetime.now(datetime.timezone.utc)
        payload = {
            'exp': now + datetime.timedelta(days=1),
            'iat': now,
            'sub': user_id
        }
        return jwt.encode(payload, SECRET_KEY, algorithm='HS256')
    except Exception as e:
        return str(e)

def token_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        token = None
        if 'Authorization' in request.headers:
            auth_header = request.headers['Authorization']
            if auth_header.startswith("Bearer "):
                token = auth_header.split(" ")[1]

        if not token:
            return jsonify({'message': 'Token is missing!'}), 401

        try:
            data = jwt.decode(token, SECRET_KEY, algorithms=['HS256'],
                              options={"require": ["exp", "iat", "sub"]})
            current_user_id = data['sub']
        except jwt.ExpiredSignatureError:
            return jsonify({'message': 'Token is expired!'}), 401
        except jwt.InvalidTokenError as e:
            return jsonify({'message': f'Token is invalid: {str(e)}'}), 401
        except Exception:
            return jsonify({'message': 'Token error!'}), 401

        return f(current_user_id, *args, **kwargs)

    return decorated
