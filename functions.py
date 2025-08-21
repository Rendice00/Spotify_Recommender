from classes import Track
from datetime import datetime
from collections import Counter
import requests

def get_recently_played(tracks:dict):
    recently_played = {}
    track_ids = []
    for i in range(0,len(tracks['items'])):
        if 'items' in tracks and tracks['items']:
            track_name = tracks['items'][i]['track']['name']
            artist_name = tracks['items'][i]['track']['artists'][0]['name']
            track_id = tracks['items'][i]['track']['id']
            recently_played.update({artist_name:track_name})
            track_ids.append(track_id)
    return recently_played


def get_Track_obj(user_id,tracks:dict):
    track_list = []
    id = user_id
    for i in range(0,len(tracks['items'])):
        if 'items' in tracks and tracks['items']:
            track_name = tracks['items'][i]['track']['name']
            artist_name = tracks['items'][i]['track']['artists'][0]['name']
            track_id = tracks['items'][i]['track']['id']
            artist_id = tracks['items'][i]['track']['artists'][0]['id']
            track_played_date = datetime.fromisoformat(tracks['items'][i]['played_at'])
            naive_datetime = track_played_date.replace(tzinfo=None)
            track = Track(user_id = id,track_id = track_id,artist_id = artist_id,track_played_date = naive_datetime, track_name = f"{artist_name} - {track_name}")
            track_list.append(track)
    return track_list

def is_single_artist_playlist(playlist_tracks, threshold=0.70):
    if not playlist_tracks or 'items' not in playlist_tracks:
        return False

    main_artists = []

    for item in playlist_tracks['items']:
        track = item.get('track')
        if not track or not track.get('artists'):
            continue

        # Only take the first artist (the main one)
        main_artist = track['artists'][0]['id']
        main_artists.append(main_artist)

    if not main_artists:
        return False

    artist_counts = Counter(main_artists)
    most_common_artist, count = artist_counts.most_common(1)[0]
    proportion = count / len(main_artists)
    return proportion >= threshold

def get_top_artists(user_tracks: str):
    common_artists = user_tracks
    common_artists_list = []
    for i in common_artists:
        index = i.track_name.index("-")
        common_artists_list.append(i.track_name[:index-1])
    top_5_artists = Counter(common_artists_list)
    seed_artists = [artist for artist, count in top_5_artists.most_common(20)]
    return seed_artists

def is_artist_in_playlist(sp, playlist_id, artist_id):
    offset = 0
    limit = 100
    while True:
        results = sp.playlist_tracks(playlist_id, offset=offset, limit=limit)
        items = results['items']
        if not items:
            break
        for item in items:
            track = item['track']
            if not track:
                continue
            for artist in track.get('artists', []):
                if artist['id'] == artist_id:
                    return True
        offset += limit
        if offset >= results['total']:
            break
    return False

def get_similar_artists_lastfm(artist_name, api_key, limit=10):
    url = "http://ws.audioscrobbler.com/2.0/"
    params = {
        'method': 'artist.getsimilar',
        'artist': artist_name,
        'api_key': api_key,
        'format': 'json',
        'limit': limit
    }

    try:
        response = requests.get(url, params=params)
        response.raise_for_status()
        data = response.json()

        if 'similarartists' in data and 'artist' in data['similarartists']:
            return [artist['name'] for artist in data['similarartists']['artist']]
        else:
            return []
    except Exception as e:
        return []
