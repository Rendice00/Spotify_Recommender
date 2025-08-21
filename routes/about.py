from flask import render_template
def about_routes(app):
    @app.route('/about')
    def about():
        return render_template('about.html')
