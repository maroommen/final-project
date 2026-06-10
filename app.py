from flask import Flask, render_template, request
import urllib.request
import urllib.parse
import json

app = Flask(__name__)

MOVEMENTS = [
    "Impressionism", "Cubism", "Surrealism", "Baroque",
    "Romanticism", "Realism", "Art Nouveau", "Expressionism"
]

def safe_get(url, params):
    try:
        query_string = urllib.parse.urlencode(params)
        full_url = url + "?" + query_string

        with urllib.request.urlopen(full_url) as response:
            data = response.read().decode("utf-8")

        return json.loads(data)

    except Exception as e:
        print("Error:", e)
        return None

def get_artworks(query):
    base_url = "https://api.artic.edu/api/v1/artworks/search"

    args = {
        "q": query,
        "limit": 30,
        "fields": "id,title,artist_display,date_display,date_start,style_title,medium_display,image_id"
    }

    result = safe_get(base_url, args)

    if not result:
        return []

    artworks = []

    for item in result.get("data", []):
        if not item.get("image_id"):
            continue

        image_url = "https://www.artic.edu/iiif/2/{}/full/400,/0/default.jpg".format(item['image_id'])

        artworks.append({
            "title": item.get("title", "Untitled"),
            "artist": item.get("artist_display", "Unknown Artist").split("\n")[0],
            "date": item.get("date_display", "Unknown date"),
            "date_start": item.get("date_start") or 9999,
            "style": item.get("style_title") or "Unknown",
            "medium": item.get("medium_display", ""),
            "image_url": image_url,
            "id": item.get("id")
        })

    def get_date_start(artwork):
        return artwork["date_start"]
    
    artworks.sort(key=get_date_start)

    return artworks


@app.route("/")
def index():
    return render_template("home.html", movements = MOVEMENTS)

@app.route("/results")
def results():
    query = request.args.get("query", "")
    if query == "":
        return "Please enter a search term", 400
    artworks = get_artworks(query)
    return render_template("results.html", artworks=artworks, query=query)
    
if __name__ == "__main__":
    app.run()
