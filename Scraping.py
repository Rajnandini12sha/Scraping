"""
Spotify Playlist Scraper using Spotipy (Spotify Web API).

Usage:
    python scrappying.py <playlist_url>

Example:
    python scrappying.py https://open.spotify.com/playlist/37i9dQZF1E4rjy5XOldZOi
"""

import sys
import re
import spotipy
from spotipy.oauth2 import SpotifyClientCredentials

SPOTIPY_CLIENT_ID = "ef47b92d3c97414a929091ca8ffe253f"
SPOTIPY_CLIENT_SECRET = "88391ed5651145a7a1a94247ce8d562d"


def extract_playlist_id(url: str) -> str:
    """Extract playlist ID from a Spotify URL."""
    match = re.search(r'playlist/([a-zA-Z0-9]+)', url)
    if not match:
        raise ValueError(f"Could not extract playlist ID from: {url}")
    return match.group(1)


def scrape_spotify_playlist(url: str):
    """
    Fetch track, artist, album info from a Spotify playlist.
    """
    sp = spotipy.Spotify(auth_manager=SpotifyClientCredentials(
        client_id=SPOTIPY_CLIENT_ID,
        client_secret=SPOTIPY_CLIENT_SECRET
    ))

    playlist_id = extract_playlist_id(url)
    playlist = sp.playlist(playlist_id)

    print(f"\n🎵 Playlist: {playlist['name']}")
    print(f"   Owner: {playlist['owner']['display_name']}")
    print(f"   Tracks: {playlist['tracks']['total']}\n")

    tracks = []
    results = playlist['tracks']

    while results:
        for item in results['items']:
            track = item.get('track')
            if not track:
                continue
            artists = ", ".join(a['name'] for a in track.get('artists', []))
            album = track.get('album', {}).get('name', 'N/A')
            tracks.append({
                "Track": track.get('name', 'N/A'),
                "Artist": artists or 'N/A',
                "Album": album,
            })
        results = sp.next(results) if results.get('next') else None

    if not tracks:
        print("No tracks found in this playlist.")
        return

    # Print tabular output
    track_w = max(len("Track"), max(len(t["Track"][:50]) for t in tracks))
    artist_w = max(len("Artist"), max(len(t["Artist"][:40]) for t in tracks))
    album_w = max(len("Album"), max(len(t["Album"][:40]) for t in tracks))

    header = f"{'#':<4} {'Track':<{track_w}} {'Artist':<{artist_w}} {'Album':<{album_w}}"
    print(header)
    print("-" * len(header))

    for i, t in enumerate(tracks, 1):
        print(f"{i:<4} {t['Track'][:50]:<{track_w}} {t['Artist'][:40]:<{artist_w}} {t['Album'][:40]:<{album_w}}")

    print(f"\nTotal tracks: {len(tracks)}")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        url = input("Enter Spotify playlist URL: ").strip()
    else:
        url = sys.argv[1]

    if "open.spotify.com" not in url:
        print("Error: Please provide a valid Spotify URL")
        sys.exit(1)

    scrape_spotify_playlist(url)
