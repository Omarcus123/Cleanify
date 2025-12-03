import requests, difflib

api_base_url = 'https://api.spotify.com/v1/'


def get_all_tracks(playlist_id, headers):
    all_requested_tracks = []
    offset = 0
    while True: 
        # Since we are already logged and authenticated ourselves, we can use "me/playlists", you only use "/users/{user_id}/playlists" when you know someone's username and what their public playlist
        response = requests.get(api_base_url + f'playlists/{playlist_id}/tracks?limit=100&offset={offset}', headers=headers) # playlists/{playlist_id}/tracks?limit=5 (to include a limit). If there's no limit spotify will automatically get the first 100 songs
        playlists = response.json()

        all_requested_tracks.extend(playlists['items'])

        if len(playlists['items']) < 100: # This tells us that we are on that last list of songs so after we add the last list of songs break out of this loop
            break

        offset += 100 # This value tells us where to start, For Ex: If offset = 0, limit = 100 (Get 0-99 Tracks) -> offset = 100, limit = 100 (Get 100-199 Tracks), etc

    return all_requested_tracks

def search_clean_song(Song, Artist, headers):
    # We use this to search for a similar/clean version of the current song
    search = requests.get(api_base_url + f'search?q={Song} {Artist}&type=track&', headers=headers) 
    searching = search.json()

    clean_songs = []

    # Loops through all the songs/similar songs we found for the current song
    tracks = searching.get('tracks', {}).get('items', [])

    for songs in tracks: 
        playlist_full = f"{Song} {Artist}"
        candidate_full = f"{songs['name']} {songs['artists'][0]['name']}"

        # We use the difflib to get a similarity score for the original explicit song vs the clean/similar song we found
        score = difflib.SequenceMatcher(None, playlist_full, candidate_full).ratio() 

        # if the song matches and is clean add this to our clean songs list
        if songs['explicit'] == False and score >= 0.69 and Artist == songs['artists'][0]['name']: # All of the lights (0.69), all in, amen, all the stars
            clean_songs.append({
                'Artist': songs['artists'][0]['name'],
                'Song': songs['name'],
                'Song URI': songs['uri'],
                'Similarity_Score': round(score, 2),
                'Explicit': songs['explicit']
            })   

    return clean_songs[:1]

def get_song_info(all_tracks, headers):
    all_songs = []

    # Loops through all items in the playlist and uses variables to get the info we need out of the playlist
    for playlist in all_tracks: # for playlist in all_requested_tracks:
        Artist = playlist['track']['artists'][0]['name']
        Song = playlist['track']['name']
        Explicit = playlist['track']['explicit']
        Song_URI = playlist['track']['uri'] 

        clean_version = search_clean_song(Song, Artist, headers)

        # Add the original song info AND the clean song info
        all_songs.append({
            'Artist': Artist,
            'Song': Song,
            'Explicit': Explicit,
            'Song URI': Song_URI,
            'Clean Version': clean_version,
        })

    return all_songs 

def make_new_playlist(song_info, headers, playlist_req_body):
    # Spotify's Web API requires 'json=' for POST/PUT requests instead of 'data='
    # Creates the new playlist that we will add the songs to 
    new_playlist = requests.post(api_base_url + f'me/playlists', headers=headers, json=playlist_req_body)
    new_playlist_info = new_playlist.json()
    new_playlist_id = new_playlist_info['id']

    position = 0 
    # Adds all the songs to the new playlist if they have an existing clean version 
    for add in song_info: 
        if add['Clean Version']: 
            add_song_req_body = { 
                'uris': [add['Clean Version'][0]['Song URI']], 
                'position': position 
            } 

            # 201 response in the terminal means the songs has been successfully added  
            add_response = requests.post(api_base_url + f'playlists/{new_playlist_id}/tracks', headers=headers, json=add_song_req_body) 
        
            print(add_response.status_code, add_response.text) 
        
            position += 1

    # I'm using this to get the tracks for the newly created playlist
    new_playlist_tracks = requests.get(api_base_url + f'playlists/{new_playlist_id}/tracks', headers=headers)
    new_playlist_tracks_info = new_playlist_tracks.json()  

    simple_tracks = []
    for item in new_playlist_tracks_info['items']:
        simple_tracks.append({
            'Song Name': item['track']['name'],
            'Artist': item['track']['artists'][0]['name']
        })

    return simple_tracks     
