from flask import request, redirect, url_for, jsonify, render_template, session
from routes.auth import get_spotify_client
from collections import Counter
from classes import db, Profile, RecommendationCache
from functions import is_single_artist_playlist
import spotipy
import traceback
from datetime import datetime
def recommendations_genre_routes(app):
    @app.route('/recommendations_genre_search')
    def recommendations_genre_search():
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

                artist_ids = list(set(i.artist_id for i in user_tracks))
                all_genres = []
                for i in range(0,len(artist_ids),50):
                    batch_ids = artist_ids[i:i+50]
                    try:
                        artists_details = sp.artists(batch_ids)
                        if artists_details and 'artists' in artists_details:
                            for artist_detail in artists_details['artists']:
                                 # Ensure artist_detail is not None and has genres
                                if artist_detail and 'genres' in artist_detail:
                                    all_genres.extend(artist_detail['genres'])
                    except Exception as e:
                        print(f"Could not get details for artist {batch_ids}: {e}")
                if not all_genres:
                    return "Could not determine preferred genres."
                genre_counts = Counter(all_genres)
                seed_genres = [genre for genre, count in genre_counts.most_common(3)]
                if not seed_genres:
                    return "No common genres found to seed recommendations."
                recommended_tracks = []
                processed_track_ids = set()
                search_offset = user.search_offset
                playlist_offset = user.playlist_offset
                if user.search_offset is None:
                    user.search_offset = 0
                if user.playlist_offset is None:
                    user.playlist_offset = 0
                db.session.commit()
                search_query = f'genre:"{seed_genres[0]}"'
                search_results = sp.search(q=search_query, type="playlist", limit=1,
                                       market=market,offset=search_offset)
                if not search_results or search_results['playlists']['items'] is None:
                    user.search_offset += 1
                    user.playlist_offset = 0
                    db.session.commit()
                    return recommendations_genre_search()
                else:
                    playlist_id = search_results['playlists']['items'][0]['id']
                    playlist_tracks = sp.playlist_tracks(playlist_id, limit=50, offset=playlist_offset)
                    if is_single_artist_playlist(playlist_tracks):
                        user.search_offset += 1
                        user.playlist_offset = 0
                        db.session.commit()
                        return recommendations_genre_search()
                    else:
                        print("Playlist has multiple artists. Good for recommendations!")

                    tracks = playlist_tracks['items'][:8]
                    total_tracks_in_playlist = playlist_tracks['total']
                    track_ids = []
                    for item in tracks:
                        track = item['track']
                        if not track or not track.get("id"):
                            continue
                        track_ids.append(track['id'])

                    saved = [False] * len(track_ids)
                    if track_ids:
                        saved = sp.current_user_saved_tracks_contains(track_ids)

                    for i, item in enumerate(tracks):
                        track = item['track']
                        if not track:
                            continue
                        image_url = track['album']['images'][0]['url'] if track['album']['images'] else None

                        recommended_tracks.append([
                            f"{track['artists'][0]['name']} - {track['name']}",
                            track['external_urls']['spotify'],
                            track['id'],
                            image_url,
                            saved[i]
                        ])

                        processed_track_ids.add(track['id'])
                user.playlist_offset += 8
                if user.playlist_offset + 8 > total_tracks_in_playlist:
                    user.search_offset += 1
                    user.playlist_offset = 0

                # Save to cache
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
                print(f"Spotify API Error: {e}")
                return "Error fetching recommendations from Spotify."
        except Exception as e:
            traceback.print_exc()
            session.pop('token_info', None)
            return redirect(url_for('login'))
