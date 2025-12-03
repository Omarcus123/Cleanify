from flask import Flask, request, session, redirect, jsonify, render_template
from datetime import datetime
from tasks import full_clean_process

import urllib.parse, os, requests

app = Flask(__name__) 
app.secret_key = "asegrnlaegn" # Allows us to store data and access it between requests w/o having to login over and over

# All urls, uris, ids we will use in our headers/body/requests
client_id = os.environ.get('CLIENT_ID')
client_secret = os.environ.get('CILENT_SECRET')
redirect_uri = 'http://127.0.0.1:5000/callback'

auth_url = 'https://accounts.spotify.com/authorize' # Used to get token from spotify and to refresh the token
token_url = 'https://accounts.spotify.com/api/token' # Refreshes the token
api_base_url = 'https://api.spotify.com/v1/'

# Welcome screen
@app.route('/')
def index():
    return render_template("form.html")

# Redirects to spotifys login page and asks the user for all the permissions inside the scope and then we will get back the access token
@app.route('/login')
def login():
    scope = 'user-read-private user-read-email playlist-read-private playlist-modify-public playlist-modify-private' # a scope is a list of permissions your app is requesting

    params = {
        'client_id': client_id,
        'response_type': 'code',
        'scope': scope,
        'redirect_uri': redirect_uri,
        'show_dialog': True
    }

    AUTH_URL = f"{auth_url}?{urllib.parse.urlencode(params)}" # the urllib function automatically encodes our parameters

    return redirect(AUTH_URL)

# Spotify will come here after the user logins w/ Spotify
@app.route('/callback')
def callback():
    # If unsuccessful this returns the user back an error
    if 'error' in request.args:
        return jsonify({"error": request.args['error']})
    
    # If the user logins successfully spotify gives use back a code which we will use to request an access token
    if 'code' in request.args:
        # A request body that we send off to spotify so we can get back the access token
        req_body = {
            'code': request.args['code'],
            'grant_type': 'authorization_code',
            'redirect_uri': redirect_uri,
            'client_id': client_id,
            'client_secret': client_secret
        }

    response = requests.post(token_url, data=req_body)
    token_info = response.json() # if the above goes well, spotify gives us the token info which will comeback as a json object, we use to this to extract the json object

    session['access_token'] = token_info['access_token'] # We used this to make request to spotify api 
    session['refresh_token'] = token_info['refresh_token'] # we used this to refresh token to refresh an expired token
    session['expires_at'] = datetime.now().timestamp() + token_info['expires_in'] # Toekens automatically expires after 1 hour

    return redirect('start')

@app.route('/start', methods=['POST'])
def start():
    playlist_id = request.form['playlist_id']
    new_name = request.form['new_name']

    if 'access_token' not in session:
        return redirect("/login")
    
    # If the users token is expired, redirect them to the refresh token page
    if datetime.now().timestamp() > session['expires_at']:
        return redirect('/refresh-token')

    headers = {
        'Authorization': f"Bearer {session['access_token']}"
    }

    full_clean_process.delay(
        playlist_id,
        new_name,
        headers
    )

    return "Your playlist is being cleaned! Check back later."

@app.route('/refresh-token')
def refresh_token():
    if 'refresh-token' not in session:
        return redirect('/login')
    
    if datetime.now().timestamp() > session['expires_at']:
        req_body = {
            'grant_type': 'refresh_token',
            'refresh_token': session['refresh_token'],
            'client_id': client_id,
            'client_secret': client_secret
        }

        response = requests.post(token_url, data=req_body)
        new_token_info = response.json()

        session['access_token'] = new_token_info['access_token']
        session['expires_at'] = datetime.now().timestamp() + new_token_info['expires_in']

        return redirect('/playlists')
    
if __name__ == '__main__':
    app.run(host='0.0.0.0', debug=True)    

