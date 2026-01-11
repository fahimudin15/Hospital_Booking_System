from functools import wraps

from flask import abort
from flask_jwt_extended import (
    verify_jwt_in_request,
    get_jwt,
)


def role_required(*roles):
    def decorator(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            verify_jwt_in_request()
            claims = get_jwt()
            role = claims.get("role")
            if role not in roles:
                abort(403, description="Insufficient permissions")
            return fn(*args, **kwargs)

        return wrapper

    return decorator


def current_user_info():
    verify_jwt_in_request()
    claims = get_jwt()
    return {
        "user_id": claims.get("sub"),
        "role": claims.get("role"),
    }
