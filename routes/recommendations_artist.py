from flask import request, redirect, url_for, jsonify, render_template, session
from routes.auth import get_spotify_client
from collections import Counter
from classes import db, Profile, RecommendationCache
from functions import get_similar_artists_lastfm
import spotipy
import traceback
from datetime import datetime, timedelta
from routes.auth import LastFMkey
artist_search_states = {}
def recommendations_artist_routes(app):
    @app.route('/recommendations_artist_search')
    def recommendations_artist_search():
        max_retries = 5
        retries = int(request.args.get("retries", 0))
        if retries >= max_retries:
            return "Too many retires. Try again later"
        try:
            force_refresh = request.args.get("force_refresh", "false").lower() == "true"
            sp = get_spotify_client()
            if not sp:
                return redirect(url_for('login'))
            user_info = sp.current_user()
            name = user_info['display_name']
            market = user_info.get('country', 'US') 
            user = Profile.query.filter_by(user_name=user_info['display_name']).first()
            cache_entry = RecommendationCache.query.filter_by(user_id=user.id).first()

            if not force_refresh and cache_entry and cache_entry.cached_at > datetime.utcnow() - timedelta(hours=12):
                recommended_tracks = cache_entry.recommendations
            else:
                user_tracks = user.tracks
                if not user_tracks:
                    return "Could not get top artists. Listen to more music!"
            artist_query = request.args.get("artist", None)
            if artist_query:
                # Get current state for this artist
                state = artist_search_states.get(artist_query, {"artist_index": 0, "search_offset": 0})
                artist_index = state["artist_index"]
                track_offset = state["search_offset"]

                # Get related artists
                related_artists = get_similar_artists_lastfm(artist_query, LastFMkey, limit=10)
                if not related_artists:
                    related_artists = [artist_query]  # Fallback
                # Select related artist based on index
                selected_artist = related_artists[artist_index % len(related_artists)]

                # Perform the search for tracks
                search_query = f'artist:"{selected_artist}"'
                search_results = sp.search(q=search_query, type="track", limit=8,
                                           market=market, offset=track_offset)
                # Process tracks
                recommended_tracks = []
                track_ids = [item['id'] for item in search_results['tracks']['items']]
                saved = sp.current_user_saved_tracks_contains(track_ids)
                for i,item in enumerate(search_results['tracks']['items']):
                    if not item or not item.get('name'):
                        continue
                    track = item
                    image_url = track['album']['images'][0]['url'] if track['album']['images'] else None
                    recommended_tracks.append([
                        f"{track['artists'][0]['name']} - {track['name']}",
                        track['external_urls']['spotify'],
                        track['id'],
                        image_url,
                        saved[i]
                    ])

                # Update state for next time
                state["artist_index"] = (artist_index + 1) % len(related_artists)
                state["search_offset"] = (track_offset + 8) % 80  # Cap at 80, wrap around
                artist_search_states[artist_query] = state
                if cache_entry:
                    cache_entry.recommendations = recommended_tracks
                    cache_entry.cached_at = datetime.utcnow()
                else:
                    cache_entry = RecommendationCache(
                        user_id=user.id,
                        cached_at=datetime.utcnow(),
                        recommendations=recommended_tracks
                    )
                    db.session.add(cache_entry)
                db.session.commit()

            # Serve the response
            if request.headers.get('Content-Type') == 'application/json':
                return jsonify({'tracks': recommended_tracks, 'name': name})
            else:
                return render_template('recommendations.html', tracks=recommended_tracks, name=name)

        except spotipy.exceptions.SpotifyException as e:
            if e.http_status == 401:
                session.pop('token_info', None)
                return redirect(url_for('login'))
            else:
                return "Error fetching recommendations from Spotify."
        except Exception as e:
            traceback.print_exc()
            session.pop('token_info', None)
            return redirect(url_for('login'))


