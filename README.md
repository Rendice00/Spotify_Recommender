# Spotify Recommender

## Overview
Spotify Recommender is a Python application that uses the Spotify Web API, LastFM API,
and the Spotipy library to generate personalized track recommendations.
The app considers your genre preferences, most listened-to artists,
and existing library to help you discover new favorites. You can play the recommended tracks,
save them to "liked tracks" or to private playlists.
Everything regarding the user info is saved on local database on the user machine.

## Features
- Discover music based on your favorite genres
- Get artist recommendations via LastFM API and fetch their tracks through Spotify API  
- Responsive, user-friendly interface

## Tech Stack
- Python + Spotipy
- Spotify Web API & LastFM API
- Tailwind CSS
- HTML & JavaScript
- Neovim (development environment)

## Setup & Installation
1. Clone the repository
   ```bash
   git clone https://github.com/Rendice00/Spotifyapp.git
   cd Spotifyapp
   ```
2. Obtain API keys

   Spotify API - Log in to the Spotify Developer Dashboard
   and create a test application to get your ClientID and ClientSecret.
   ```
   https://developer.spotify.com/dashboard/
   ```
   LastFM API - Register for an API to get your LastFMkey.
   ```
   https://www.last.fm/api
   ```
2. Create a .env file (or use the provided env_var.env.example) and add the following keys
   (remember to delete ".example" from file name)
   ```
   Secret_key = "" (Flask secret key, can be anything)
   Session_cookie_name = "spotify_recommender_session"
   ClientID = "" (Client ID from spotify API)
   ClientSecret = "" (Client Secret from spotify API)
   LastFMkey = "" (Client Secret key from LastFM)
   ```
3. Install dependencies (assuming you have Python 3 and pip)
   ```
   pip install -r requirements.txt
   ```
4. Run the app
   ```
   python3 app.py
   ```
5. Open your browser and go to http://127.0.0.1:5000 to start using the app. Enjoy!
