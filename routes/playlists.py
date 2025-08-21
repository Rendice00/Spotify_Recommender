from flask import session, redirect, render_template, url_for
from routes.auth import get_spotify_client
def playlists_routes(app):
    @app.route('/playlists')

    def playlists():
        if not session.get('user_name'):
            session.pop('token_info', None)
            return redirect(url_for('login'))
        sp = get_spotify_client()
        if not sp:
            return redirect(url_for('login'))

        results = sp.current_user_playlists()
        playlists = results['items'] if 'items' in results else []
        return render_template('playlists.html', playlists=playlists)

