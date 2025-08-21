from flask import request, jsonify, session
from routes.auth import get_spotify_client

def save_track_routes(app):
    @app.route('/save_track', methods=['POST'])
    def save_track():
        if not session.get('user_name'):
            return jsonify({"error": "Not logged in"}), 401

        sp = get_spotify_client()
        if not sp:
            return jsonify({"error": "Spotify client not available"}), 500

        data = request.get_json()
        track_id = data.get("track_id")
        playlist_id = data.get("playlist_id")  # nowy parametr

        if not track_id:
            return jsonify({"error": "No track_id provided"}), 400

        try:
            if playlist_id:
                # Pobieramy wszystkie tracki z playlisty (limit 100 na raz)
                results = sp.playlist_items(playlist_id, limit=100)
                track_ids_in_playlist = [item["track"]["id"] for item in results["items"] if item.get("track")]

                if track_id in track_ids_in_playlist:
                    sp.playlist_remove_all_occurrences_of_items(playlist_id, [track_id])
                    return jsonify({"message": "Removed from playlist", "saved": False}), 200
                else:
                    sp.playlist_add_items(playlist_id, [track_id])
                    return jsonify({"message": "Added to playlist!", "saved": True}), 200
            else:
                # Sprawdzenie, czy track jest już w bibliotece
                results = sp.current_user_saved_tracks_contains([track_id])
                already_saved = results[0]

                if already_saved:
                    sp.current_user_saved_tracks_delete([track_id])
                    return jsonify({"message": "Removed from your library", "saved": False}), 200
                else:
                    sp.current_user_saved_tracks_add([track_id])
                    return jsonify({"message": "Saved to your library!", "saved": True}), 200

        except Exception as e:
            import traceback
            traceback.print_exc()
            return jsonify({"error": str(e)}), 500

