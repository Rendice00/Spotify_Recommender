from routes.auth import get_spotify_client
from flask import jsonify, request

def user_playlists_routes(app):
    @app.route('/user_playlists', methods=['GET'])
    def user_playlists():
        sp = get_spotify_client()
        if not sp:
            return jsonify({"error": "Spotify client not available"}), 500

        track_id = request.args.get("track_id")  # opcjonalny parametr do sprawdzenia
        playlists = sp.current_user_playlists(limit=50)

        items = []
        for p in playlists["items"]:
            playlist_info = {"id": p["id"], "name": p["name"], "contains_track": False}

            # jeśli podano track_id, sprawdzamy czy znajduje się w tej playliście
            if track_id:
                # pobieramy wszystkie utwory z playlisty (paginacja, limit 100 na zapytanie)
                results = sp.playlist_items(p["id"], limit=100)
                playlist_tracks = results["items"]

                # w prosty sposób sprawdzamy czy track_id jest w playlistach
                if any(item["track"]["id"] == track_id for item in playlist_tracks if item["track"]):
                    playlist_info["contains_track"] = True
            items.append(playlist_info)
        return jsonify({"playlists": items})
