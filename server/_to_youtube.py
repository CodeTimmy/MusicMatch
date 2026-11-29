import yt_dlp
import json

def to_youtube(file, name):
    print(f"▶ Starting conversion for {name} ({file}).", flush=True)
    global in_progress
    with open(file, 'r', encoding='utf-8') as f:
        input = json.load(f)
        output = []
        for song_name in input["songs"]:
            with yt_dlp.YoutubeDL({"quiet": True, "extract_flat": True}) as ydl:
                info = ydl.extract_info(f"ytsearch3:{song_name}", download=False)
                result = info["entries"][0]
                print(f"- {song_name}")
                print(f"↪ {result["id"]} - {result["title"]}", flush=True)
                output.append(result["id"])
    output_json = {"ids": output}
    with open(f"youtube/{name}.json", 'w', encoding='utf-8') as f:
        json.dump(output_json, f, indent=4, ensure_ascii=False)
    print(f"✔ Converted {len(output)} songs.", flush=True)
    try:
        in_progress.remove(name)
    except:
        pass
    return output_json
