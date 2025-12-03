from celery import Celery
import requests, difflib
from playlist_core import get_all_tracks, get_song_info, make_new_playlist

# Connect Celery to RabbitMQ
app = Celery(
    'tasks',
    broker='pyamqp://guest@localhost//',  # RabbitMQ default
    backend='rpc://'
)

api_base_url = "https://api.spotify.com/v1/"

@app.task
def full_clean_process(playlist_id, new_name, headers):
    all_tracks = get_all_tracks(playlist_id, headers) # Returns a list of all the users tracks

    songs = get_song_info(all_tracks, headers) # Returns a list of all users songs with the clean version included

    playlist_req_body = {
        'name': new_name,
        'description': 'Cleanified playlist',
        'public': False
    }

    new_id = make_new_playlist(songs, headers, playlist_req_body) # Makes a new playlist and only returns a list of the clean versions of the songs 

    return new_id