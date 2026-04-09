# auth.py
import logging
import os
import time

import jwt
from dotenv import load_dotenv
from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from repositories import repo

load_dotenv()

logger = logging.getLogger(__name__)

SECRET_KEY = os.environ["SECRET_KEY"]
ALGORITHM = "HS256"
TOKEN_EXP_SECONDS = int(os.environ["TOKEN_EXP_SECONDS"])

security = HTTPBearer()


def create_token(user):
    payload = {
        "sub": str(user["id"]),
        "username": user["username"],
        "exp": int(time.time()) + TOKEN_EXP_SECONDS,
    }
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)


def verify_token(credentials: HTTPAuthorizationCredentials = Depends(security)):
    try:
        payload = jwt.decode(
            credentials.credentials, SECRET_KEY, algorithms=[ALGORITHM]
        )

        user_id = payload.get("sub")
        if not user_id:
            logger.warning("Token verification failed: 'sub' missing from payload")
            raise HTTPException(401, "Invalid token")

        user = repo.get_user_by_id(str(user_id))
        if not user:
            logger.warning(
                f"Token verification failed: User ID {user_id}"
                "not found in repository"
            )
            raise HTTPException(401, "User not found")

        return user

    except jwt.ExpiredSignatureError as err:
        logger.warning("Token verification failed: Token expired")
        raise HTTPException(401, "Token expired") from err
    except jwt.InvalidTokenError as err:
        logger.warning(f"Token verification failed: Invalid token - {str(err)}")
        raise HTTPException(401, "Invalid token") from err
