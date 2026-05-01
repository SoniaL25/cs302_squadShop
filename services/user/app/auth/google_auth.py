import os
from fastapi import APIRouter, Depends
from fastapi.responses import RedirectResponse
from google_auth_oauthlib.flow import Flow
from google.oauth2 import id_token
from google.auth.transport import requests as google_requests
from sqlalchemy.orm import Session
from app.db import get_db
from app.models import User
from dotenv import load_dotenv
from jose import JWTError, jwt
from datetime import datetime, timedelta
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
import urllib.parse

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")  # tokenUrl is required

load_dotenv()

router = APIRouter(tags=["GoogleAuth"])

# For local development to allow http:// instead of https://
os.environ["OAUTHLIB_INSECURE_TRANSPORT"] = "1"

# Initialize OAuth2 flow with scopes matching Google's response
flow = Flow.from_client_config(
    {
        "web": {
            "client_id": os.getenv("GOOGLE_CLIENT_ID"),
            "client_secret": os.getenv("GOOGLE_CLIENT_SECRET"),
            "redirect_uris": [os.getenv("GOOGLE_REDIRECT_URI")],
            "auth_uri": "https://accounts.google.com/o/oauth2/auth",
            "token_uri": "https://oauth2.googleapis.com/token",
        }
    },
    scopes=[
        "https://www.googleapis.com/auth/userinfo.email",
        "https://www.googleapis.com/auth/userinfo.profile",
        "openid",
    ],
)


@router.get("/google/login")
def login():
    # Set the redirect URI for this session
    flow.redirect_uri = os.getenv("GOOGLE_REDIRECT_URI")

    # Generate authorization URL
    auth_url, _ = flow.authorization_url(
        prompt="consent", access_type="offline", include_granted_scopes="true"
    )
    return RedirectResponse(url=auth_url)


@router.get("/google/callback")
def callback(code: str, db: Session = Depends(get_db)):
    # Set redirect URI again to complete the flow
    flow.redirect_uri = os.getenv("GOOGLE_REDIRECT_URI")

    # Exchange authorization code for tokens
    flow.fetch_token(
        code=code,
        client_id=os.getenv("GOOGLE_CLIENT_ID"),  # Needed to avoid scope mismatch
    )

    credentials = flow.credentials
    id_info = id_token.verify_oauth2_token(
        credentials._id_token, google_requests.Request(), os.getenv("GOOGLE_CLIENT_ID")
    )

    google_id = id_info.get("sub")
    email = id_info.get("email")
    name = id_info.get("name")
    picture = id_info.get("picture")

    # Check if user already exists by either google_id or email
    user = (
        db.query(User)
        .filter((User.google_id == google_id) | (User.email == email))
        .first()
    )

    if user:
        # Optionally update name/picture if changed
        user.name = name
        user.picture = picture
        user.google_id = google_id
    else:
        # Create new user if not found
        user = User(google_id=google_id, email=email, name=name, picture=picture)
        db.add(user)

    try:
        db.commit()
        db.refresh(user)
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Database error: {e}")

    # Issue JWT token
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": email},  # "sub" = subject = user identifier
        expires_delta=access_token_expires,
    )

    # frontend_url = "http://localhost:3000/auth/callback"
    frontend_url = "http://squadshop-frontend.s3-website-ap-southeast-1.amazonaws.com/auth/callback"
    query = urllib.parse.urlencode(
        {
            "token": access_token,
            "email": email,
            "name": name,
            "picture": picture,
            "google_id": google_id,  # <-- include this
            "id": user.id,  # <-- include your DB user.id
        }
    )
    redirect_url = f"{frontend_url}?{query}"
    return RedirectResponse(url=redirect_url)

    # uncomment this if you want to test locally
    # return {"access_token": access_token, "token_type": "bearer"}
    # return {
    #     "access_token": access_token,
    #     "token_type": "bearer",
    #     "user": {
    #         "email": email,
    #         "name": name,
    #         "picture": picture
    #     }
    # }


# Secret key — keep this safe in production (.env recommended)
SECRET_KEY = os.getenv("SECRET_KEY")  # use os.getenv("SECRET_KEY") in real projects
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60


def create_access_token(data: dict, expires_delta: timedelta = None):
    to_encode = data.copy()

    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)

    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt


def get_current_user(token: str = Depends(oauth2_scheme)):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        email = payload.get("sub")
        if email is None:
            raise HTTPException(status_code=401, detail="Invalid token")
        return email
    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid token")


@router.get("/me")
def get_me(current_user: str = Depends(get_current_user)):
    return {"email": current_user}
