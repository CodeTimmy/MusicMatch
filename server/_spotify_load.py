import json
from spotify_scraper import SpotifyClient
from _to_youtube import to_youtube
import math
import threading

in_progress = []

def response_in_progress(self, est):
    response = f'{{"status": "processing", "est_minutes": {est}}}'
    self.send_response(202)
    self.send_header("Content-Type", "application/json")
    self.send_header("Content-Length", str(len(response.encode("utf-8"))))
    self.end_headers()
    self.wfile.write(response.encode("utf-8"))

def spotify_load(playlist_id: str, self):
    global in_progress
    in_progress.append(playlist_id)
    with SpotifyClient() as client:
        playlist_url = f"https://open.spotify.com/playlist/{playlist_id}"
        output_file = f"spotify/{playlist_id}.json"

        try:
            playlist = client.get_playlist(playlist_url)
        except:
            self.send_response(400)
            self.send_header("Content-Type", "text/plain; charset=utf-8")
            self.end_headers()
            self.wfile.write(b"Playlist not available! Is it set public?")
            return
        
        song_names = []
        for entry in playlist.tracks:
            track = entry.track
            artist = track.artists[0].name if track.artists else "Unknown Artist"
            song_names.append(f"{artist} - {track.name}")

        est = math.ceil(len(song_names) / 45)
        
        if playlist_id in in_progress:
            response_in_progress(self, est):
        return
        
        print(f"Estimated: {est}", flush=True)
        
        output_data = {"songs": song_names}

        try:
            with open(output_file, 'r', encoding='utf-8') as f:
                old_data = json.load(f)
        except:
            old_data = "None"
        
        if not old_data == output_data:
            with open(output_file, 'w', encoding='utf-8') as f:
                json.dump(output_data, f, indent=4, ensure_ascii=False)
            print(f"✔ {len(song_names)} Songs in '{output_file}' gespeichert.", flush=True)
            if est >= 2:
                threading.Thread(target=to_youtube, args=(output_file, playlist_id), daemon=True).start()
                response_in_progress(self, est)
                return
            converted_data = to_youtube(output_file, playlist_id)
        else:
            print(f"✔ Keine änderungen in '{output_file}'.", flush=True)
            try:
                with open(f"youtube/{playlist_id}.json", 'r', encoding='utf-8') as f:
                    converted_data = json.load(f)
            except:
                print(f"❌ 'youtube/{playlist_id}.json' broken or not found.", flush=True)
                if est >= 2:
                    threading.Thread(target=to_youtube, args=(output_file, playlist_id), daemon=True).start()
                    response_in_progress(self, est)
                    return
                converted_data = to_youtube(output_file, playlist_id)

        response = json.dumps(converted_data).encode("utf-8")

        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(response)))
        self.end_headers()
        self.wfile.write(response)
