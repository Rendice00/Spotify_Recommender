from flask import request, jsonify
from functions import get_similar_artists_lastfm
from routes.auth import LastFMkey
def related_artists_routes(app):
    @app.route('/related_artists')
    def related_artists():
        artist_name = request.args.get('artist')
        if not artist_name:
            return "Missing artist name", 400
        similar_artists = get_similar_artists_lastfm(artist_name, LastFMkey)
        return jsonify({"original_artist": artist_name, "related_artists": similar_artists})
