import json, os, urllib.request

API = "https://stats.tennismylife.org/api/data-files"
HEADERS = {"User-Agent": "Mozilla/5.0"}

def fetch(url):
    return urllib.request.urlopen(urllib.request.Request(url, headers=HEADERS))

files = json.load(fetch(API))["files"]
print(f"{len(files)} files listed")
for f in files:
    path = os.path.join("data/raw/tml", f["name"])
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with fetch(f["url"]) as r, open(path, "wb") as out:
        out.write(r.read())
print("Done")