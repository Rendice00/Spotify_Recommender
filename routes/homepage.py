from flask import session, redirect, render_template, url_for
from classes import RecommendationCache, Track, Profile, db
from routes.auth import get_spotify_client
from functions import get_Track_obj, get_top_artists
from sqlalchemy import desc
def homepage_routes(app):
    @app.route('/homepage')
    def homepage():
        if not session.get('user_name'):
            return redirect(url_for('login'))

        sp = get_spotify_client()
        if not sp:
            return redirect(url_for('login'))

        name = sp.current_user()
        user = Profile.query.filter_by(user_name=name['display_name']).first()

        # Try load recommendations from cache
        cached_recommendations = RecommendationCache.query.filter_by(user_id=user.id).order_by(RecommendationCache.cached_at.desc()).first()
        recommendations = cached_recommendations.recommendations if cached_recommendations else []
        tracks = sp.current_user_recently_played(limit=50)
        tracks_to_db = get_Track_obj(user.id,tracks)
        if not user.tracks:
            for i in tracks_to_db:
                    db.session.add(i)
                    db.session.commit()
        else:
            track = Track.query.filter_by(user_id = user.id).order_by(desc('track_played_date')).first()
            for i in tracks_to_db:
                if i.track_played_date > track.track_played_date:
                    db.session.add(i)
                    db.session.commit()
        top_artists = get_top_artists(user_tracks=user.tracks)
        return render_template('index.html', name = name['display_name'], top_artists = top_artists, recommendations=recommendations)
