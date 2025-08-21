from flask import redirect, session, url_for, request
import spotipy
from spotipy.oauth2 import SpotifyOAuth
from classes import db, Profile, Token
import time
import os
from dotenv import load_dotenv
# current file directory
current_dir = os.path.abspath(os.path.dirname(__file__))
basedir = os.path.abspath(os.path.join(current_dir, ".."))
load_dotenv(os.path.join(basedir, "env_var.env"))
LastFMkey = os.getenv("LastFMkey")
CLIENT_ID = os.getenv("ClientID")
CLIENT_SECRET = os.getenv("ClientSecret")
REDIRECT_URI = 'http://localhost:5000/callback'

# Scope for the users
SCOPE = "user-library-read user-library-modify user-read-private playlist-read-private playlist-modify-private playlist-modify-public user-read-recently-played user-top-read"

sp_oauth = SpotifyOAuth(
    CLIENT_ID, CLIENT_SECRET, REDIRECT_URI, scope = SCOPE,show_dialog=True)
def auth_routes(app):
    @app.route('/')
    def home():
        if not session.get('token_info'):
            return redirect(url_for('login'))
        return redirect(url_for('homepage'))

    @app.route('/login')
    def login():
        auth_url = sp_oauth.get_authorize_url()
        return redirect(auth_url)

    @app.route('/callback')
    def callback():
        token_info = sp_oauth.get_access_token(request.args['code'], check_cache=False)
        access_token = token_info['access_token']
        refresh_token = token_info['refresh_token']
        expires_in = time.time() + token_info['expires_in']
        session['token_info'] = token_info  # Store token in session
        sp = spotipy.Spotify(auth=access_token)

        try:
            name = sp.current_user()  # Get current user data
        except Exception as e:
            return redirect(url_for('login'))

        user_name = name['display_name']
        session['user_name'] = user_name  # Store username in session
        # Check if it's a new user
        profile = Profile.query.filter_by(user_name=user_name).first()
        if not profile:
            profile = Profile(user_name=user_name)
            db.session.add(profile)
            db.session.commit()

        # Check if token exists
        existing_token = Token.query.filter_by(user_id=profile.id).first()
        if existing_token:
            existing_token.access_token = access_token
            existing_token.refresh_token = refresh_token
            existing_token.expires_in = int(expires_in)
        else:
            new_token = Token(
                access_token=access_token, 
                refresh_token=refresh_token, 
                expires_in=int(expires_in), 
                user_id=profile.id
            )
            db.session.add(new_token)

        db.session.commit()
        return redirect(url_for('homepage'))

    @app.route('/logout')
    def logout():
        session.clear()
        session.pop('token_info', None)
        return redirect(url_for('login'))

def get_spotify_client():
    user_name = session.get('user_name')  # Get session key
    if not user_name:
        return None

    # Fetch profile from the database
    profile = Profile.query.filter_by(user_name=user_name).first()
    if not profile:
        return None

    # Fetch the token associated with the profile
    token_entry = Token.query.filter_by(user_id=profile.id).first()
    if not token_entry:
        return None

    # Token expiration handler
    if time.time() > token_entry.expires_in:
        try:
            token_info = sp_oauth.refresh_access_token(token_entry.refresh_token)
            access_token = token_info['access_token']
            token_entry.access_token = access_token
            token_entry.expires_in = time.time() + token_info['expires_in']
            db.session.commit()
        except Exception as e:
            return None
    else:
        access_token = token_entry.access_token
    return spotipy.Spotify(auth=access_token)


