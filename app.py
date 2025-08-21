from classes import db
from flask_wtf.csrf import CSRFProtect
from flask import Flask
from app_config import Config
from flask_cors import CORS
from routes.auth import auth_routes
from routes.homepage import homepage_routes
from routes.recommendations_genre import recommendations_genre_routes
from routes.recommendations_artist import recommendations_artist_routes
from routes.about import about_routes
from routes.related_artists import related_artists_routes
from routes.playlists import playlists_routes
from routes.save_track import save_track_routes
from routes.user_playlists import user_playlists_routes
"""Loads all envs, template folder is for html, static folder is for CSS"""
app = Flask(__name__, template_folder="templates",
            static_folder="static", static_url_path="/")
csrf = CSRFProtect(app)
CORS(app)
app.config.from_object(Config)

db.init_app(app)

# Scope for the users
auth_routes(app)
homepage_routes(app)
recommendations_genre_routes(app)
recommendations_artist_routes(app)
related_artists_routes(app)
about_routes(app)
playlists_routes(app)
save_track_routes(app)
user_playlists_routes(app)

# @app.route('/logged_out')
# def logged_out():
#     return render_template('logged_out.html')

@app.after_request
def add_permissions_policy_header(response):
    response.headers['Permissions-Policy'] = 'encrypted-media=*'
    return response

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True,threaded = True)
