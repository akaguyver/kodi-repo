#!/usr/bin/env python3
"""YouTube downloads for Sortovia, run on the phone next to kodi-share.

The Xbox can't run yt-dlp (Kodi's sandboxed Python has no ffmpeg or JavaScript
runtime), so the add-on asks this helper to do it. Videos are saved to
Download/YouTube, where Sortovia picks them up (tutorials -> Tutorials/<program>).

YouTube asks for a signed-in browser's cookies ("Sign in to confirm you're not a
bot"). Android won't let other apps read a browser's cookies, so export them once
as a cookies.txt file into Download; this helper moves it out of the shared
folder into ~/.config/xbox-share/youtube-cookies.txt and uses it from there.

HTTP on port 8081, same user/password as kodi-share (Basic auth):
  GET  /yt/ping              helper + cookies status
  GET  /yt/search?q=..&n=15&order=best|newest|views|longest|shortest  search results
  POST /yt/add   {"url", "title"}   queue a download
  GET  /yt/jobs              queue with progress
  POST /yt/cancel {"id"}     stop / remove one
  POST /yt/pause  {"id"} or {"all": true}   pause (the part downloaded is kept)
  POST /yt/resume {"id"} or {"all": true}   carry on
  POST /yt/clear             remove finished and failed

The Sortovia Helper app runs this same file for YouTube (no Termux): it starts it with its own Python and sets
YT_ONLY=1 (YouTube only, no torrents), YT_HOST=127.0.0.1 and YT_HELPER_PORT (the app passes /yt/* calls on from
port 8082), YT_CONF / YT_TMP (its own folders), YT_DLP_CMD (a JSON list, e.g. [python, yt-dlp]),
YT_JS_RUNTIME (e.g. "quickjs:/path/libqjs.so") and YT_FFMPEG.
"""
import base64
import glob
import json
import urllib.request
import os
import re
import shutil
import signal
import subprocess
import sys
import threading
import time
import unicodedata
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, quote, urlparse
import concurrent.futures
import xml.etree.ElementTree as ET

PORT = int(os.environ.get("YT_HELPER_PORT", "8081"))
HOST = os.environ.get("YT_HOST", "0.0.0.0")
YT_ONLY = os.environ.get("YT_ONLY") == "1"  # the Sortovia Helper app: YouTube only (it does the rest itself)
CONF = os.environ.get("YT_CONF") or os.path.expanduser("~/.config/xbox-share")
SHARE = os.environ.get("YT_SHARE", "/storage/emulated/0/Download")
OUT = os.path.join(SHARE, "YouTube")
TRAILERS = os.path.join(SHARE, "Trailers")
PREVIEWS = os.path.join(SHARE, "Previews")  # songs listened to first: nothing sorts from there
PREVIEW_KEEP = 5
PREVIEW_RE = re.compile(r"^https://(?:(?:www\.|music\.|m\.)?youtube\.com/watch\?(?:[^#]*&)?v=|youtu\.be/)([\w-]{11})(?![\w-])")
TMP = os.environ.get("YT_TMP") or os.path.expanduser("~/.cache/xbox-share/yt")  # half-done files stay out of the share
COOKIES = os.path.join(CONF, "youtube-cookies.txt")
JOBS_FILE = os.path.join(CONF, "yt-jobs.json")
SETTINGS_FILE = os.path.join(CONF, "yt-settings.json")
META_FILE = os.path.join(CONF, "yt-meta.json")  # channel, upload date ... of each downloaded video, by file name
PROTECTED_FILE = os.path.join(CONF, "yt-protected.json")  # links found to be copy protected: skipped, never broken

# Download quality (Sortovia > YouTube > Download quality). Each is "the best up to this",
# preferring H.264/AAC in .mp4, which every Kodi plays; 4K on YouTube is VP9/AV1 only.
QUALITIES = {
    "2160": ("Best, up to 4K (big files)", ["-S", "res:2160,vcodec:h264,acodec:aac,ext:mp4:m4a", "--merge-output-format", "mp4"]),
    "1440": ("Up to 1440p", ["-S", "res:1440,vcodec:h264,acodec:aac,ext:mp4:m4a", "--merge-output-format", "mp4"]),
    "1080": ("Full HD 1080p (recommended)", ["-S", "res:1080,vcodec:h264,acodec:aac,ext:mp4:m4a", "--merge-output-format", "mp4"]),
    "720": ("HD 720p (smaller, saves data)", ["-S", "res:720,vcodec:h264,acodec:aac,ext:mp4:m4a", "--merge-output-format", "mp4"]),
    "480": ("SD 480p (smallest video)", ["-S", "res:480,vcodec:h264,acodec:aac,ext:mp4:m4a", "--merge-output-format", "mp4"]),
    "audio": ("Sound only (.m4a - not sorted into the library)", ["-f", "bestaudio[ext=m4a]/bestaudio", "-x", "--audio-format", "m4a"]),
}
DEFAULT_QUALITY = "1080"
# The sound of a song, from YouTube Music or YouTube. Never MP3 or FLAC: turning YouTube's sound into those can't improve it.
SONG_QUALITIES = {
    "song_premium": ("Premium: AAC 256 kbps (needs YouTube Premium and its cookies)",
                     ["-f", "141/bestaudio[ext=m4a]/bestaudio", "-x", "--audio-format", "m4a"]),
    "song": ("Standard: AAC about 130 kbps, .m4a (recommended)",
             ["-f", "bestaudio[ext=m4a][format_id!=141]/bestaudio[ext=m4a]/bestaudio", "-x", "--audio-format", "m4a"]),
    "song_mp3": ("MP3 192 kbps, made from Standard (for players without .m4a)",
                 ["-f", "bestaudio[ext=m4a]/bestaudio", "-x", "--audio-format", "mp3", "--audio-quality", "192K"]),
    "song_opus": ("Opus about 130 kbps (no covers, and its tags can't be edited in Sortovia)",
                  ["-f", "bestaudio[acodec=opus]/bestaudio", "-x", "--audio-format", "opus"]),
    "song_saver": ("Data saver: AAC about 50 kbps",
                   ["-f", "139/worstaudio[ext=m4a]/worstaudio", "-x", "--audio-format", "m4a"]),
}
DEFAULT_SONG = "song"

try:  # another place for songs, only in builds that have the file
    import tidal_dl as SONGS_FROM
except ImportError:
    SONGS_FROM = None


def songs_from():
    """The other place for songs when it's there and signed in, else None. It goes before YouTube."""
    return SONGS_FROM if SONGS_FROM and SONGS_FROM.signed_in() else None


def from_there(url):
    return bool(SONGS_FROM and SONGS_FROM.URL_RE.match(url or ""))


AT_ONCE = {"direct": 3, "song": 3, "soundcloud": 3, "quality": 2}  # how many at a time from each place, by default
# SoundCloud's own streams, never a 30 s preview and never re-encoded. Its 256 kbps needs a paid sign-in: not offered.
SC_ANY = "bestaudio[format_id!*=preview]/best[format_id!*=preview]"
SC_QUALITIES = {
    "sc_best": ("Best it has (recommended)", SC_ANY),
    "sc_aac": ("AAC up to 160 kbps, .m4a", "bestaudio[acodec^=mp4a][format_id!*=preview]/" + SC_ANY),
    "sc_mp3": ("MP3 128 kbps, when the song still has it", "bestaudio[acodec=mp3][format_id!*=preview]/" + SC_ANY),
    "sc_opus": ("Data saver: its smallest stream", "worstaudio[format_id!*=preview]/worst[format_id!*=preview]"),
}
AT_ONCE_MOST = 6


def place_of(job):
    """Which place's limit a download counts for (the keys of quality_groups)."""
    return "direct" if from_there(job["url"]) else "soundcloud" if from_soundcloud(job["url"]) else "song" if job.get("tags") else "quality"


# SoundCloud, the last place looked for a song: yt-dlp's own support, no account
SC_TRACK_RE = re.compile(r"https://(?:(?:www|m)\.)?soundcloud\.com/(?!discover/)[\w-]+/(?!sets(?:/|$))[\w-]+")


def from_soundcloud(url):
    return bool(re.match(r"https://(?:(?:www|m)\.)?soundcloud\.com/", url or ""))


def source_of(job):
    """The place's name, for the file's source comment."""
    if from_there(job["url"]):
        return SONGS_FROM.NAME
    return "SoundCloud" if from_soundcloud(job["url"]) else "YouTube"


def soundcloud_rows(entries):
    """Search results as the add-on takes them. Sets, and anything as short as a preview, are left out."""
    out = []
    for e in entries or []:
        url = e.get("webpage_url") or e.get("url") or ""
        secs = int(e.get("duration") or 0)
        if SC_TRACK_RE.match(url) and secs >= 45:
            out.append({"id": str(e.get("id") or url), "url": url, "title": e.get("title") or "?", "duration": secs,
                        "channel": e.get("uploader") or "", "source": "soundcloud"})
    return out


def soundcloud_search(q, n=8):
    cmd = base_cmd(True) + ["--flat-playlist", "-J", "scsearch%d:%s" % (n, q)]
    p = subprocess.run(cmd, capture_output=True, text=True, timeout=90)
    if p.returncode != 0:
        raise RuntimeError(sc_explain(p.stderr))
    return soundcloud_rows(json.loads(p.stdout).get("entries"))


def sc_explain(err):
    """Why SoundCloud didn't give a song. Protection, previews and sign-ins are left alone."""
    if re.search(r"DRM|Requested format is not available|preview|log ?in|sign ?in|HTTP Error 40[13]", err or "", re.I):
        return "SoundCloud only offers this one protected, as a preview, or to people signed in"
    return "SoundCloud: %s" % (explain(err) or "didn't give the song")


def is_protected(url, err):
    """Whether the place said the song itself is protected, not just gone or slow."""
    return bool(re.search(r"\bDRM\b" + (r"|Requested format is not available|preview" if from_soundcloud(url) else ""), err or "", re.I))


def protected():
    """The links known to be protected, oldest first."""
    try:
        with open(PROTECTED_FILE, encoding="utf-8") as f:
            found = json.load(f)
        return found if isinstance(found, list) else []
    except (OSError, ValueError):
        return []


def remember_protected(url, yes=True):
    """Keep a protected link for later searches, or forget one that did download. Call with LOCK held."""
    known = protected()
    if (url in known) == yes:
        return
    known = known + [url] if yes else [k for k in known if k != url]
    try:
        with open(PROTECTED_FILE + ".tmp", "w", encoding="utf-8") as f:
            json.dump(known[-500:], f)
        os.replace(PROTECTED_FILE + ".tmp", PROTECTED_FILE)
    except OSError as e:
        log("couldn't remember what's protected: %s" % e)


def mark_protected(rows):
    known = set(protected())
    return [dict(r, protected=True) if r.get("url") in known else r for r in rows]


def quality_args(key):
    return (QUALITIES.get(key) or SONG_QUALITIES.get(key) or QUALITIES[DEFAULT_QUALITY])[1]


def quality_groups(s):
    """What the add-on's Download quality offers: one list for each place."""
    out = []
    if SONGS_FROM:
        out.append({"key": "direct", "name": SONGS_FROM.NAME + ("" if SONGS_FROM.signed_in() else " (not signed in)"), "now": s["direct"],
                    "qualities": [[k, v[0]] for k, v in SONGS_FROM.QUALITIES.items()]})
    out.append({"key": "song", "name": "YouTube Music (songs)", "now": s["song"],
                "qualities": [[k, v[0]] for k, v in SONG_QUALITIES.items()]})
    out.append({"key": "soundcloud", "name": "SoundCloud", "now": s["soundcloud"],
                "qualities": [[k, v[0]] for k, v in SC_QUALITIES.items()]})
    out.append({"key": "quality", "name": "YouTube videos", "now": s["quality"],
                "qualities": [[k, v[0]] for k, v in QUALITIES.items()]})
    return [dict(g, at_once=s["at_once"][g["key"]], most=AT_ONCE_MOST) for g in out]


def settings():
    try:
        with open(SETTINGS_FILE) as f:
            s = json.load(f)
    except (OSError, ValueError):
        s = {}
    if s.get("quality") not in QUALITIES:
        s["quality"] = DEFAULT_QUALITY
    if s.get("song") not in SONG_QUALITIES:
        s["song"] = DEFAULT_SONG
    if s.get("soundcloud") not in SC_QUALITIES:
        s["soundcloud"] = "sc_best"
    if SONGS_FROM and s.get("direct") not in SONGS_FROM.QUALITIES:
        s["direct"] = SONGS_FROM.DEFAULT
    picked = s.get("at_once") if isinstance(s.get("at_once"), dict) else {}
    s["at_once"] = dict((k, picked[k] if picked.get(k) in range(1, AT_ONCE_MOST + 1) else n) for k, n in AT_ONCE.items())
    return s


def save_settings(s):
    os.makedirs(CONF, exist_ok=True)
    with open(SETTINGS_FILE, "w") as f:
        json.dump(s, f)
TERMUX_BIN = "/data/data/com.termux/files/usr/bin"


def tool(name):
    return shutil.which(name) or (os.path.join(TERMUX_BIN, name) if os.path.exists(os.path.join(TERMUX_BIN, name)) else None)


def password():
    with open(os.path.join(CONF, "password")) as f:
        return f.read().strip()


def log(msg):
    print(time.strftime("%H:%M:%S"), "[youtube]", msg, flush=True)


# ---------- cookies ----------
SIGNED_IN = ("\tSAPISID\t", "\tLOGIN_INFO\t", "\t__Secure-3PSID\t")


def signed_in(text):
    """Has a sign-in cookie that isn't past its date (0: kept until the browser closes, no date)."""
    now = time.time()
    for line in text.splitlines():
        part = line.split("\t")
        if len(part) >= 7 and "\t%s\t" % part[5] in SIGNED_IN:
            until = int(part[4]) if part[4].isdigit() else 0
            if not until or until > now:
                return True
    return False


def _stored():
    try:
        with open(COOKIES, encoding="utf-8", errors="replace") as f:
            return f.read()
    except OSError:
        return ""


def _have_signed_in():
    return not os.path.exists(COOKIES + ".rejected") and signed_in(_stored())


def cookies_used(cmd, err="", worked=False):
    """After yt-dlp ran: YouTube turning the cookies down is remembered until a download works with them."""
    if "--cookies" not in cmd:
        return
    mark = COOKIES + ".rejected"
    try:
        if worked:
            os.remove(mark)
        elif "not a bot" in err or ("Sign in to confirm" in err and "confirm your age" not in err):
            with open(mark, "w"):
                pass
    except OSError:
        pass


def import_cookies():
    """Move the newest exported cookies file (with YouTube cookies) out of Download.

    A file that isn't signed in to YouTube never replaces cookies that are: it's refused and taken out of
    Download, so a signed-out export (a private tab exported before signing in) can't break working downloads,
    and the next check doesn't fall back to it either."""
    found = []
    for pat in ("*cookie*.txt", "*Cookie*.txt", "*.cookies"):
        found += glob.glob(os.path.join(SHARE, pat))
    for path in sorted(set(found), key=os.path.getmtime, reverse=True):
        try:
            with open(path, encoding="utf-8", errors="replace") as f:
                text = f.read()
        except OSError:
            continue
        if "youtube.com" not in text:
            continue
        if not text.lstrip().startswith("# Netscape") and "\tTRUE\t" not in text and "\tFALSE\t" not in text:
            continue  # not a cookies.txt (Netscape format) file
        name = os.path.basename(path)
        if not signed_in(text) and any(n in _stored() for n in SIGNED_IN):
            try:
                os.remove(path)
            except OSError:
                pass
            log("cookies in %s refused: not signed in to YouTube; kept the signed-in ones" % name)
            LAST_REFUSED["name"], LAST_REFUSED["when"] = name, time.time()
            continue
        os.makedirs(CONF, exist_ok=True)
        with open(COOKIES, "w", encoding="utf-8") as f:
            f.write(text)
        os.chmod(COOKIES, 0o600)
        try:
            os.remove(COOKIES + ".rejected")  # new cookies: try them
        except OSError:
            pass
        try:
            os.remove(path)  # don't leave sign-in cookies in the shared folder
        except OSError:
            pass
        log("cookies imported from %s" % name)
        LAST_IMPORT["name"], LAST_IMPORT["when"] = name, time.time()
        return name
    return None


LAST_REFUSED = {"name": None, "when": 0}
LAST_IMPORT = {"name": None, "when": 0}


def cookies_status():
    just = import_cookies()
    if not os.path.exists(COOKIES):
        return {"present": False, "imported": None}
    age = (time.time() - os.path.getmtime(COOKIES)) / 86400
    refused = LAST_REFUSED["name"] if LAST_REFUSED["when"] and time.time() - LAST_REFUSED["when"] < 120 else None
    return {"present": True, "age_days": round(age, 1), "signed_in": _have_signed_in(), "imported": just,
            "refused": refused,
            "last_import": LAST_IMPORT["name"], "last_import_ago_s": int(time.time() - LAST_IMPORT["when"]) if LAST_IMPORT["when"] else None}


def ytdlp_cmd():
    """How to run yt-dlp: Termux's yt-dlp, or what the app says (YT_DLP_CMD, e.g. its Python and yt-dlp)."""
    try:
        cmd = json.loads(os.environ.get("YT_DLP_CMD") or "null")
    except ValueError:
        cmd = None
    if isinstance(cmd, list) and cmd and all(isinstance(c, str) for c in cmd):
        return cmd
    return [tool("yt-dlp") or "yt-dlp"]


def js_runtime():
    """yt-dlp needs a JavaScript runtime for YouTube: "runtime:path" (Termux: node; the app: QuickJS)."""
    rt = os.environ.get("YT_JS_RUNTIME")
    if rt:
        return rt
    node = tool("node")
    return "node:" + node if node else None


def ffmpeg():
    return os.environ.get("YT_FFMPEG") or tool("ffmpeg")


def base_cmd(quick=False):
    """quick: without YouTube's JavaScript and the sign-in."""
    cmd = ytdlp_cmd() + ["--no-warnings"]
    js = js_runtime()
    if quick:
        cmd += ["--no-js-runtimes"]
    elif js:
        cmd += ["--js-runtimes", js]
    ff = ffmpeg()
    if ff:
        cmd += ["--ffmpeg-location", ff]  # joins the video and sound tracks
    if os.path.exists(COOKIES) and not quick:
        cmd += ["--cookies", COOKIES]
    return cmd


def explain(err):
    """yt-dlp's error, said plainly."""
    if "not a bot" in err or "Sign in to confirm" in err:
        return "YouTube wants a signed-in browser's cookies - export a new cookies.txt into Download"
    if "Private video" in err or "members-only" in err or "Join this channel" in err:
        return "private or members-only video (needs cookies from an account that can watch it)"
    if "Video unavailable" in err:
        return "video unavailable"
    if "No space left" in err:
        return "the phone is full"
    m = re.findall(r"ERROR: (.*)", err)
    return (m[-1] if m else err.strip().splitlines()[-1] if err.strip() else "failed")[:300]


# ---------- search ----------
# YouTube's own search API: one request, and unlike yt-dlp's search it says when
# each video came out ("4 years ago") and how many views it has. yt-dlp is the
# fallback (links, playlists, or if YouTube changes this reply).
ORDERS = [["best", "Best match"], ["newest", "Newest first"], ["views", "Most viewed"],
          ["longest", "Longest first"], ["shortest", "Shortest first"]]
API_SORT = {"views": "CAM="}  # YouTube sorts these itself; the rest are sorted here
AGE_RE = re.compile(r"(\d+)\s+(second|minute|hour|day|week|month|year)", re.I)
AGE_DAYS = {"second": 1 / 86400., "minute": 1 / 1440., "hour": 1 / 24., "day": 1, "week": 7, "month": 30.4, "year": 365.25}


def age_days(text):
    """'4 years ago' -> about 1461 (days); unknown -> None."""
    m = AGE_RE.search(text or "")
    return int(m.group(1)) * AGE_DAYS[m.group(2).lower()] if m else None


def _text(o):
    o = o or {}
    return o.get("simpleText") or "".join(r.get("text", "") for r in o.get("runs", []))


def _seconds(text):
    secs = 0
    for part in (text or "").split(":"):
        if not part.strip().isdigit():
            return 0
        secs = secs * 60 + int(part)
    return secs


def _video_renderers(o, out):
    if isinstance(o, dict):
        if "videoRenderer" in o:
            out.append(o["videoRenderer"])
        for v in o.values():
            _video_renderers(v, out)
    elif isinstance(o, list):
        for v in o:
            _video_renderers(v, out)
    return out


def parse_api_results(data):
    out = []
    for v in _video_renderers(data, []):
        vid = v.get("videoId")
        if not vid:
            continue
        views = re.sub(r"[^0-9]", "", _text(v.get("viewCountText")).split(" ")[0])
        out.append({"id": vid, "url": "https://www.youtube.com/watch?v=%s" % vid,
                    "title": _text(v.get("title")) or vid,
                    "channel": _text(v.get("ownerText") or v.get("longBylineText")),
                    "duration": _seconds(_text(v.get("lengthText"))),
                    "published": _text(v.get("publishedTimeText")),
                    "views": int(views) if views else None})
    return out


def api_search(q, order):
    from urllib.request import Request, urlopen
    body = {"context": {"client": {"clientName": "WEB", "clientVersion": "2.20250101.00.00", "hl": "en", "gl": "US"}},
            "query": q}
    if API_SORT.get(order):
        body["params"] = API_SORT[order]
    req = Request("https://www.youtube.com/youtubei/v1/search?prettyPrint=false", data=json.dumps(body).encode(),
                  headers={"Content-Type": "application/json", "User-Agent": "Mozilla/5.0"})
    resp = urlopen(req, timeout=170)
    try:
        return parse_api_results(json.loads(resp.read().decode("utf-8")))
    finally:
        resp.close()


MUSIC_SONGS = "EgWKAQIIAWoKEAkQBRAKEAMQBA%3D%3D"  # YouTube Music's own "Songs" filter


def _music_rows(o, out):
    if isinstance(o, dict):
        if "musicResponsiveListItemRenderer" in o:
            out.append(o["musicResponsiveListItemRenderer"])
        for v in o.values():
            _music_rows(v, out)
    elif isinstance(o, list):
        for v in o:
            _music_rows(v, out)
    return out


def parse_music_results(data):
    """Songs as search() gives videos. The channel is "Artist - Topic", YouTube's own name for these uploads:
    the add-on prefers those and takes the artist from them."""
    out = []
    for row in _music_rows(data, []):
        vid = (row.get("playlistItemData") or {}).get("videoId")
        cols = [_text((c.get("musicResponsiveListItemFlexColumnRenderer") or {}).get("text"))
                for c in row.get("flexColumns") or []]
        if not vid or len(cols) < 2:  # greyed out: not playable
            continue
        bits = [b.strip() for b in cols[1].split(" \u2022 ")]
        secs = _seconds(bits[-1]) if len(bits) > 1 and ":" in bits[-1] else 0
        out.append({"id": vid, "url": "https://www.youtube.com/watch?v=%s" % vid, "title": cols[0] or vid,
                    "channel": bits[0] + " - Topic" if bits[0] else "", "album": bits[1] if len(bits) > 2 else "",
                    "duration": secs, "source": "music"})
    return out


def music_search(q):
    from urllib.request import Request, urlopen
    body = {"context": {"client": {"clientName": "WEB_REMIX", "clientVersion": "1.20250101.01.00", "hl": "en",
                                   "gl": "US"}}, "query": q, "params": MUSIC_SONGS}
    req = Request("https://music.youtube.com/youtubei/v1/search?prettyPrint=false", data=json.dumps(body).encode(),
                  headers={"Content-Type": "application/json", "User-Agent": "Mozilla/5.0",
                           "Origin": "https://music.youtube.com"})
    resp = urlopen(req, timeout=60)
    try:
        return parse_music_results(json.loads(resp.read().decode("utf-8")))
    finally:
        resp.close()


def search_songs(q, n, order="best", lists=False):
    """A music search: YouTube Music's songs, then YouTube's videos for what it doesn't have."""
    if re.match(r"https?://", q):
        return search(q, n, order)
    first = (direct_lists(q) if lists else []) + direct_songs(q, n=10 if n <= 20 else 50)
    songs = []
    try:
        songs = music_search(q)
    except Exception as e:
        log("YouTube Music search failed (%s), using YouTube" % e)
    if not songs or n > 20:
        videos = search(q, n, order)
    else:
        try:
            videos = api_search(q, order)[:n]
        except Exception as e:  # the songs are enough; no slow second try
            log("YouTube search failed (%s), showing YouTube Music only" % e)
            videos = []
    seen = {s["id"] for s in songs}
    found = first + songs + [v for v in videos if v["id"] not in seen]
    want = _words(q)
    if not any(want <= _words("%s %s" % (x.get("channel"), x.get("title"))) for x in found):
        try:  # nothing has all the words: SoundCloud too, last
            found += soundcloud_search(q)
        except Exception as e:
            log("SoundCloud search failed: %s" % e)
    return found


def search_all(q, n, order="best", lists=False):
    """A search for anything: YouTube, and the other place's songs and artists when they clearly fit the words."""
    res = search(q, n, order)
    if re.match(r"https?://", q):
        return res
    songs = [s for s in direct_songs(q) if _words(q) <= _words("%s %s" % (s.get("channel"), s.get("title")))][:5]
    return (direct_lists(q, exact=True) if lists else []) + res[:5] + songs + res[5:]


def _words(text):
    return set(re.findall(r"\w+", re.sub(r"['\u2019]", "", (text or "").lower())))


def direct_lists(q, exact=False):
    """The other place's artists and albums that fit the words; exact: only an artist or album of just that name."""
    there = songs_from()
    if not there or not hasattr(there, "lists"):
        return []
    want, artists, albums = _words(q), [], []
    try:
        for x in there.lists(q):
            name, whole = _words(x["title"]), _words("%s %s" % (x["title"], x.get("channel")))
            if x["open"] == "artist":
                if name == want or not exact and (want <= name or name and name <= want):
                    artists.append((name != want, x))
            elif want == name or not exact and want <= whole:
                albums.append(x)
    except Exception as e:
        log("%s artists and albums: %s" % (there.NAME, e))
        return []
    return [x for _, x in sorted(artists, key=lambda a: a[0])][:1 if exact else 3] + albums[:2 if exact else 5]


def open_there(url):
    """{"title", "results"}: what's in one of its artists or albums."""
    there = songs_from()
    if not there or not hasattr(there, "open_list"):
        raise IOError("sign in for these downloads in the helper app first")
    if not there.LIST_RE.match(url):
        raise IOError("that isn't an artist or an album")
    return there.open_list(url)


DIRECT_NOTE = {"text": ""}  # why the last search has nothing from the other place


def direct_songs(q, strict=False, n=10):
    """The song from the other place (TIDAL), [] when it isn't there, isn't signed in or doesn't answer."""
    there = songs_from()
    if not there:
        DIRECT_NOTE["text"] = "%s isn't signed in: open the helper app" % SONGS_FROM.NAME if SONGS_FROM else ""
        return []
    try:
        found = there.search(q, n)
        DIRECT_NOTE["text"] = "" if found else "%s has nothing for that" % there.NAME
        return found
    except Exception as e:
        log("%s search failed (%s), using YouTube" % (there.NAME, e))
        DIRECT_NOTE["text"] = str(e)[:120]
        if strict:
            raise
        return []


def sort_results(res, order):
    big = float("inf")
    if order == "newest":
        res.sort(key=lambda r: age_days(r.get("published")) if age_days(r.get("published")) is not None else big)
    elif order == "longest":
        res.sort(key=lambda r: -(r.get("duration") or 0))
    elif order == "shortest":
        res.sort(key=lambda r: r.get("duration") or big)
    return res


def search(q, n, order="best"):
    if not re.match(r"https?://", q):
        if n > 20:  # "Show more results": past YouTube's first page, which is all the quick search gives
            return sort_results(ytdlp_search(q, n), order)
        try:
            res = api_search(q, order)
            if res:
                return sort_results(res, order)
        except Exception as e:
            log("YouTube search API failed (%s), using yt-dlp" % e)
        return sort_results(ytdlp_search(q, n), order)
    return ytdlp_search(q, n)


INFO_KEYS = ("title", "album", "album_artist", "artist", "artists", "track", "track_number", "release_date",
             "release_year", "upload_date", "genre", "duration", "channel", "uploader", "description", "abr",
             "acodec", "thumbnail", "view_count")


def video_info(url):
    """What one video's or track's own page says, for the add-on's details page. {} when it can't be read."""
    if not re.match(r"https://", url):
        return {}
    cmd = base_cmd() + ["--no-playlist", "-J", url]
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=90)
        cookies_used(cmd, p.stderr)
        data = json.loads(p.stdout) if p.returncode == 0 else {}
    except (subprocess.TimeoutExpired, ValueError):
        return {}
    out = dict((k, data[k]) for k in INFO_KEYS if data.get(k))
    if out.get("description"):
        out["description"] = out["description"][:1500]
    return out


def ytdlp_search(q, n):
    cmd = base_cmd() + ["--flat-playlist", "-J", "ytsearch%d:%s" % (n, q)]
    if re.match(r"https?://", q):
        cmd = base_cmd() + ["--flat-playlist", "-J", q]  # a link: list it (or a playlist's videos)
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=180)
    except subprocess.TimeoutExpired:
        raise RuntimeError("YouTube didn't answer within 3 minutes. The phone's internet is very slow right now "
                           "(a download or Kodi's library scan may be using it). Try again in a while.")
    cookies_used(cmd, p.stderr)
    if p.returncode != 0:
        raise RuntimeError(explain(p.stderr))
    data = json.loads(p.stdout)
    entries = data.get("entries") or [data]
    out = []
    for e in entries:
        vid = e.get("id")
        if not vid:
            continue
        url = e.get("url") or e.get("webpage_url") or "https://www.youtube.com/watch?v=%s" % vid
        if not url.startswith("http"):
            url = "https://www.youtube.com/watch?v=%s" % vid
        out.append({"id": vid, "url": url, "title": e.get("title") or vid,
                    "channel": e.get("channel") or e.get("uploader") or "",
                    "duration": e.get("duration") or 0})
    return out


# ---------- queue ----------
LOCK = threading.Lock()
WAKE = threading.Event()
JOBS = []
CURRENT = {"proc": None, "id": None}
EXTRA = {}  # 2.4.12: videos started by hand beside the queue's: {job id: process}


def proc_of(jid):
    """The yt-dlp process running a job, whether the queue started it or Start now did."""
    if CURRENT["id"] == jid and CURRENT["proc"]:
        return CURRENT["proc"]
    return EXTRA.get(jid)


def save_jobs():
    os.makedirs(CONF, exist_ok=True)
    tmp = JOBS_FILE + ".tmp"
    with open(tmp, "w") as f:
        json.dump(JOBS, f, indent=1)
    os.replace(tmp, JOBS_FILE)


def load_jobs():
    try:
        with open(JOBS_FILE) as f:
            JOBS.extend(json.load(f))
    except (OSError, ValueError):
        return
    drop_previews()
    for j in JOBS:
        if j["state"] in ("downloading", "copying"):
            j["state"] = "queued"  # helper was stopped part way: start that one again


def trailer(video):
    """A trailer for the TV: fetched at 720p into Download/Trailers (nothing sorts from there), one kept at a time.
    Asked again and again until it says done."""
    if not re.match(r"^[\w-]{11}$", video or ""):
        return {"error": "that isn't a YouTube video"}
    url = "https://www.youtube.com/watch?v=" + video
    with LOCK:
        job = next((j for j in JOBS if j.get("trailer") and j["url"] == url), None)
        ready = job and job["state"] == "done" and os.path.exists(os.path.join(TRAILERS, job["file"]))
        if job and (ready or job["state"] in ("queued", "downloading", "copying")):
            return _trailer_view(job)
        JOBS[:] = [j for j in JOBS if not (j.get("trailer") and j["state"] in ("done", "failed", "cancelled"))]
        for name in os.listdir(TRAILERS) if os.path.isdir(TRAILERS) else []:
            try:
                os.remove(os.path.join(TRAILERS, name))
            except OSError:
                pass
        job = {"id": "%d%03d" % (time.time(), len(JOBS) % 1000), "url": url, "title": "Trailer", "state": "downloading",
               "pct": 0.0, "speed": "", "eta": "", "file": "", "error": "", "quality": "720", "trailer": True,
               "added": time.strftime("%Y-%m-%d %H:%M")}  # "downloading": it doesn't wait behind the queue
        JOBS.append(job)
        save_jobs()
    threading.Thread(target=run_extra, args=(job,), daemon=True).start()
    return _trailer_view(job)


def preview(url, title=""):
    """A song's sound to listen to first (Download/Previews). Asked again and again until it says done."""
    m = PREVIEW_RE.match(url or "")
    if m:
        url = "https://www.youtube.com/watch?v=" + m.group(1)
    elif not from_there(url):
        return {"error": "that isn't a song that can be played first"}
    with LOCK:
        job = next((j for j in JOBS if j.get("preview") and j["url"] == url), None)
        if job:
            if job["state"] in ("downloading", "copying") or (
                    job["state"] == "done" and os.path.exists(os.path.join(PREVIEWS, job["file"]))):
                return _preview_view(job)
            JOBS.remove(job)
            if job["state"] == "failed":  # said once; the next press tries afresh
                save_jobs()
                return _preview_view(job)
        job = new_preview(url, title)
    threading.Thread(target=run_extra, args=(job,), daemon=True).start()
    return _preview_view(job)


def new_preview(url, title):
    quality = "preview"  # YouTube's is set in job_cmd
    if from_there(url):
        quality = "saver" if "saver" in SONGS_FROM.QUALITIES else list(SONGS_FROM.QUALITIES)[-1]
    job = {"id": "%d%03dp" % (time.time(), len(JOBS) % 1000), "url": url, "title": title or "Preview",
           "state": "downloading", "pct": 0.0, "speed": "", "eta": "", "file": "", "error": "",
           "quality": quality, "preview": True, "added": time.strftime("%Y-%m-%d %H:%M")}
    JOBS.append(job)
    save_jobs()
    return job


def _preview_view(job):
    return {"state": job["state"], "pct": job["pct"], "error": job["error"],
            "path": "Previews/" + job["file"] if job["state"] == "done" else ""}


def prune_previews(newest):
    """Only the newest few stay, with a .nomedia so the phone's music apps don't list them."""
    try:
        open(os.path.join(PREVIEWS, ".nomedia"), "a").close()
        names = [n for n in os.listdir(PREVIEWS) if not n.startswith(".")]
        names.sort(key=lambda n: (n == newest, os.path.getmtime(os.path.join(PREVIEWS, n))), reverse=True)
        for name in names[PREVIEW_KEEP:]:
            os.remove(os.path.join(PREVIEWS, name))
    except OSError as e:
        log("previews: %s" % e)


def job_key(job):
    """The job's own folder in TMP; a preview never shares a download's."""
    return video_key(job["url"]) + ("-preview" if job.get("preview") else "")


def drop_previews():
    for j in [j for j in JOBS if j.get("preview")]:  # after a restart nobody is waiting for it
        drop_job_files(j)
        JOBS.remove(j)


def preview_cmd(job):
    """The sound only, about 130 kbps; a very long one would use too much data."""
    return base_cmd() + [
        "--no-playlist", "--newline", "--quiet", "--progress", "--no-simulate", "--no-mtime",
        "-f", "140/bestaudio[ext=m4a]/bestaudio", "--max-filesize", "30M", "--socket-timeout", "30",
        "-P", job_dir(job), "-o", "%(id)s.%(ext)s", "--print", "after_move:KSFILE %(filepath)s", job["url"]]


def preview_failed(job, err):
    """No queueing again and no other place: press Play again."""
    job["state"] = "failed"
    job["error"] = (re.sub(r"^ERROR: ", "", err.strip()[-200:]) if from_there(job["url"]) else
                    explain(err) if err.strip() else "it's too long to listen to first")
    drop_job_files(job)
    log("preview failed: %s - %s" % (job["url"], job["error"]))


def stream(video):
    """The address of a trailer's picture-and-sound file, to play without downloading it (YouTube has only 360p
    like that). The app passes it on to the TV: YouTube answers only the phone that asked."""
    if not re.match(r"^[\w-]{11}$", video or ""):
        return {"error": "that isn't a YouTube video"}
    cmd = base_cmd() + ["-f", "18/b[vcodec!=none][acodec!=none][protocol^=http]", "-J",
                        "https://www.youtube.com/watch?v=" + video]
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=90)
    except subprocess.TimeoutExpired:
        return {"error": "YouTube didn't answer"}
    cookies_used(cmd, p.stderr)
    if p.returncode != 0:
        return {"error": explain(p.stderr)}
    info = json.loads(p.stdout)
    return {"url": info["url"], "agent": (info.get("http_headers") or {}).get("User-Agent", "")}


def _trailer_view(job):
    return {"state": job["state"], "pct": job["pct"], "error": job["error"],
            "path": "Trailers/" + job["file"] if job["state"] == "done" else ""}


def add_job(url, title="", quality=None, tags=None):
    with LOCK:
        for j in JOBS:
            if j["url"] == url and j["state"] in ("queued", "downloading", "paused") and not j.get("preview"):
                return j
        chosen = settings()
        if from_soundcloud(url):
            quality = chosen["soundcloud"]
        elif from_there(url):
            quality = chosen["direct"]
        elif tags and quality == "audio":  # a song: its own setting, the videos' one is left alone
            quality = chosen["song"]
        elif quality not in QUALITIES:
            quality = chosen["quality"]
        job = {"id": "%d%03d" % (time.time(), len(JOBS) % 1000), "url": url, "title": title or url,
               "state": "queued", "pct": 0.0, "speed": "", "eta": "", "file": "", "error": "",
               "quality": quality,
               "added": time.strftime("%Y-%m-%d %H:%M")}
        if isinstance(tags, dict):
            job["tags"] = tags
        JOBS.append(job)
        save_jobs()
    WAKE.set()
    return job


TRANSIENT_RE = re.compile(r"Did not get any data blocks|timed out|Connection reset|Connection aborted|"
                          r"Temporary failure|Network is unreachable|IncompleteRead|HTTP Error 5\d\d|"
                          r"Remote end closed|EOF occurred", re.I)
PROG_RE = re.compile(r"^KSPROG\s*(.*)$")


def parse_progress(line):
    """KSPROG percent|speed|eta|fragment|fragments|bytes -> (pct or None, speed, eta, bytes).
    Videos YouTube sends in pieces (HLS) often have no percent: it comes from the pieces then."""
    f = (line.split(" ", 1)[1] if " " in line else "").split("|")
    f += [""] * (6 - len(f))
    num = lambda x: float(x) if re.match(r"^\d+(\.\d+)?$", (x or "").strip()) else None
    pct = num(f[0].strip().rstrip("%"))
    idx, cnt = num(f[3]), num(f[4])
    if pct is None and idx and cnt:
        pct = min(100.0, 100.0 * idx / cnt)
    clean = lambda x: "" if x.strip() in ("NA", "N/A", "Unknown", "None") else x.strip()
    return pct, clean(f[1]), clean(f[2]), num(f[5])


# ---------- 0.1.16: each video downloads in its own folder in TMP, so removing it can delete its part ----------
def video_key(url):
    """The folder name for one video: its YouTube id, or a short hash of any other link."""
    m = re.search(r"(?:[?&]v=|youtu\.be/|/shorts/|/live/|/embed/)([\w-]{11})", url or "")
    if m:
        return m.group(1)
    import hashlib
    return hashlib.sha1((url or "").encode("utf-8")).hexdigest()[:12]


def job_dir(job):
    return os.path.join(TMP, job_key(job))


def drop_job_files(job):
    """Delete what an unfinished download left behind (its folder in TMP)."""
    shutil.rmtree(job_dir(job), ignore_errors=True)


LEFT_RE = re.compile(r"^(.*?)(?:\.f[\w-]+)?\.[A-Za-z0-9]{2,4}(?:\.part(?:-Frag\d+)?|\.ytdl|\.temp)*$")


def _norm(name):
    return re.sub(r"[\W_]+", "", name, flags=re.UNICODE).lower()


def _loose_stem(name):
    m = LEFT_RE.match(name)
    return m.group(1) if m else name


def adopt_leftovers(job):
    """Before 0.1.16 every download went straight into TMP: when the same video is downloaded again, move its
    loose files into its own folder so yt-dlp carries on from them instead of starting over."""
    want = _norm(job.get("title") or "")
    if not want or not os.path.isdir(TMP):
        return
    for n in os.listdir(TMP):
        p = os.path.join(TMP, n)
        if os.path.isfile(p) and _norm(_loose_stem(n)) == want:
            os.makedirs(job_dir(job), exist_ok=True)
            os.replace(p, os.path.join(job_dir(job), n))


def leftovers():
    """Half-finished downloads in TMP that no download on the list owns: old loose files (grouped by video)
    and folders of downloads that were removed. [{key, name, mb, url?}]"""
    if not os.path.isdir(TMP):
        return []
    with LOCK:
        busy = {job_key(j) for j in JOBS if j["state"] in ("queued", "downloading", "paused", "copying")}
    out, loose = [], {}
    for n in sorted(os.listdir(TMP)):
        p = os.path.join(TMP, n)
        if os.path.isdir(p):
            if n in busy:
                continue
            size = sum(os.path.getsize(os.path.join(r, f)) for r, _, fs in os.walk(p) for f in fs)
            item = {"key": "dir:" + n, "name": n, "mb": round(size / 1e6, 1)}
            try:
                with open(os.path.join(p, "job.json")) as f:
                    info = json.load(f)
                item["name"], item["url"] = info.get("title") or n, info["url"]
            except (OSError, ValueError, KeyError):
                pass
            out.append(item)
        elif os.path.isfile(p):
            stem = _loose_stem(n)
            loose.setdefault(stem, 0)
            loose[stem] += os.path.getsize(p)
    out += [{"key": "file:" + stem, "name": stem, "mb": round(size / 1e6, 1)} for stem, size in loose.items()]
    return out


def delete_leftover(key):
    item = next((i for i in leftovers() if i["key"] == key), None)
    if not item:
        return False
    if key.startswith("dir:"):
        shutil.rmtree(os.path.join(TMP, key[4:]), ignore_errors=True)
    else:
        for n in os.listdir(TMP):
            p = os.path.join(TMP, n)
            if os.path.isfile(p) and _loose_stem(n) == key[5:]:
                os.remove(p)
    log("deleted half-finished download: %s" % item["name"])
    return True


def move_job(job_id, to):
    """Reorder the YouTube queue: to = top / up / down / bottom, among the ones not finished."""
    with LOCK:
        live = [j for j in JOBS if j["state"] in ("queued", "downloading", "paused")]
        job = next((j for j in live if j["id"] == job_id), None)
        if not job or to not in ("top", "up", "down", "bottom"):
            return False
        i = live.index(job)
        live.pop(i)
        live.insert({"top": 0, "up": max(i - 1, 0), "down": i + 1, "bottom": len(live)}[to], job)
        it = iter(live)
        JOBS[:] = [next(it) if j["state"] in ("queued", "downloading", "paused") else j for j in JOBS]
        save_jobs()
    WAKE.set()
    return True


def quick_song(job):
    """A standard song's first try: YouTube gives the plain 130 kbps sound without its JavaScript being worked through,
    which takes the phone 15 to 25 seconds a song (more with several at once). When that fails: job["full"], everything."""
    return place_of(job) == "song" and job.get("quality") in ("song", "song_mp3") and not (job.get("full") or job.get("preview"))


def job_cmd(job):
    if from_there(job["url"]):
        python = json.loads(os.environ["YT_DLP_CMD"])[0] if os.environ.get("YT_DLP_CMD") else sys.executable
        return [python, os.path.abspath(SONGS_FROM.__file__), "get", job["url"], job.get("quality") or "", job_dir(job),
                ffmpeg() or "ffmpeg"]
    url = job["url"]
    if job.get("preview"):
        return preview_cmd(job)
    if from_soundcloud(url):  # the best stream as it is (never a preview), no cookies, nothing re-encoded
        return base_cmd(True) + [
            "--no-playlist", "--newline", "--quiet", "--progress", "--no-simulate",
            "-f", SC_QUALITIES.get(job.get("quality"), SC_QUALITIES["sc_best"])[1], "-x", "--audio-format", "best",
            "--match-filters", "duration>=?45", "--windows-filenames", "--trim-filenames", "180", "--no-mtime",
            "--retries", "15", "--fragment-retries", "30", "--socket-timeout", "30",
            "-P", job_dir(job), "-o", "%(title)s.%(ext)s",
            "--progress-template", "download:KSPROG %(progress._percent_str)s|%(progress._speed_str)s|%(progress._eta_str)s"
                                   "|%(progress.fragment_index)s|%(progress.fragment_count)s|%(progress.downloaded_bytes)s",
            "--print", "before_dl:KSTITLE %(title)s", "--print", "after_move:KSFILE %(filepath)s",
            "--embed-metadata", url,
        ]
    if job.get("quality") == "song_premium":  # only YouTube Music's own address has the Premium sound
        url = url.replace("https://www.youtube.com/", "https://music.youtube.com/")
    how = quality_args(job.get("quality"))
    if quick_song(job):
        how = ["-f", "140"] + how[2:]  # that same sound or nothing
    return base_cmd(quick_song(job)) + [
        "--no-playlist", "--newline", "--quiet", "--progress", "--no-simulate",
    ] + how + [
        "--windows-filenames", "--trim-filenames", "180", "--no-mtime",
        # The hotspot / mobile data drops out now and then ("Did not get any data blocks"):
        # keep retrying pieces instead of failing the whole video.
        "--retries", "15", "--fragment-retries", "30", "--retry-sleep", "fragment:exp=1:30",
        "--socket-timeout", "30",
        # 2.4.18: faster: pieces of a video fetched 4 at a time, and in 10 MB requests (YouTube slows one long request)
        "--concurrent-fragments", "4", "--http-chunk-size", "10M",
        # Whole download (and the final merge) happens in TMP, outside the share; publish() then
        # copies it in under a hidden name and renames it, so Sortovia never sees half a file.
        "-P", job_dir(job), "-o", "%(title)s.%(ext)s",
        "--progress-template", "download:KSPROG %(progress._percent_str)s|%(progress._speed_str)s|%(progress._eta_str)s"
                               "|%(progress.fragment_index)s|%(progress.fragment_count)s|%(progress.downloaded_bytes)s",
        "--print", "before_dl:KSTITLE %(title)s",
        "--print", "after_move:KSFILE %(filepath)s",
        "--print", "after_move:KSMETA %(.{" + ",".join(META_FIELDS) + "})j",
        "--embed-metadata",  # channel, upload date and link go into the file itself too
        url,
    ]


# Seconds a download may say nothing before it's stopped and tried again, or it would keep its place for ever.
# Longer for a video: its pieces are asked for again up to 30 times, and joining a big one takes a while.
SILENT_MOST = {"direct": 900, "song": 900, "soundcloud": 900, "quality": 2700}


def stop_when_silent(proc, heard, most):
    """Ends proc when nothing was heard for that long (time.monotonic stands still while the phone sleeps)."""
    while proc.poll() is None:
        if time.monotonic() - heard["last"] > most:
            heard["hung"] = True
            proc.kill()
            return
        time.sleep(min(5, most / 4))


def run_job(job, extra=False):
    os.makedirs(OUT, exist_ok=True)
    os.makedirs(TMP, exist_ok=True)
    adopt_leftovers(job)
    os.makedirs(job_dir(job), exist_ok=True)
    try:
        with open(os.path.join(job_dir(job), "job.json"), "w") as f:
            json.dump({"url": job["url"], "title": job.get("title") or "", "quality": job.get("quality")}, f)
    except OSError:
        pass
    cmd = job_cmd(job)
    log("downloading %s (%s)" % (job.get("title") or "", job["url"]))
    place, began = place_of(job), time.monotonic()
    step = lambda what: log("%s %s: %s after %d s" % (place, job["id"], what, time.monotonic() - began))
    heard = {"last": began, "hung": False}
    proc =subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, bufsize=1)
    if extra:
        EXTRA[job["id"]] = proc
    else:
        CURRENT["proc"], CURRENT["id"] = proc, job["id"]
    err_lines = []
    t = threading.Thread(target=lambda: err_lines.extend(proc.stderr), daemon=True)
    t.start()
    threading.Thread(target=stop_when_silent, args=(proc, heard, SILENT_MOST[place]), daemon=True).start()
    part = 0
    last_pct = -1.0
    for line in proc.stdout:
        heard["last"] = time.monotonic()
        line = line.strip()
        if line.startswith(("KSTITLE ", "KSFILE ")):
            step("found" if line.startswith("KSTITLE ") else "downloaded")
        m = PROG_RE.match(line)
        with LOCK:
            if m:
                pct, speed, eta, got = parse_progress(line)
                if pct is not None:
                    if pct < last_pct - 50:
                        part += 1  # video done, now the sound track
                    last_pct = pct
                    job["pct"] = pct
                job["speed"], job["eta"] = speed, eta
                if got:
                    job["mb"] = round(got / 1e6, 1)
                job["part"] = part + 1
            elif line.startswith("KSTITLE "):
                job["title"] = line[8:]
            elif line.startswith("KSFILE "):
                job["file"] = line[7:]
            elif line.startswith("KSTAGS "):  # the exact tags; what the playlist said is kept
                try:
                    job["tags"] = dict(json.loads(line[7:]), **dict((k, v) for k, v in (job.get("tags") or {}).items() if v or k == "lyrics"))
                except ValueError:
                    pass
            elif line.startswith("KSMETA "):
                try:
                    job["meta"] = trim_meta(json.loads(line[7:]))
                except ValueError:
                    pass
    proc.wait()
    cookies_used(cmd, "".join(err_lines), proc.returncode == 0)
    t.join(5)
    with LOCK:
        if extra:
            EXTRA.pop(job["id"], None)
        else:
            CURRENT["proc"] = CURRENT["id"] = None
        if job["state"] == "cancelled":  # removed while it ran: its part goes too
            drop_job_files(job)
            if job in JOBS:
                JOBS.remove(job)
        if job["state"] in ("cancelled", "paused") or job["state"] == "queued" and proc.returncode != 0:
            pass  # (queued: Start now put another one ahead of it; it carries on later)
        elif proc.returncode == 0 and job["file"]:
            job["state"], job["eta"], job["speed"] = "copying", "", ""
    if job["state"] == "copying":
        try:
            if job.get("preview"):
                name = publish(job["file"], PREVIEWS)
                prune_previews(name)
            elif job.get("tags"):
                name = publish(tag_song(job["file"], job["tags"], source_of(job), job["url"]))
            else:
                if not job.get("trailer"):
                    tag_plain(job["file"], job.get("meta") or {})
                name = publish(job["file"], TRAILERS if job.get("trailer") else None)
            drop_job_files(job)  # (only job.json and leftovers by now)
            with LOCK:
                job["state"], job["pct"], job["file"] = "done", 100.0, name
                job["finished"] = time.strftime("%Y-%m-%d %H:%M")  # 2.1.2: shown in its details
                if job.get("meta"):
                    remember_meta(name, job["meta"])
                remember_protected(job["url"], False)
            log("done: %s" % name)
            step("finished")
        except OSError as e:
            with LOCK:
                job["state"], job["error"] = "failed", explain(str(e)) or "couldn't copy into Download/YouTube"
    with LOCK:
        if job["state"] in ("done", "failed", "cancelled", "paused", "queued"):
            pass
        else:
            err = "".join(err_lines) + ("\nERROR: timed out: it stopped answering" if heard["hung"] else "")
            step("stopped answering" if heard["hung"] else "gave up")
            if job.get("preview"):
                preview_failed(job, err)
            elif TRANSIENT_RE.search(err) and job.get("tries", 0) < 3:
                # a dropped connection: try again by itself (the part already downloaded is kept)
                job["tries"] = job.get("tries", 0) + 1
                job["state"], job["error"] = "queued", ""
                log("connection dropped, trying again (%d of 3): %s" % (job["tries"], job["url"]))
                WAKE.set()
            elif quick_song(job):
                job["full"], job["state"], job["error"] = True, "queued", ""
                log("song %s: not that way (%s), now with YouTube's JavaScript and the sign-in" % (job["id"], explain(err)))
                WAKE.set()
            elif from_there(job["url"]) or has_next_best(job, err):
                job["state"], job["error"] = "copying", ""  # shown as busy while the next best is searched, below
            else:
                job["state"], job["error"] = "failed", sc_explain(err) if from_soundcloud(job["url"]) else explain(err)
                log("failed:%s - %s" % (job["url"], job["error"]))
        save_jobs()
    if job["state"] == "copying":
        song_elsewhere(job, "".join(err_lines).strip() or "ERROR: timed out: it stopped answering" * heard["hung"])


# >>> songmatch
OTHER_TAKES = ("live", "cover", "remix", "karaoke", "instrumental", "sped up", "slowed", "nightcore", "reverb",
               "acoustic", "8d", "reaction", "tutorial", "lesson")
# Uploads on SoundCloud that are some other version, unless the song asked for says so itself
SC_TAKES = ("vip", "bootleg", "flip", "mashup", "edit", "rework", "remake", "preview", "snippet", "teaser")
UNSPACED = re.compile(r"[\u0e00-\u0e7f\u3040-\u30ff\u3400-\u9fff\uac00-\ud7af]")  # written without spaces
_CREDITS = re.compile(r"\s*(?:[/;,&]|\s(?:feat\.?|ft\.?|featuring|and|x|vs\.?)\s)\s*", re.I)
_EXTRA = re.compile(r"\s*(?:[(\[][^)\]]*\b(?:remaster(?:ed)?|feat\.?|ft\.|with|version|edit|mono|stereo)\b[^)\]]*[)\]]"
                    r"|-\s*(?:\d{4}\s*)?remaster(?:ed)?(?:\s*\d{4})?$)", re.I)
# "- Original Mix" and a "feat. X" outside brackets, which names rarely repeat either
_TAIL = re.compile(r"\s+-\s+(?:original(?: mix)?|radio edit|(?:album|single) version)\s*$", re.I)
_FEAT = re.compile(r"\s+(?:feat\.|ft\.|featuring\s)\s*(?:(?!\s-\s)[^(\[])+", re.I)
_BRACKETS = re.compile(r"\([^()]*\)|\[[^\[\]]*\]")
_UPLOAD_WORDS = ("and", "official", "music", "video", "audio", "lyrics", "lyric", "visualizer", "visualiser", "clip", "hd",
                 "hq", "4k", "mv", "explicit", "clean", "original", "mix", "free", "download", "out", "now", "topic")
_LETTERS = {"\u00e6": "ae", "\u0153": "oe", "\u00f8": "o", "\u0142": "l", "\u0111": "d", "\u00f0": "d", "\u00fe": "th",
            "\u0131": "i"}


def bare_title(title):
    """Without "(Remastered 2011)", "feat." and the like."""
    return _FEAT.sub("", _TAIL.sub("", _EXTRA.sub("", title or ""))).strip() or title or ""


def name_words(text):
    """The words to compare by: no accents, apostrophes or signs, and A$AP, P!nk and M.I.A. as they are said."""
    text = unicodedata.normalize("NFKD", (text or "").casefold())
    text = unicodedata.normalize("NFC", re.sub(r"[\u0300-\u036f]", "", text))
    text = "".join(_LETTERS.get(c, c) for c in text)
    text = re.sub(r"['\u2019\u2018`]", "", text).replace("&", " and ")
    text = re.sub(r"\$(?=[a-z])|(?<=[a-z])\$", "s", text)
    text = re.sub(r"(?<=[a-z])!(?=[a-z])", "i", text)
    text = re.sub(r"(?<=[a-z])0(?=[a-z])", "o", text)
    text = re.sub(r"\b(?:[^\W\d_]\.){2,}", lambda m: m.group().replace(".", "") + " ", text)
    return ["part" if w == "pt" else w for w in re.findall(r"[^\W_]+", text)]


def found_words(text, wanted):
    """Which of these words the text has, also when it joins or splits them ("Tape Cut", "tapecut")."""
    have = name_words(text)
    single, whole = set(have), " ".join(have)
    joined = set("".join(have[i:i + n]) for n in (2, 3) for i in range(len(have) - n + 1))
    got = [w in single or w in joined or bool(UNSPACED.search(w)) and w in whole for w in wanted]
    for n in (2, 3):
        for i in range(len(wanted) - n + 1):
            if "".join(wanted[i:i + n]) in single:
                got[i:i + n] = [True] * n
    return got


def holds(text, wanted):
    """The text has every word of the name. "and" may be missing."""
    every = name_words(wanted)
    every = [w for w in every if w not in ("and", "n")] or every
    return bool(every) and all(found_words(text, every))


def longer_title(text, song, channel=""):
    """The title found says more than the song's: "Run Into The Light" for "Into Light". What's in brackets, the
    artists and "Official Video" don't count."""
    bare = lambda s: _BRACKETS.sub(" ", bare_title(s)).strip() or s or ""
    title = bare(song.get("title"))
    known = "%s %s %s" % (song.get("title") or "", song.get("artist") or "", channel)
    parts = [p for p in re.split(r"\s[-\u2013\u2014|~]\s|:\s|\|", bare(text)) if holds(p, title)] or [bare(text)]
    for part in parts:
        extra = [w for w in name_words(part) if w not in _UPLOAD_WORDS]
        if all(found_words(known, extra)):
            return False
    return True


def artists_of(credit):
    """Each artist of "A, B & C" once, in order."""
    out, seen = [], set()
    for name in _CREDITS.split(credit or ""):
        if name.strip() and name.strip().lower() not in seen:
            seen.add(name.strip().lower())
            out.append(name.strip())
    return out


def _edits(a, b):
    """How many letters differ between two words."""
    row = list(range(len(b) + 1))
    for i, x in enumerate(a):
        last, row[0] = row[0], i + 1
        for j, y in enumerate(b):
            last, row[j + 1] = row[j + 1], min(row[j + 1] + 1, row[j] + 1, last + (x != y))
    return row[-1]


def _misspelled(name, other):
    """Two joined names that differ by a letter, or by two in a long one. Numbers have to be the same."""
    most = 2 if len(name) >= 12 else 1 if len(name) >= 6 else 0
    return bool(most) and abs(len(name) - len(other)) <= most and _edits(name, other) <= most \
        and re.findall(r"\d", name) == re.findall(r"\d", other)


def _halves(name):
    """"Capone" and "Noreaga" of "Capone-N-Noreaga"."""
    parts = re.split(r"[\s-]+['\u2019]?n['\u2019]?[\s-]+", name, flags=re.I)
    return [p for p in parts if len(p) >= 4] if len(parts) > 1 else []


def credited(text, credit):
    """2: the text names one of the artists. 1: nearly, half of a "-N-" name or a misspelling. 0: none of them."""
    names = artists_of(credit)
    if any(holds(text, re.sub(r"(?i)^the\s+(?=\S)", "", n)) for n in names):
        return 2
    have = name_words(text)
    for name in names:
        if any(holds(text, half) for half in _halves(name)):
            return 1
        size, plain = len(name_words(name)), "".join(name_words(name))
        if any(_misspelled(plain, "".join(have[i:i + n])) for n in range(max(1, size - 1), size + 2)
               for i in range(len(have) - n + 1)):
            return 1
    return 0


def other_take(text, song, takes=OTHER_TAKES):
    """A live, cover, remix... that wasn't asked for."""
    said = " %s " % " ".join(name_words(text))
    asked = " %s " % " ".join(name_words("%s %s" % (song.get("title") or "", song.get("artist") or "")))
    return any(" %s " % w in said and " %s " % w not in asked for w in takes)


def song_queries(song, title=""):
    """What to search for, exact first: every artist (three at most) and the title, then the first two one by one,
    then the title alone when the length can tell it apart."""
    title, names = title or bare_title(song.get("title")), artists_of(song.get("artist"))
    asked = [" ".join(names[:3])] + names[:2] + ([""] if song.get("length") or not names else [])
    out = []
    for who in asked:
        q = ("%s %s" % (who, title)).strip()
        if q and q not in out:
            out.append(q)
    return out
# <<< songmatch


def own_account(channel, song):
    """SoundCloud: the artist's own account. A stranger's upload may be a cover, so it's never taken unasked."""
    return name_words(channel) in [name_words(a) for a in artists_of(song.get("artist"))]


def same_song(video, song):
    """Surely this song: its title, artist and length, and not a live take or the like. As the add-on's pick_youtube."""
    name, channel = video.get("title") or "", video.get("channel") or ""
    by = credited("%s %s" % (name, channel), song.get("artist"))
    if not by or not holds(name, bare_title(song.get("title"))) or other_take(name, song) or longer_title(name, song, channel) \
            or from_soundcloud(video.get("url")) and (other_take(name, song, SC_TAKES) or not own_account(channel, song)):
        return False
    if video.get("duration") and song.get("length"):
        return abs(video["duration"] - song["length"]) <= (7 if by == 2 else 3)
    return by == 2 and channel.endswith("- Topic")


def playlist_name(theirs, credit):
    """An album artist from elsewhere, spelled as the playlist does: "Capone-N-Noreaga", not "Capone"."""
    said = "".join(name_words(theirs))
    if not said or said == "".join(name_words(credit)):
        return credit if said else ""
    for name in artists_of(credit):
        plain = "".join(name_words(name))
        if said == plain or _misspelled(plain, said) or said in ["".join(name_words(h)) for h in _halves(name)]:
            return name
    return theirs


NEXT_MOST = 6  # how many versions of a song are tried before it's failed
NOT_THE_SONG = re.compile(r"No space left|not a bot|Sign in to confirm", re.I)  # another version wouldn't help


def has_next_best(job, err):
    """A song with a title and an artist can be looked for again (without a length, only a sure match is
    taken); anything else just fails."""
    tags = job.get("tags") or {}
    return bool(tags.get("title") and tags.get("artist")) and not NOT_THE_SONG.search(err)


def try_next(jid):
    """Asked for on a failed song: the thread looking for its next best version, or None."""
    with LOCK:
        job = next((j for j in JOBS if j["id"] == jid and j["state"] == "failed"), None)
        if not job or not has_next_best(job, ""):
            return None
        err = job.get("error") or ""
        job["state"], job["error"] = "copying", ""

    def look():
        song_elsewhere(job, err)
        with LOCK:
            if job["state"] == "failed":
                job["error"] = "no other version of this song was found"
                save_jobs()
        WAKE.set()

    t = threading.Thread(target=look, daemon=True)
    t.start()
    return t


def song_elsewhere(job, err):
    """A song its place couldn't give after all: the next best version not tried yet, else it's failed."""
    log("%s couldn't give %s: %s" % (source_of(job), job.get("title") or job["url"], err[-300:]))
    tags, hit = job.get("tags") or {}, None
    with LOCK:
        tried = job["tried"] = [u for u in job.get("tried") or [] if u != job["url"]] + [job["url"]]
        if is_protected(job["url"], err):
            remember_protected(job["url"])
        skip = set(tried + protected())
    places = [("YouTube Music", music_search), ("SoundCloud", soundcloud_search)]  # SoundCloud last
    if SONGS_FROM and not any(from_there(u) for u in tried):  # once it has failed there, not again
        places.insert(0, (SONGS_FROM.NAME, direct_songs))
    if tags.get("title") and tags.get("artist") and len(tried) <= NEXT_MOST:
        for name, search in places:
            try:
                for q in song_queries(tags):
                    hit = hit or next((v for v in search(q) if v["url"] not in skip and same_song(v, tags)), None)
                    if hit:
                        break
            except Exception as e:
                log("%s search failed: %s" % (name, e))
            if hit:
                break
    with LOCK:
        if job["state"] != "copying":  # removed or paused meanwhile
            pass
        elif hit:
            drop_job_files(job)
            quality = settings().get("direct" if from_there(hit["url"]) else
                                     "soundcloud" if from_soundcloud(hit["url"]) else "song")
            job.pop("full", None)
            job.update(url=hit["url"], quality=quality, state="queued", pct=0.0,
                       file="", error="", tries=0)
            log("taking it from %s instead: %s" % (source_of(job), hit["url"]))
        else:
            if from_there(job["url"]):
                why = re.sub(r"^ERROR: ", "", err[-300:]) or "%s didn't give the song" % SONGS_FROM.NAME
            else:
                why = sc_explain(err) if from_soundcloud(job["url"]) else explain(err)
            job["state"], job["error"] = "failed", why
            log("failed:%s - %s" % (job["url"], why))
        save_jobs()
    WAKE.set()


def plain_name(s):
    """A title or artist to compare by: no (brackets), " - Remastered" or punctuation."""
    return re.sub(r"[\W_]+", "", re.sub(r"\s*[(\[].*?[)\]]|\s-\s.*$", "", (s or "").lower()))


# The same code as the add-on's lyrics.py (a test holds them together)
# >>> lyrics
LYRICS_URL = "https://lrclib.net/api/search?"
LYRICS_SLACK = 3  # seconds two lengths of one song may differ: timed words have to fit the file


def lyrics_title(title):
    """A title to compare by. A remix or VIP stays another song; guests, "Official Video" and "Remastered" don't."""
    text = re.sub(r"(?i)[(\[]\s*(?:feat\.?|ft\.?|featuring|with|official|remaster)[^)\]]*[)\]]", " ", title or "")
    text = re.sub(r"(?i)\s(?:-\s[^-]*remaster.*|(?:feat\.|ft\.|featuring)\s.*)$", "", text)
    return "".join(re.findall(r"\w+", text.lower()))


def lyrics_artist(ours, theirs):
    """Their credit names our first artist, or is how ours begins."""
    a, b = (" %s " % " ".join(re.findall(r"\w+", (x or "").lower())) for x in (ours, theirs))
    return bool(a.strip() and b.strip()) and (a in b or a.startswith(b))


def find_lyrics(artists, title, length, timed=True):
    """The words, with their [mm:ss.xx] times when LRCLIB has them, else plain. artists: the names as a list, or
    the one credit. timed=False: without the times. "" unless artist, title and length all fit, and on any failure."""
    try:
        first, length = (artists or [""])[0], float(length or 0)
        want = lyrics_title(title)
        if not (first and want and length):
            return ""
        rows = []
        # A credit that wasn't a list is searched as it is, then by what is before its comma
        for who in [first] + ([first.split(",")[0]] if "," in first else []):
            url = LYRICS_URL + urllib.parse.urlencode({"track_name": title, "artist_name": who})
            req = urllib.request.Request(url, headers={"User-Agent": "Sortovia"})
            with urllib.request.urlopen(req, timeout=15) as r:
                got = json.loads(r.read(4 << 20).decode("utf-8", "replace"))
            rows = [x for x in (got if isinstance(got, list) else [])
                    if lyrics_title(x.get("trackName")) == want and lyrics_artist(who, x.get("artistName"))
                    and x.get("duration") and abs(x["duration"] - length) <= LYRICS_SLACK]
            if rows:
                break
        rows.sort(key=lambda x: (not x.get("syncedLyrics"), abs(x["duration"] - length)))
        for row in rows:
            synced, plain = row.get("syncedLyrics") or "", row.get("plainLyrics") or ""
            if not timed:
                synced, plain = "", plain or re.sub(r"(?m)^(?:\[[\d:.]+\] ?)+", "", synced)
            words = (synced or plain).strip()
            if words:
                return words[:30000]
    except Exception:
        pass
    return ""
# <<< lyrics


_JOINERS = ("and", "n", "feat", "ft", "featuring", "x", "vs", "with")


def artist_list(tags, *others):
    """Each artist by name, from the first list that says just what tags["artist"] says (the playlist's words win);
    [] when there's none. A credit is never cut at its commas: "Tyler, The Creator" is one name."""
    credit = name_words(tags.get("artist"))
    for names in (tags.get("artists"),) + others:
        if not isinstance(names, list):
            continue
        left, found = list(credit), []
        names = [n.strip() for n in names if isinstance(n, str) and n.strip()]
        for name in sorted(names, key=len, reverse=True):
            words = name_words(name)
            at = next((i for i in range(len(left) - len(words) + 1) if left[i:i + len(words)] == words), None)
            if not words or at is None:
                break
            found.append((at, name))
            left[at:at + len(words)] = [None] * len(words)
        else:
            if found and all(w is None or w in _JOINERS for w in left):
                return [name for _, name in sorted(found)]
    return []


def shown_artist(names):
    """"A, B & C"."""
    return " & ".join(x for x in (", ".join(names[:-1]), names[-1]) if x)


def write_tags(path, fields):
    """With mutagen, which keeps what's there and can give a field several values (ffmpeg can't): each artist by
    itself, MP3 as ID3v2.4. Only fields with a value are written. False when mutagen isn't there."""
    try:
        import mutagen
        from mutagen import flac, id3, mp4, oggopus
    except ImportError:
        return False
    ext = os.path.splitext(path)[1].lower()
    cover, kind = b"", ""
    if fields.get("cover"):
        with open(fields["cover"], "rb") as f:
            cover = f.read()
        kind = "image/png" if cover[:4] == b"\x89PNG" else "image/jpeg"
    get = lambda k: str(fields.get(k) or "")
    names, album_by, words = fields.get("artists") or [], get("albumartist"), get("lyrics")
    if ext == ".mp3":
        try:
            tag = id3.ID3(path)
        except id3.ID3NoHeaderError:
            tag = id3.ID3()
        for frame, key in (("TPE1", "artist"), ("TPE2", "albumartist"), ("TIT2", "title"), ("TALB", "album"),
                           ("TDRC", "date"), ("TRCK", "track"), ("TPOS", "disc"), ("TSRC", "isrc")):
            if get(key):
                tag.setall(frame, [getattr(id3, frame)(encoding=3, text=[get(key)])])
        for desc, value in (("ARTISTS", names), ("ALBUMARTISTS", [album_by] if album_by else [])):
            if value:
                tag.setall("TXXX:" + desc, [id3.TXXX(encoding=3, desc=desc, text=value)])
        if get("comment"):  # ffmpeg's is a TXXX:comment, which Kodi doesn't read
            tag.delall("TXXX:comment")
            tag.delall("COMM")
            tag.add(id3.COMM(encoding=3, lang="eng", desc="", text=[get("comment")]))
        if get("url"):
            tag.setall("WOAS", [id3.WOAS(url=get("url"))])
        if words:
            for extra in [x for x in tag.getall("TXXX") if x.desc.lower() == "lyrics"]:
                tag.delall(extra.HashKey)
            tag.setall("USLT", [id3.USLT(encoding=3, lang="eng", desc="", text=words)])
        if cover:
            tag.setall("APIC", [id3.APIC(encoding=3, mime=kind, type=3, desc="", data=cover)])
        tag.save(path, v2_version=4)
        return True
    f = {".flac": flac.FLAC, ".opus": oggopus.OggOpus, ".m4a": mp4.MP4}.get(ext)
    if not f:
        return False
    f = f(path)
    if f.tags is None:
        f.add_tags()
    if ext == ".m4a":
        for atom, key in (("\xa9ART", "artist"), ("aART", "albumartist"), ("\xa9nam", "title"), ("\xa9alb", "album"),
                          ("\xa9day", "date"), ("\xa9cmt", "comment"), ("\xa9lyr", "lyrics")):
            if get(key):
                f.tags[atom] = [get(key)]
        for atom, key in (("trkn", "track"), ("disk", "disc")):
            if get(key).isdigit():
                f.tags[atom] = [(int(get(key)), 0)]
        for name, value in (("ARTISTS", names), ("ALBUMARTISTS", [album_by] if album_by else []),
                            ("ISRC", [get("isrc")] if get("isrc") else []), ("URL", [get("url")] if get("url") else [])):
            if value:
                f.tags["----:com.apple.iTunes:" + name] = [mp4.MP4FreeForm(x.encode("utf-8")) for x in value]
        if cover:
            f.tags["covr"] = [mp4.MP4Cover(cover, imageformat=14 if kind == "image/png" else 13)]
    else:
        for name, key in (("artist", "artist"), ("albumartist", "albumartist"), ("title", "title"), ("album", "album"),
                          ("date", "date"), ("tracknumber", "track"), ("discnumber", "disc"), ("isrc", "isrc"),
                          ("comment", "comment"), ("website", "url"), ("lyrics", "lyrics")):
            if get(key):
                f.tags[name] = [get(key)]
        for name, value in (("artists", names), ("albumartists", [album_by] if album_by else [])):
            if value:
                f.tags[name] = value
        if "album_artist" in f.tags:  # ffmpeg's spelling, which would linger beside ALBUMARTIST
            del f.tags["album_artist"]
        if cover:
            picture = flac.Picture()
            picture.data, picture.mime, picture.type = cover, kind, 3
            if ext == ".flac":
                f.clear_pictures()
                f.add_picture(picture)
            else:
                f.tags["metadata_block_picture"] = [base64.b64encode(picture.write()).decode("ascii")]
    f.save()
    return True


def song_length(path, tags):
    """Seconds, from the file itself: timed lyrics have to fit what was downloaded."""
    try:
        import mutagen
        return mutagen.File(path).info.length
    except Exception:
        return tags.get("length") or 0


def song_lyrics(path, names, tags):
    """Words for a new download. Never fails it. tags["lyrics"]: False none, "plain" without times."""
    want = tags.get("lyrics", True)  # nothing said: an older add-on, which always got them
    if not want:
        return ""
    try:
        return find_lyrics(names or [tags.get("artist") or ""], tags.get("title") or "", song_length(path, tags),
                           timed=want != "plain")
    except Exception as e:
        log("song lyrics: %s" % e)
        return ""


def song_details(tags):
    """tags with the album, year, track number and cover filled in from Deezer's open catalogue (no key) where
    the playlist didn't have them. Only from the same song; tags unchanged when there's none."""
    names = artist_list(tags)
    several = re.search(r"[,;&]", tags.get("artist") or "")
    if tags.get("cover") and tags.get("year") and (names or not several):
        return tags
    plain = plain_name

    def ask(path):
        req = urllib.request.Request("https://api.deezer.com/" + path, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=10) as r:
            return json.loads(r.read(2 << 20).decode("utf-8", "replace"))
    try:
        isrc, length = str(tags.get("isrc") or ""), int(tags.get("length") or 0)
        found = ask("track/isrc:" + isrc) if re.match(r"[A-Z0-9]{12}$", isrc) else {}
        if not found.get("id"):
            artist = (names[0] if names else (tags.get("artist") or "").split(",")[0]).strip()  # to search with
            words ='artist:"%s" track:"%s"' % tuple(x.replace('"', "") for x in (
                artist, re.sub(r"\s*[(\[].*?[)\]]", "", tags.get("title") or "")))
            for t in ask("search?limit=10&q=" + urllib.parse.quote(words)).get("data") or []:
                if plain(t.get("title")) == plain(tags.get("title")) and plain((t.get("artist") or {}).get("name")) == plain(artist) \
                        and (not length or abs((t.get("duration") or 0) - length) <= 10):
                    found = ask("track/%d" % t["id"])
                    break
        theirs = artist_list(tags, [c.get("name") for c in found.get("contributors") or []])
        if theirs:
            tags = dict(tags, artists=theirs)
        album = found.get("album") or {}
        if not album.get("title") or tags.get("album") and plain(tags["album"]) != plain(album["title"]):
            return tags
        if several and album.get("id"):  # with guests: it may be on someone else's album
            tags = dict({"albumartist": (ask("album/%d" % album["id"]).get("artist") or {}).get("name")}, **tags)
        date = found.get("release_date") or ""
        return dict({"album": album["title"], "year": date[:4], "date": date, "track": found.get("track_position"),
                     "disc": found.get("disk_number"), "cover": album.get("cover_xl")}, **dict((k, v) for k, v in tags.items() if v))
    except Exception as e:
        log("song details: %s" % e)
        return tags


def fetch_cover(url, folder):
    """The album's picture as a file, or None."""
    if not re.match(r"https://", url or ""):
        return None
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=15) as r:
            data = r.read((5 << 20) + 1)
        kind = ".jpg" if data[:3] == b"\xff\xd8\xff" else ".png" if data[:4] == b"\x89PNG" else ""
        if not kind or len(data) > 5 << 20:
            return None
        path = os.path.join(folder, "cover" + kind)
        with open(path, "wb") as f:
            f.write(data)
        return path
    except Exception as e:
        log("song cover: %s" % e)
        return None


def album_artist(tags):
    """Whose album the song is on: Kodi lists an album whose songs don't say, and have guests, under Various Artists."""
    names, credit, theirs = artist_list(tags), tags.get("artist") or "", tags.get("albumartist") or ""
    if not (tags.get("album") or len(names) > 1):
        return ""
    if re.match(r"(?i)(various( artists)?|va)$", theirs):
        return theirs
    said = playlist_name(theirs, credit) if theirs else ""
    # Someone the song's own artists don't name doesn't get it: the playlist's artist does
    if said and said in (names or artists_of(credit) + [credit]):
        return said
    return names[0] if names else re.split(r"\s*(?:;|\s(?:feat\.?|ft\.?|featuring)\s)\s*", credit, flags=re.I)[0].strip()


def tag_song(path, tags, source="YouTube", url=""):
    """A song's sound, named "Artist - Title" and tagged. Auto move takes it from Download/YouTube to the Xbox's
    music by these tags. The comment says where it came from, so a better copy may replace it."""
    safe = lambda s: re.sub(r'[\\/:*?"<>|]+', "_", (s or "").strip()).strip(". ")[:80]
    tags = song_details(tags)
    names = artist_list(tags)
    artist = shown_artist(names) if names else tags.get("artist") or ""
    title, album = tags.get("title") or "", tags.get("album") or ""
    stem, ext = os.path.splitext(path)
    name = " - ".join(x for x in (safe(names[0] if names else artist), safe(title)) if x) or os.path.basename(stem)
    new = os.path.join(os.path.dirname(path), name + ext)
    cover = fetch_cover(tags.get("cover"), os.path.dirname(path)) if ext.lower() in (".m4a", ".mp3", ".flac", ".opus") else None
    start = [ffmpeg() or "ffmpeg", "-y", "-loglevel", "error", "-i", path]
    in_file = cover and ext.lower() != ".opus"  # ffmpeg can't put a picture in Opus
    art = ["-i", cover, "-map", "0:a", "-map", "1:v", "-disposition:v:0", "attached_pic"] if in_file else ["-map", "0"]
    cmd = ["-c", "copy"]
    date = str(tags.get("date") or "")
    fields = {"artist": artist, "title": title, "album": album, "albumartist": album_artist(tags),
              "date": date if date.startswith(str(tags.get("year") or "-")) else tags.get("year"),
              "track": tags.get("track"),
              "comment": "Sortovia: from " + source + (" (closest match)" if tags.get("closest") else "")}
    for key, value in (("artist", artist), ("title", title), ("album", album), ("album_artist", fields["albumartist"]),
                       ("date", fields["date"]), ("track", fields["track"]), ("comment", fields["comment"])):
        if value:
            # Opus keeps its tags with the sound, not with the file: written to the file, the video's own would stay
            cmd += ["-metadata:s:a:0" if ext.lower() == ".opus" else "-metadata", "%s=%s" % (key, value)]
    out = os.path.join(os.path.dirname(path), "tagged" + ext)
    run = lambda maps: subprocess.run(start + maps + cmd + [out], capture_output=True, timeout=300).returncode == 0
    done = run(art) or bool(in_file) and run(["-map", "0"])
    if done:
        os.replace(out, path)  # (else it goes in untagged: still the song)
    add_tags(path, dict(fields, artists=names, isrc=tags.get("isrc"), disc=tags.get("disc"), url=url, cover=cover,
                        lyrics=song_lyrics(path, names, tags)))
    if cover:
        os.remove(cover)
    ensure_id3(path)
    # Renamed, never "write the new name, delete the old": on the phone "LYK" and "Lyk" are one file, the song itself
    os.replace(path, new)
    return new


def add_tags(path, fields):
    """write_tags, where a failure leaves the song as it was."""
    try:
        if not write_tags(path, fields):
            log("tags: no mutagen here, so no artist list or lyrics")
    except Exception as e:
        log("tags: %s" % e)


def tag_plain(path, meta):
    """A sound download nobody gave tags for: YouTube Music's own list of artists and the words, when it says."""
    title, listed = meta.get("track"), meta.get("artists")
    if os.path.splitext(path)[1].lower() not in (".mp3", ".m4a", ".flac", ".opus"):
        return
    if title and listed:
        add_tags(path, {"artist": shown_artist(listed), "artists": listed, "title": title, "album": meta.get("album"),
                        "url": meta.get("webpage_url"), "lyrics": song_lyrics(path, listed, {"title": title})})
    ensure_id3(path)


def ensure_id3(path):
    """An MP3 never leaves without an ID3v2 tag: one with none gets its names from its ID3v1 tag, else from the
    file's name ("Artist - Title"). The ID3v1 tag stays where it is."""
    if os.path.splitext(path)[1].lower() != ".mp3":
        return
    temp = path + ".id3"
    try:
        with open(path, "rb") as f:
            if f.read(3) == b"ID3":
                return
            f.seek(max(0, os.path.getsize(path) - 128))
            old = f.read(128)
            artist, dash, title = os.path.splitext(os.path.basename(path))[0].partition(" - ")
            if not dash:
                artist, title = "", artist
            album = ""
            if len(old) == 128 and old[:3] == b"TAG":
                text = [old[a:a + 30].split(b"\0")[0].decode("latin-1").strip() for a in (3, 33, 63)]
                title, artist, album = text[0] or title, text[1] or artist, text[2]
            frames = b""
            for name, value in ((b"TIT2", title), (b"TPE1", artist), (b"TALB", album)):
                if value:
                    body = b"\x03" + value.encode("utf-8", "replace")
                    frames += name + _synchsafe(len(body)) + b"\0\0" + body
            f.seek(0)
            with open(temp, "wb") as out:
                out.write(b"ID3\x04\0\0" + _synchsafe(len(frames)) + frames)
                shutil.copyfileobj(f, out)
        os.replace(temp, path)
    except OSError as e:
        log("tags: %s" % e)
        if os.path.exists(temp):
            os.remove(temp)


def _synchsafe(n):
    return bytes((n >> shift) & 0x7f for shift in (21, 14, 7, 0))


PUBLISH = threading.Lock()  # one at a time: two songs of the same name must not pick the same free file name


def safe_name(name):
    """Kodi cuts a name on the phone off at ";" (the share doesn't encode it), then can't fetch the file."""
    return name.replace(";", ",")


def free_path(folder, name):
    """folder/name, or "name (2)"... when taken. Android ignores capitals in names, so they're ignored here."""
    taken = set(x.lower() for x in os.listdir(folder))
    stem, ext = os.path.splitext(name)
    final, n = name, 2
    while final.lower() in taken:
        final, n = "%s (%d)%s" % (stem, n, ext), n + 1
    return os.path.join(folder, final)


def sweep_names(settle=120):
    """Renames finished downloads whose names have a ";". Ones still being written are left for later."""
    for kind in ("YouTube",) + KINDS:
        busy = []
        found = list(os.walk(os.path.join(SHARE, kind)))
        for folder, dirs, files in found:
            if any(f.endswith((".part", ".aria2", ".ytdl")) and not f.startswith(".") for f in files):
                busy.append(folder)
        for folder, dirs, files in reversed(found):  # the deepest first, so a folder's path still holds
            for name in files + dirs:
                path = os.path.join(folder, name)
                if ";" not in name or name.startswith(".") or name.endswith((".part", ".aria2", ".ytdl")):
                    continue
                if any(b == path or b.startswith(path + os.sep) or b == folder and b != os.path.join(SHARE, kind)
                       for b in busy) or os.path.exists(path + ".aria2") or os.path.exists(path + ".part"):
                    continue
                try:
                    if settle and time.time() - os.path.getmtime(path) < settle:
                        continue
                    with PUBLISH:
                        final = free_path(folder, safe_name(name))
                        os.rename(path, final)
                except OSError as e:
                    log("couldn't rename %s: %s" % (name, e))
                    continue
                log("renamed so the Xbox can fetch it: %s" % os.path.basename(final))
                with LOCK:
                    for j in JOBS:
                        if j.get("file") == name:
                            j["file"] = os.path.basename(final)
                        elif j.get("file") == path:
                            j["file"] = final
                    save_jobs()


def names_watch():
    while True:
        try:
            sweep_names()
        except Exception as e:
            log("renaming downloads: %s" % e)
        time.sleep(60)


def listed(j):
    """A job as /yt/jobs says it. A finished one says whether its file is still on the phone."""
    j = dict(j)
    if j.get("state") == "done" and j.get("file"):
        j["here"] = os.path.exists(os.path.join(OUT, j["file"]))  # (a full path stays as it is)
        if not j["here"]:
            j["gone"] = True
    return j


def publish(path, out=None):
    with PUBLISH:
        return _publish(path, out)


def _publish(path, out):
    """Copy a finished download from TMP into Download/YouTube: hidden .part name first
    (Sortovia skips hidden files), then renamed. Returns the final file name."""
    out = out or OUT
    os.makedirs(out, exist_ok=True)
    final = free_path(out, safe_name(os.path.basename(path)))
    part = os.path.join(out, "." + os.path.basename(final) + ".part")
    shutil.copyfile(path, part)
    if os.path.getsize(part) != os.path.getsize(path):
        os.remove(part)
        raise OSError("copy into Download/YouTube came out short")
    os.replace(part, final)
    os.remove(path)
    return os.path.basename(final)


def run_extra(job):
    """A video started by hand (Start now): its own download beside the queue's."""
    try:
        run_job(job, extra=True)
    except Exception as e:
        with LOCK:
            job["state"], job["error"] = "failed", str(e)[:300]
            save_jobs()
    WAKE.set()


AUTO_YT_GAP = 600  # seconds a failed download waits before it is tried again by itself
AUTO_YT_MAX = 6  # tries by itself; after that it stays Failed for the person
PERMANENT_RE = re.compile(r"private video|video unavailable|has been removed|account.*terminated|members-only|"
                          r"age-restricted|not available in your country|copyright|sign in to confirm|not a valid URL", re.I)


def yt_auto_retry(now=None):
    """2.4.18: a failed download goes back on the queue by itself after ten minutes, up to six times (what was
    downloaded is kept). Not for a video that is gone, private or blocked: trying again won't help. Returns how many."""
    now = time.time() if now is None else now
    n = 0
    for j in JOBS:
        if j.get("preview") or j["state"] != "failed" or j.get("auto", 0) >= AUTO_YT_MAX or PERMANENT_RE.search(j.get("error") or ""):
            continue
        if now - j.setdefault("failed_at", now) < AUTO_YT_GAP:
            continue
        j["auto"] = j.get("auto", 0) + 1
        j["state"], j["error"] = "queued", ""
        j.pop("failed_at", None)
        log("failed download back on the queue by itself (%d of %d): %s" % (j["auto"], AUTO_YT_MAX, j["url"]))
        n += 1
    return n


def next_job():
    """The top queued download whose place has room for one more, marked as downloading, or None."""
    with LOCK:
        yt_auto_retry()
        room = settings()["at_once"]
        for j in JOBS:
            if j["state"] in ("downloading", "copying") and not (j.get("trailer") or j.get("preview")):
                room[place_of(j)] -= 1
        job = next((j for j in JOBS if j["state"] == "queued" and room[place_of(j)] > 0 and not j.get("preview")), None)
        if job:
            job["state"] = "downloading"
            save_jobs()
    return job


def worker():
    """Starts what's queued, each download in its own thread."""
    while True:
        job = next_job()
        if not job:
            WAKE.wait(30)
            WAKE.clear()
            continue
        if space_low():  # wait for room: the phone is nearly full
            with LOCK:
                job["state"] = "queued"
                job["error"] = "waiting - phone storage is nearly full"
                save_jobs()
            time.sleep(60)
            continue
        threading.Thread(target=run_extra, args=(job,), daemon=True).start()


# ---------- what's known about each video (channel, upload date, series) ----------
META_FIELDS = ["id", "webpage_url", "title", "uploader", "channel", "channel_url", "uploader_url", "upload_date",
               "playlist_title", "playlist_id", "playlist_index", "playlist_count", "categories", "duration",
               "artists", "track", "album"]
META = {}
META_STATE = {"busy": False, "left": 0, "done": 0, "failed": 0}


def trim_meta(m):
    out = dict((k, m.get(k)) for k in META_FIELDS if m.get(k) not in (None, "", [], "NA"))
    if out.get("playlist_id") and out.get("playlist_id") == out.get("id"):
        for k in ("playlist_title", "playlist_id", "playlist_index", "playlist_count"):
            out.pop(k, None)  # a single video "playlist" isn't a series
    return out


def load_meta():
    try:
        with open(META_FILE) as f:
            META.update(json.load(f))
    except (OSError, ValueError):
        pass


def remember_meta(name, meta):
    META[name] = meta
    os.makedirs(CONF, exist_ok=True)
    tmp = META_FILE + ".tmp"
    with open(tmp, "w") as f:
        json.dump(META, f, indent=1, sort_keys=True)
    os.replace(tmp, META_FILE)


def _key(name):
    stem = re.sub(r"\.(mp4|mkv|webm|m4a|mp3)$", "", name, flags=re.I)
    stem = re.sub(r" \(\d+\)$", "", stem)
    return re.sub(r"[\W_]+", "", stem, flags=re.U).lower()


def fetch_meta(url):
    cmd = base_cmd() + ["-j", "--skip-download", "--no-playlist", url]
    p = subprocess.run(cmd,
                       capture_output=True, text=True, timeout=180)
    cookies_used(cmd, p.stderr)
    if p.returncode != 0:
        raise RuntimeError(explain(p.stderr))
    return trim_meta(json.loads(p.stdout))


def find_url(name):
    """The YouTube link of a downloaded video, from the download list or else a search for its title."""
    k = _key(name)
    for j in JOBS:
        if j.get("url") and k in (_key(j.get("file") or ""), _key(j.get("title") or "")):
            return j["url"]
    title = re.sub(r"\.(mp4|mkv|webm)$", "", name, flags=re.I)
    title = re.sub(r" \(\d+\)$", "", title)
    for r in search(title, 5):
        if _key(r.get("title") or "") == k:
            return r["url"]
    return None


def look_up(names):
    """Fill in what's known for files that don't have it yet (a few seconds each)."""
    todo = [n for n in names if not any(_key(n) == _key(have) for have in META)]
    META_STATE.update(busy=True, left=len(todo), done=0, failed=0)
    for n in todo:
        try:
            url = find_url(n)
            if not url:
                raise RuntimeError("not found on YouTube")
            remember_meta(n, fetch_meta(url))
            META_STATE["done"] += 1
        except Exception as e:
            log("no details for %s: %s" % (n, e))
            META_STATE["failed"] += 1
        META_STATE["left"] -= 1
    META_STATE["busy"] = False
    log("video details: %d found, %d not found" % (META_STATE["done"], META_STATE["failed"]))


# ---------- torrents on the phone (aria2), for what Real-Debrid can't get ----------
TOR_WORK = os.path.expanduser("~/.cache/xbox-share/torrents")  # half-done downloads stay out of the share
TOR_OUT = os.path.join(SHARE, "Torrents")  # (and Download/Real-Debrid for unlocked links)
TOR_SESSION = os.path.join(CONF, "aria2-session.txt")
TOR_PORT = 6801
TOR = {"proc": None, "moved": set(), "later": {}}
TOR_AT_ONCE = 12  # downloads running together by default; one with no peers can't hold up the rest
TOR_RD_ONLY_FILE = os.path.join(CONF, "rd-only")  # Sortovia 2.3.0: "1": Real-Debrid and direct downloads only
TOR_LIMIT_FILE = os.path.join(CONF, "tor-at-once")  # the person's own choice (Sortovia > Downloads > At once)


def rd_only():
    """Sortovia 2.3.0: the phone's own downloader takes Real-Debrid and direct downloads only, never a plain
    torrent, and doesn't look for peers (DHT, local peers, peer exchange): Termux can be left out of the VPN, with
    BiglyBT (in the VPN) doing the torrents. On unless Sortovia turned it off."""
    try:
        with open(TOR_RD_ONLY_FILE) as f:
            return f.read().strip() != "0"
    except OSError:
        return True


def _p2p_flags():
    on = "false" if rd_only() else "true"
    return ["--enable-dht=" + on, "--enable-dht6=" + on, "--bt-enable-lpd=" + on, "--enable-peer-exchange=" + on]


def _pause_torrents():
    """Real-Debrid only: every plain torrent in aria2 paused (they'd go out without the VPN). Returns how many."""
    n = 0
    try:
        for d in aria("aria2.tellActive", ["gid", "bittorrent", "status"]) + \
                aria("aria2.tellWaiting", 0, 1000, ["gid", "bittorrent", "status"]):
            if d.get("bittorrent") and d.get("status") != "paused":
                aria("aria2.forcePause", d["gid"])
                n += 1
    except Exception as e:
        log("couldn't pause the torrents: %s" % e)
    if n:
        log("Real-Debrid only: paused %d torrent(s) - BiglyBT does torrents" % n)
    return n


def tor_at_once():
    try:
        with open(TOR_LIMIT_FILE) as f:
            return max(1, min(20, int(f.read().strip())))
    except (OSError, ValueError):
        return TOR_AT_ONCE
# The steadiest free public trackers (ngosang/trackerslist "best", 19 of 20 answered from the phone on 2026-11-17), added to every torrent.
TRACKERS = [
    "udp://tracker.opentrackr.org:1337/announce", "udp://open.stealth.si:80/announce",
    "udp://tracker.torrent.eu.org:451/announce", "udp://open.tracker.cl:1337/announce",
    "udp://open.demonii.com:1337/announce", "udp://exodus.desync.com:6969/announce",
    "udp://tracker.qu.ax:6969/announce", "udp://tracker.ducks.party:1984/announce",
    "udp://tracker.bittor.pw:1337/announce", "udp://tracker-udp.gbitt.info:80/announce",
    "udp://tracker.corpscorp.online:80/announce", "udp://tracker.nyaa.vc:6969/announce",
    "udp://tracker2.dler.org:80/announce", "http://tracker.dler.org:6969/announce",
    "http://tracker.dler.com:6969/announce", "udp://explodie.org:6969/announce",
    "udp://tracker.gmi.gd:6969/announce", "http://tracker.renfei.net:8080/announce",
    "udp://tracker.peerfect.org:6969/announce",
]


def aria(method, *params):
    """One call to the phone's own aria2 (localhost only, with the kodi-share password as its secret)."""
    body = json.dumps({"jsonrpc": "2.0", "id": "s", "method": method,
                       "params": ["token:" + password()] + list(params)}).encode()
    req = urllib.request.Request("http://127.0.0.1:%d/jsonrpc" % TOR_PORT, data=body,
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=10) as r:
        out = json.loads(r.read().decode("utf-8"))
    if out.get("error"):
        raise RuntimeError(out["error"].get("message") or "aria2 said no")
    return out.get("result")


def aria_start():
    """aria2 running in the background, started the first time it's needed. False when it isn't installed."""
    if TOR["proc"] and TOR["proc"].poll() is None:
        return True
    if TOR.get("ready") and _aria_up():  # 2.3.0: one started before (or by an older helper) still answers
        return True
    exe = tool("aria2c")
    if not exe:
        return False
    os.makedirs(TOR_WORK, exist_ok=True)
    os.makedirs(CONF, exist_ok=True)
    if not os.path.exists(TOR_SESSION):
        open(TOR_SESSION, "a").close()
    TOR["proc"] = subprocess.Popen([
        exe, "--enable-rpc", "--rpc-listen-all=false", "--rpc-listen-port=%d" % TOR_PORT,
        "--rpc-secret=" + password(), "--dir=" + TOR_WORK, "--seed-time=0", "--continue=true",
        "--max-concurrent-downloads=%d" % tor_at_once(), "--bt-save-metadata=false", "--follow-torrent=mem",
        # Space is used as the data arrives, not reserved up front: many downloads at once can't fill the phone.
        "--file-allocation=none",
        # More places to find peers: public trackers on top of each torrent's own, DHT and the local network.
        "--bt-tracker=" + ",".join(TRACKERS)] + _p2p_flags() + [  # 2.3.0: off when Real-Debrid only
        "--input-file=" + TOR_SESSION, "--save-session=" + TOR_SESSION, "--save-session-interval=20",
        # The hotspot / mobile data drops out now and then: keep trying for about ten minutes before a
        # download counts as failed (the part on the phone is kept either way, for Try again).
        "--max-tries=30", "--retry-wait=20", "--connect-timeout=30", "--timeout=60",
        "--force-save=false", "--quiet=true"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    for _ in range(30):
        try:
            aria("aria2.getVersion")
            # An aria2 left running by an older helper holds the port, so the one above can't start and
            # the old settings (e.g. 2 at a time) would stay. Set them on whichever aria2 answered.
            aria("aria2.changeGlobalOption", {"max-concurrent-downloads": str(tor_at_once()),
                                              "bt-tracker": ",".join(TRACKERS), "file-allocation": "none"})
            log("torrent downloads ready (aria2, %d at a time%s), saving into %s"
                % (tor_at_once(), ", Real-Debrid only" if rd_only() else "", TOR_OUT))
            TOR["ready"] = True
            if rd_only():
                _pause_torrents()
                # an aria2 left running from before (it held the port) may still look for peers: start it again
                if aria("aria2.getGlobalOption").get("enable-dht") == "true" and not TOR.get("again"):
                    TOR["again"] = True
                    try:
                        return aria_restart()
                    finally:
                        TOR["again"] = False
            return True
        except Exception:
            time.sleep(0.3)
    return False


def _aria_up():
    try:
        aria("aria2.getVersion")
        return True
    except Exception:
        TOR["ready"] = False
        return False


def aria_restart():
    """aria2 stopped (its list saved) and started again, so the peer settings (DHT...) take effect."""
    if _aria_up():
        try:
            aria("aria2.saveSession")
            aria("aria2.shutdown")
        except Exception as e:
            log("aria2 didn't stop: %s" % e)
        for _ in range(50):
            if not _aria_up():
                break
            time.sleep(0.2)
    if TOR["proc"]:
        try:
            TOR["proc"].wait(5)
        except Exception:
            pass
    TOR["proc"], TOR["ready"] = None, False
    return aria_start()


def set_rd_only(on):
    with open(TOR_RD_ONLY_FILE, "w") as f:
        f.write("1" if on else "0")
    log("phone downloader: %s" % ("Real-Debrid and direct downloads only" if on else "torrents too"))
    if on:
        _pause_torrents() if _aria_up() else None
    return aria_restart() if tool("aria2c") else False


def _tor_name(d):
    bt = (d.get("bittorrent") or {}).get("info") or {}
    files = d.get("files") or []
    path = files[0].get("path") if files else ""
    return bt.get("name") or (os.path.basename(path) if path else "") or "Getting the torrent's details..."


KINDS = ("Torrents", "Real-Debrid")  # Download/Torrents for torrents, Download/Real-Debrid for unlocked links


def _tor_rel(d):
    """[kind, ...path] of a download's first file, relative to TOR_WORK."""
    files = d.get("files") or []
    if not files or not files[0].get("path"):
        return None
    rel = os.path.relpath(files[0]["path"], TOR_WORK).split(os.sep)
    return rel if rel[0] in KINDS and len(rel) > 1 else ["Torrents"] + rel


KEEP_FREE = 512 * 1024 * 1024  # a move into the share never leaves the phone with less than this


def _free():
    st = os.statvfs(SHARE)
    return st.f_bavail * st.f_frsize


def _move_file(a, b):
    """One file into the share: checked for room first, and a half-made copy is deleted if it fails (a full
    phone), so it never takes space twice. The source is deleted only once the copy is whole."""
    size = os.path.getsize(a)
    if _free() < size + KEEP_FREE:
        raise OSError("the phone is too full to move %s (%d MB) - it moves when there's room" %
                      (os.path.basename(a), size // 1048576))
    os.makedirs(os.path.dirname(b), exist_ok=True)
    try:
        shutil.move(a, b)
    except OSError:
        if os.path.exists(a) and os.path.exists(b):
            os.remove(b)
        raise


def _into_share(src, final):
    """Move src to final through a hidden name, so Sortovia never sees half of it. Returns the name used.
    A folder goes one file at a time (only one file's worth of extra room needed); if it stops part way (a full
    phone), the next try carries on into the same hidden folder."""
    base, n = final, 2
    stem, ext = os.path.splitext(base)
    while os.path.exists(final):
        final = "%s (%d)%s" % (stem, n, ext)
        n += 1
    os.makedirs(os.path.dirname(final), exist_ok=True)
    hidden = os.path.join(os.path.dirname(final), "." + os.path.basename(final) + ".part")
    if os.path.isdir(src):
        for root, dirs, files in os.walk(src):
            for f in files:
                a = os.path.join(root, f)
                b = os.path.join(hidden, os.path.relpath(a, src))
                if os.path.exists(b) and os.path.getsize(b) == os.path.getsize(a):
                    os.remove(a)  # already copied on an earlier try
                    continue
                _move_file(a, b)
        os.makedirs(hidden, exist_ok=True)
        shutil.rmtree(src, ignore_errors=True)
    else:
        if os.path.isdir(hidden):  # what an older helper left of a failed move
            shutil.rmtree(hidden, ignore_errors=True)
        _move_file(src, hidden)
    os.replace(hidden, final)
    return final


def tor_drop_part(gid):
    """Delete what an unfinished download has on the phone (inside the work folder only). A finished one is
    already in Download and stays."""
    try:
        d = aria("aria2.tellStatus", gid, ["status", "files", "dir"])
    except Exception:
        return
    if d.get("status") == "complete":
        return
    root = os.path.realpath(TOR_WORK)
    for f in d.get("files") or []:
        p = os.path.realpath(f.get("path") or "")
        if not p.startswith(root + os.sep):
            continue
        for q in (p, p + ".aria2"):
            if os.path.isfile(q):
                os.remove(q)
        rel = os.path.relpath(p, root).split(os.sep)  # Torrents/<torrent folder>/...: the folder's control file too
        if len(rel) > 2:
            top = os.path.join(root, rel[0], rel[1])
            if os.path.isfile(top + ".aria2"):
                os.remove(top + ".aria2")
    log("removed the part downloaded of %s" % gid)


def tor_publish(d):
    """A finished torrent goes into Download/Torrents whole; an unlocked file into Download/Real-Debrid/<group>."""
    rel = _tor_rel(d)
    if not rel:
        return
    kind = rel[0]
    if kind == "Torrents":
        src = os.path.join(TOR_WORK, *rel[:2]) if os.path.exists(os.path.join(TOR_WORK, *rel[:2])) else os.path.join(TOR_WORK, rel[1])
        final = os.path.join(SHARE, "Torrents", os.path.basename(src))
    else:
        src = os.path.join(TOR_WORK, *rel)
        final = os.path.join(SHARE, *rel)
    if os.path.exists(src):
        log("download done: %s" % os.path.basename(_into_share(src, final)))


FIELDS = ["gid", "status", "totalLength", "completedLength", "downloadSpeed", "files", "bittorrent", "dir",
          "errorMessage", "errorCode", "followedBy", "numSeeders", "connections", "infoHash"]


TOR_TIMES_FILE = os.path.join(CONF, "tor_times.json")
TOR_TIMES = {}
SAVE_TIMES = False  # set when the helper runs (tests import it and mustn't write the real file)


def _tor_times():
    """{infoHash or gid: {"added": t, "done": t}}: aria2 keeps neither (2.1.2: a download's details show them).
    "added" is when the helper first saw it, so a download from before this is dated from the first look."""
    if not TOR_TIMES:
        try:
            with open(TOR_TIMES_FILE) as f:
                TOR_TIMES.update(json.load(f))
        except (OSError, ValueError):
            pass
        TOR_TIMES.setdefault("_", {})
    return TOR_TIMES


def _tor_times_save():
    if not SAVE_TIMES:
        return
    try:
        now = time.time()
        for k in [k for k, v in TOR_TIMES.items() if k != "_" and now - v.get("added", now) > 90 * 86400]:
            del TOR_TIMES[k]
        os.makedirs(CONF, exist_ok=True)
        with open(TOR_TIMES_FILE + ".tmp", "w") as f:
            json.dump(TOR_TIMES, f)
        os.replace(TOR_TIMES_FILE + ".tmp", TOR_TIMES_FILE)
    except OSError as e:
        log("couldn't save download times: %s" % e)


# 2.4.2: every finished download, kept until it's cleared from the list. aria2 remembers finished ones only
# until it restarts (and only the last 100), so they used to drop off Downloads by themselves.
DONE_FILE = os.path.join(CONF, "tor_done.json")
DONE = {}  # {infoHash or "gid:<gid>": the job as listed, with "aid": aria2's gid}


def _done():
    if not DONE:
        try:
            with open(DONE_FILE) as f:
                DONE.update(json.load(f))
        except (OSError, ValueError):
            pass
        DONE.setdefault("_", {})
    return DONE


def _done_save():
    if not SAVE_TIMES and DONE_FILE == os.path.join(CONF, "tor_done.json"):
        return  # tests that don't ask for it never write the real file
    try:
        os.makedirs(os.path.dirname(DONE_FILE), exist_ok=True)
        with open(DONE_FILE + ".tmp", "w") as f:
            json.dump(DONE, f)
        os.replace(DONE_FILE + ".tmp", DONE_FILE)
    except OSError as e:
        log("couldn't save the finished downloads: %s" % e)


def _done_key(d):
    return d.get("infoHash") or "gid:" + d["gid"]


def _done_forget(ids):
    """Cleared from the list: off the record too. ids: aria2 gids or "done:<key>" ids."""
    done, changed = _done(), False
    for i in ids:
        for k in [k for k, v in done.items() if k != "_" and ("done:" + k == i or v.get("aid") == i)]:
            del done[k]
            changed = True
    if changed:
        _done_save()
    return changed


def _tor_time(d, state):
    times, changed = _tor_times(), False
    t = times.get(d.get("infoHash") or d["gid"])
    if t is None:
        t = times[d.get("infoHash") or d["gid"]] = {"added": int(time.time())}
        changed = True
    if state == "complete" and not t.get("done"):
        t["done"] = int(time.time())
        changed = True
    return t, changed


def tor_jobs():
    if not aria_start():
        return []
    out, seen = [], []
    changed = False
    for d in (aria("aria2.tellActive", FIELDS) + aria("aria2.tellWaiting", 0, 1000, FIELDS) +
              aria("aria2.tellStopped", 0, 100, FIELDS)):
        if d.get("followedBy"):
            continue  # a magnet's first step (its details); the real download follows it
        total, done = int(d.get("totalLength") or 0), int(d.get("completedLength") or 0)
        speed = int(d.get("downloadSpeed") or 0)
        state = d["status"]
        if state == "complete" and d["gid"] not in TOR["moved"] and time.time() >= TOR["later"].get(d["gid"], 0):
            TOR["moved"].add(d["gid"])
            try:
                tor_publish(d)
            except OSError as e:  # e.g. a full phone: tried again in 5 minutes, carrying on where it stopped
                log("couldn't move a finished download into Download: %s" % e)
                TOR["moved"].discard(d["gid"])
                TOR["later"][d["gid"]] = time.time() + 300
        rel = _tor_rel(d)
        seen.append(d)
        out.append({"id": d["gid"], "name": _tor_name(d), "kind": rel[0] if rel else "Torrents", "state": state, "size": total,
                    "folder": rel[1] if rel and len(rel) > 1 and rel[1] != ".." else "",  # top-level name under Download/<kind>
                    "pct": round(100.0 * done / total, 1) if total else 0.0, "speed": speed,
                    "eta": int((total - done) / speed) if speed and total else 0,
                    "seeds": int(d.get("numSeeders") or 0), "peers": int(d.get("connections") or 0),
                    "error": d.get("errorMessage") or "", "uri": retry_uri(d) if d.get("infoHash") else ""})
        t, new = _tor_time(d, state)
        changed = changed or new
        out[-1]["added"] = t.get("added", 0)
        if t.get("done"):
            out[-1]["finished"] = t["done"]
        if state == "complete" and rel and d["gid"] in TOR["moved"] and \
                not os.path.exists(os.path.join(SHARE, *[x for x in rel[:2] if x and x != ".."])):
            out[-1]["gone"] = True  # 2.1.0: published into Download, then moved to the Xbox or deleted
    # finished ones on the record that aria2 no longer lists (it restarted, or has more than 100)
    done, listed, changed_done = _done(), set(), False
    for d, j in zip(seen, out):
        if j["state"] == "complete":
            k = _done_key(d)
            listed.add(k)
            keep = dict((x, j[x]) for x in ("name", "kind", "size", "folder", "uri", "added", "finished") if x in j)
            keep["aid"] = d["gid"]
            if done.get(k) != keep:
                done[k] = keep
                changed_done = True
    for k, item in sorted(done.items(), key=lambda kv: kv[1].get("finished", 0) if kv[0] != "_" else 0):
        if k == "_" or k in listed:
            continue
        j = dict(item, id="done:" + k, state="complete", pct=100.0, speed=0, eta=0, seeds=0, peers=0, error="")
        j.pop("aid", None)
        top = [x for x in (j.get("kind"), j.get("folder")) if x and x != ".."]
        if len(top) == 2 and not os.path.exists(os.path.join(SHARE, *top)):
            j["gone"] = True  # moved to the Xbox or deleted, as for ones aria2 still lists
        out.append(j)
    if changed_done:
        _done_save()
    put_aside = _gave_up()
    for h, item in put_aside["items"].items():
        out.append({"id": "gaveup:" + h, "name": item["name"], "kind": "Torrents", "state": "gaveup", "size": 0,
                    "uri": item.get("uri") or "",
                    "pct": 0.0, "speed": 0, "eta": 0, "seeds": 0, "peers": 0, "when": item.get("when", 0),
                    "times": put_aside["times"].get(h, 1),
                    "error": "no peers after %d tries" % (STALL_TRIES + 1)})
    if changed:
        _tor_times_save()
    return out


def retry_uri(d):
    """The address to ask for a failed download again: a torrent's magnet link (from its hash, with the trackers
    it knew), or a plain file's own address. "" when neither was kept."""
    if d.get("infoHash"):
        bt = d.get("bittorrent") or {}
        uri = "magnet:?xt=urn:btih:" + d["infoHash"]
        name = (bt.get("info") or {}).get("name")
        if name:
            uri += "&dn=" + urllib.parse.quote(name)
        for tier in (bt.get("announceList") or [])[:20]:
            for tr in tier[:1]:
                uri += "&tr=" + urllib.parse.quote(tr, safe="")
        return uri
    for f in d.get("files") or []:
        for u in f.get("uris") or []:
            if u.get("uri"):
                return u["uri"]
    return ""


def tor_retry(gid):
    """Start a failed (or stopped) download again into the same folder, so it carries on from the part already
    there. Returns the new download's id, or None when that one hasn't failed."""
    d = aria("aria2.tellStatus", gid, FIELDS)
    if d.get("status") not in ("error", "removed"):
        return None
    uri = retry_uri(d)
    if not uri:
        raise RuntimeError("its address wasn't kept - add it again")
    opts = {"dir": d.get("dir") or TOR_WORK}
    if not d.get("infoHash"):
        try:
            out = aria("aria2.getOption", gid).get("out")
        except Exception:
            out = ""
        files = d.get("files") or []
        out = out or (os.path.relpath(files[0]["path"], opts["dir"]) if files and files[0].get("path") else "")
        if out and not out.startswith(".."):
            opts["out"] = out
    new = aria("aria2.addUri", [uri], opts)
    try:
        aria("aria2.removeDownloadResult", gid)
    except Exception:
        pass
    log("trying again: %s" % _tor_name(d))
    return new


def tor_retry_all():
    """Every failed download started again. Returns how many."""
    n = 0
    for d in aria("aria2.tellStopped", 0, 100, ["gid", "status", "followedBy"]):
        if d.get("status") == "error" and not d.get("followedBy"):
            try:
                n += 1 if tor_retry(d["gid"]) else 0
            except Exception as e:
                log("couldn't try %s again: %s" % (d["gid"], e))
    return n


STALL = {}         # gid -> when a running torrent was first seen with nothing coming in
STALL_AFTER = 300  # seconds with nothing coming in before it counts as a dead try
STALL_TRIES = 3    # goes to the back of the queue this many times, then it's put aside as "tried 3x"
GAVE_UP = os.path.join(CONF, "tor-gave-up.json")  # {"tries": {hash: n}, "items": {hash: {name, uri, dir, when}}}


def _gave_up():
    try:
        with open(GAVE_UP) as f:
            st = json.load(f)
        return {"tries": st.get("tries") or {}, "items": st.get("items") or {}, "times": st.get("times") or {}}
    except (OSError, ValueError):
        return {"tries": {}, "items": {}, "times": {}}


def _gave_up_save(st):
    tmp = GAVE_UP + ".tmp"
    with open(tmp, "w") as f:
        json.dump(st, f)
    os.replace(tmp, GAVE_UP)


def tor_give_up(gid, st):
    """Off the queue for good (the part downloaded stays), kept in the "tried 3x" list to try again by hand."""
    d = aria("aria2.tellStatus", gid, FIELDS)
    h = d["infoHash"]
    st["items"][h] = {"name": _tor_name(d), "uri": retry_uri(d), "dir": d.get("dir") or TOR_WORK, "when": int(time.time())}
    st.setdefault("times", {})[h] = st["times"].get(h, 0) + 1  # how often it has been put aside, kept when tried again
    st["tries"].pop(h, None)
    aria("aria2.forceRemove", gid)
    for _ in range(10):  # off the list too, so it shows only under "tried 3x"
        time.sleep(0.3)
        try:
            aria("aria2.removeDownloadResult", gid)
            break
        except Exception:
            pass
    log("no peers after %d tries, put aside: %s" % (STALL_TRIES + 1, _tor_name(d)))


def tor_try_gave_up(h):
    """A put-aside torrent back on the queue, carrying on from the part it has. Returns its new id or None."""
    st = _gave_up()
    item = st["items"].pop(h, None)
    if not item:
        return None
    gid = aria("aria2.addUri", [item["uri"]], {"dir": item["dir"]})
    _gave_up_save(st)
    log("trying again: %s" % item["name"])
    return gid


def tor_rotate(now=None):
    """A torrent nobody is sending to would hold its place for good. After five minutes of nothing it goes to the
    back of the queue; after the first go and three more like that it is put aside in "tried 3x".
    Returns the ids moved or put aside."""
    now = time.time() if now is None else now
    active = aria("aria2.tellActive", ["gid", "downloadSpeed", "infoHash"])
    queued = [w for w in aria("aria2.tellWaiting", 0, 1000, ["gid", "status"]) if w.get("status") == "waiting"]
    moved = []
    for gid in list(STALL):
        if gid not in [d["gid"] for d in active]:
            del STALL[gid]
    st = None
    for d in active:
        gid = d["gid"]
        if int(d.get("downloadSpeed") or 0) > 0 or not d.get("infoHash"):
            STALL.pop(gid, None)  # a plain file that stalls fails by itself (and can be tried again)
            continue
        if now - STALL.setdefault(gid, now) < STALL_AFTER:
            continue
        del STALL[gid]
        st = st or _gave_up()
        h = d["infoHash"]
        st["tries"][h] = st["tries"].get(h, 0) + 1
        if st["tries"][h] > STALL_TRIES:
            tor_give_up(gid, st)
            moved.append(gid)
        elif queued:
            moved.append(gid)
            aria("aria2.forcePause", gid)
            aria("aria2.changePosition", gid, 0, "POS_END")
            aria("aria2.unpause", gid)
            log("no peers for 5 min (try %d of %d), to the back of the queue" % (st["tries"][h], STALL_TRIES + 1))
    if st is not None:
        _gave_up_save(st)
    return moved


NET_ERRORS = ("2", "6", "19")  # aria2's codes for: timed out, network problem, name not found
AUTO = {"tries": {}, "last": 0.0}
AUTO_EVERY = 300  # seconds between goes
AUTO_TRIES = 3


def tor_auto_retry(now=None):
    """Downloads that failed because the connection went are tried again by themselves, every five minutes,
    three times each; after that they stay Failed for the person to try again. Returns how many."""
    now = time.time() if now is None else now
    if now - AUTO["last"] < AUTO_EVERY:
        return 0
    n = 0
    for d in aria("aria2.tellStopped", 0, 100, ["gid", "status", "errorCode", "followedBy"]):
        gid = d["gid"]
        tries = AUTO["tries"].get(gid, 0)
        if d.get("status") != "error" or d.get("followedBy") or str(d.get("errorCode")) not in NET_ERRORS \
                or tries >= AUTO_TRIES:
            continue
        AUTO["last"] = now
        try:
            new = tor_retry(gid)
        except Exception:
            new = None
        AUTO["tries"].pop(gid, None)
        if new:
            AUTO["tries"][new] = tries + 1
            n += 1
    return n


# ---------- never fill the phone ----------
GB = 1024 ** 3
SPACE = {"paused": [], "low": False}  # downloads this paused for space (resumed when there's room again)


def free_bytes():
    try:
        return shutil.disk_usage(SHARE).free
    except OSError:
        return -1


def min_free():
    """Free space to keep on the phone, in bytes: settings "min_free_gb" (default 5)."""
    try:
        return float(settings().get("min_free_gb", 5)) * GB
    except (TypeError, ValueError):
        return 5 * GB


def space_low():
    free = free_bytes()
    return 0 <= free < min_free()


def space_guard(free=None, call=None):
    """Below the minimum: pause every running torrent and Real-Debrid download (the ones it paused are
    remembered). With 2 GB more than the minimum free again, it carries those on. Paused-by-hand ones stay."""
    call = call or aria
    free = free_bytes() if free is None else free
    if free < 0:
        return
    if free < min_free() or (SPACE["low"] and free < min_free() + 2 * GB):
        busy = call("aria2.tellActive", ["gid"]) + call("aria2.tellWaiting", 0, 1000, ["gid", "status"])
        gids = [d["gid"] for d in busy if d.get("status", "active") in ("active", "waiting")]
        for g in gids:  # any that started meanwhile too
            try:
                call("aria2.forcePause", g)
            except Exception:
                pass
        SPACE["paused"] += [g for g in gids if g not in SPACE["paused"]]
        if gids or not SPACE["low"]:
            log("phone storage low (%.1f GB free): paused %d download(s)" % (free / GB, len(gids)))
        SPACE["low"] = True
    elif SPACE["low"] and free >= min_free() + 2 * GB:
        SPACE["low"] = False
        for g in SPACE["paused"]:
            try:
                call("aria2.unpause", g)
            except Exception:
                pass
        log("phone storage OK again (%.1f GB free): carried on with %d download(s)" % (free / GB, len(SPACE["paused"])))
        SPACE["paused"] = []


def tor_watch():
    """Moves finished torrents into the share even when nobody is looking, keeps the queue moving past
    torrents with no peers, tries again what failed when the connection dropped, and pauses everything
    before the phone fills up."""
    while True:
        time.sleep(15)
        if TOR["proc"] and TOR["proc"].poll() is None:
            for job in (tor_jobs, space_guard, tor_rotate, tor_auto_retry):
                try:
                    job()
                except Exception:
                    pass


# ---------- the whole phone: internal storage + SD cards, scanned here and shared read-only ----------
WHOLE_PORT = 8086  # 8082 is the Sortovia Helper app, 8083 is taken too
SCAN_SKIP = {"android", "lost.dir", "system volume information", "dcim", "$recycle.bin",
             "notifications", "alarms", "ringtones", "recordings"}  # app data, camera, phone sounds
PARTIAL_EXTS = (".part", ".crdownload", ".aria2", ".!qb", ".tmp")
WHOLE = {"proc": None}
SCANNED = {}  # "Phone/Movies/x.mkv" -> size, from the last scan: the only files Move may delete


def phone_roots(storage="/storage", mounts="/proc/mounts"):
    """[(name, path)]: internal storage as "Phone", then each SD card ("SDcard", "SDcard2", ...)."""
    out = [("Phone", os.path.join(storage, "emulated", "0"))]
    try:
        found = os.listdir(storage)
    except OSError:
        found = []
    try:  # an app's listing of /storage can fail or leave the card out; the mount table still names it
        with open(mounts, encoding="utf-8", errors="replace") as f:
            found += [line.split()[1].rsplit("/", 1)[-1] for line in f if " %s/" % storage in line]
    except (OSError, IndexError):
        pass
    cards = sorted(set(n for n in found if re.match(r"^[0-9A-Fa-f]{4}-[0-9A-Fa-f]{4}$", n)))
    for i, n in enumerate(cards):
        out.append(("SDcard" if i == 0 else "SDcard%d" % (i + 1), os.path.join(storage, n)))
    return out


def scan_phone(roots, exts):
    """Every file with one of exts under the roots, as {"path": "Phone/Movies/x.mkv", "size"}. App data, the
    camera, hidden folders and downloads still in progress are left out."""
    exts = tuple(e.lower() for e in exts)
    out = []
    for name, top in roots:
        for here, dirs, files in os.walk(top):
            dirs[:] = sorted(d for d in dirs if not d.startswith(".") and d.lower() not in SCAN_SKIP)
            fset = set(files)
            for f in sorted(files):
                low = f.lower()
                if f.startswith(".") or not low.endswith(exts) or low.endswith(PARTIAL_EXTS) \
                        or f + ".aria2" in fset:
                    continue
                try:
                    size = os.path.getsize(os.path.join(here, f))
                except OSError:
                    continue
                rel = os.path.relpath(os.path.join(here, f), top).replace(os.sep, "/")
                out.append({"path": name + "/" + rel, "size": size})
    SCANNED.clear()
    SCANNED.update((f["path"], f["size"]) for f in out)
    return out


def delete_copied(paths, keep_music=False):
    """Move from the whole phone: the Xbox has copied and checked these, so the phone deletes them. Only files
    from the last scan that haven't changed since; keep_music: never one inside Music (the copies kept there).
    Folders left empty go too, but never a top folder of a storage (Movies, Music, Download ...)."""
    deleted, failed = 0, []
    music = os.path.realpath(MUSIC_DIR) + os.sep
    roots = dict(phone_roots())
    for rel in paths:
        real = _whole_path(rel)
        if not real or rel not in SCANNED or ".." in rel.split("/") or not os.path.isfile(real):
            failed.append(rel)
            continue
        if keep_music and os.path.realpath(real).startswith(music):
            continue
        try:
            if os.path.getsize(real) != SCANNED[rel]:
                failed.append(rel)  # changed since the scan: left alone
                continue
            os.remove(real)
            deleted += 1
            SCANNED.pop(rel, None)
        except OSError as e:
            log("couldn't delete %s: %s" % (rel, e))
            failed.append(rel)
            continue
        top = os.path.realpath(roots[rel.split("/", 1)[0]])
        here = os.path.dirname(real)  # emptied folders go, never a top one (Movies, Music, Download ...)
        while os.path.realpath(here) != top and os.path.dirname(os.path.realpath(here)) != top:
            try:
                os.rmdir(here)  # only when empty
            except OSError:
                break
            here = os.path.dirname(here)
    log("deleted %d copied file(s) from the phone (%d left)" % (deleted, len(failed)))
    return {"deleted": deleted, "failed": failed}


def whole_share_cmd(rclone, roots, port, pw):
    """rclone serving every root as one READ-ONLY WebDAV share: the Xbox can copy from it but never delete."""
    ups = " ".join("%s=%s" % (n, p) for n, p in roots)
    return [rclone, "serve", "webdav", ":combine,upstreams='%s':" % ups, "--read-only", "--addr", ":%d" % port,
            "--user", "kodi", "--pass", pw, "--dir-cache-time", "30s", "--poll-interval", "0",
            "--log-level", "NOTICE"]


def _kill_stale_share(port):
    """Stop any rclone still serving --addr :port (the helper forgets its child when it restarts)."""
    needle = "--addr :%d" % port
    for pid in os.listdir("/proc"):
        if not pid.isdigit() or int(pid) == os.getpid():
            continue
        try:
            with open("/proc/%s/cmdline" % pid, "rb") as f:
                cmd = f.read().replace(b"\0", b" ").decode("utf-8", "replace")
        except OSError:
            continue
        if "rclone" in cmd and "serve webdav" in cmd and needle in cmd:
            try:
                os.kill(int(pid), 15)
            except OSError:
                pass
            time.sleep(0.5)


def whole_share(stop=False):
    """Start (or stop) the read-only whole-phone share. {"port", "roots"} or {"error"}."""
    p = WHOLE["proc"]
    if stop:
        if p and p.poll() is None:
            p.terminate()
        WHOLE["proc"] = None
        return {"ok": True}
    roots = phone_roots()
    if not (p and p.poll() is None):
        rclone = tool("rclone")
        if not rclone:
            return {"error": "rclone isn't installed on the phone (in Termux: pkg install rclone)"}
        log_f = open(os.path.join(CONF, "whole_share.log"), "ab")
        _kill_stale_share(WHOLE_PORT)  # an rclone left over from before a helper restart still holds the port
        WHOLE["proc"] = subprocess.Popen(whole_share_cmd(rclone, roots, WHOLE_PORT, password()),
                                         stdout=log_f, stderr=log_f, stdin=subprocess.DEVNULL)
        time.sleep(2)
        if WHOLE["proc"].poll() is not None:
            return {"error": "the phone's share didn't start (see whole_share.log in ~/.config/xbox-share)"}
    return {"port": WHOLE_PORT, "roots": [n for n, _ in roots]}


# ---------- copies into the phone's Music folder ----------
MUSIC_DIR = os.environ.get("PHONE_MUSIC", "/storage/emulated/0/Music")


def _inside(base, rel):
    """base/rel, or None when rel would leave base (.. or an absolute path)."""
    if not isinstance(rel, str) or not rel or rel.startswith(("/", "\\")):
        return None
    path = os.path.realpath(os.path.join(base, rel))
    return path if path.startswith(os.path.realpath(base) + os.sep) else None


def _whole_path(rel):
    """"SDcard/Tunes/a.mp3" (a path on the whole-phone share) as the real file, or None."""
    top, _, rest = (rel or "").partition("/")
    base = dict(phone_roots()).get(top)
    return _inside(base, rest) if base and rest else None


def copy_to_music(files, whole=False):
    """[{"from": path in the shared folder, "to": "Artist/Album/03 - Title.mp3"}]: each copied into Music,
    unless the same file is already there. Done before Sortovia moves them, so it replies when finished.
    whole: "from" is on the whole-phone share (Phone/..., SDcard/...); a song already inside Music stays as it is."""
    copied, same, failed = 0, 0, []
    music = os.path.realpath(MUSIC_DIR) + os.sep
    for f in files:
        src = _whole_path(f.get("from")) if whole else _inside(SHARE, f.get("from"))
        dst = _inside(MUSIC_DIR, f.get("to"))
        if not src or not dst or not os.path.isfile(src):
            failed.append(f.get("from") or "?")
            continue
        if whole and os.path.realpath(src).startswith(music):
            same += 1  # already in the phone's Music folder: no second copy
            continue
        try:
            if os.path.exists(dst) and os.path.getsize(dst) == os.path.getsize(src):
                same += 1
                continue
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            shutil.copyfile(src, dst + ".part")
            os.replace(dst + ".part", dst)
            copied += 1
        except OSError as e:
            log("music copy failed: %s (%s)" % (f.get("from"), e))
            failed.append(f.get("from") or "?")
    log("copied %d music file(s) into the phone's Music folder (%d already there)" % (copied, same))
    return {"copied": copied, "already": same, "failed": failed}


def save_to_music(rel, size, stream):
    """One file sent by the Xbox (music it unpacked from an archive), saved in Music as rel unless the same
    size is already there. {"copied": 1} / {"already": 1} / {"error"}."""
    dst = _inside(MUSIC_DIR, rel)
    if not dst:
        return {"error": "not a path inside Music"}
    if size <= 0:
        return {"error": "nothing was sent"}
    if os.path.exists(dst) and os.path.getsize(dst) == size:
        return {"already": 1}
    try:
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        left = size
        with open(dst + ".part", "wb") as out:
            while left > 0:
                part = stream.read(min(left, 1 << 20))
                if not part:
                    raise OSError("the Xbox stopped sending")
                out.write(part)
                left -= len(part)
        os.replace(dst + ".part", dst)
    except OSError as e:
        if os.path.exists(dst + ".part"):
            os.remove(dst + ".part")
        log("music file from the Xbox failed: %s (%s)" % (rel, e))
        return {"error": str(e)}
    log("saved %s into the phone's Music folder" % rel)
    return {"copied": 1}


# ---------- MP3 copies of the Xbox's music, in a folder the user chose ----------
MP3_LOCK = threading.Lock()
MP3_LIST = ".sortovia-mp3.json"  # {song on the Xbox: {"sig": its size and time, "file": its copy here}}


def mp3_card():
    """The SD card's top folder, or ""."""
    return next((path for name, path in phone_roots() if name.startswith("SDcard")), "")


def _on_phone(path):
    """path when it's a folder on the phone or its SD card, else ""."""
    real = os.path.realpath(path or "")
    for _name, top in phone_roots():
        top = os.path.realpath(top)
        if real == top or real.startswith(top + os.sep):
            return real
    return ""


def _mp3_home(dest=""):
    """Where the copies go. "scratch": converted here, then fetched into a Kodi folder. "": the SD card (2.27.0)."""
    if dest == "scratch":
        home = os.path.join(SHARE, ".sortovia-mp3-scratch")
    elif dest:
        home = _on_phone(dest)
        if not home:
            raise ValueError("that folder isn't on the phone")
    else:
        card = mp3_card()
        if not card:
            raise OSError("the phone has no SD card in it")
        home = os.path.join(card, "Music", "Sortovia MP3")
    os.makedirs(home, exist_ok=True)
    return home


def mp3_places(path=""):
    """The places copies can go on this phone, or the folders inside one of them."""
    if not path:
        names = {"Phone": "Phone storage", "SDcard": "SD card"}
        return {"places": [{"name": names.get(n, "SD card %s" % n[6:]), "path": p} for n, p in phone_roots()]}
    top = _on_phone(path)
    try:
        return {"folders": sorted((n for n in os.listdir(top) if not n.startswith(".")
                                   and os.path.isdir(os.path.join(top, n))), key=str.lower) if top else []}
    except OSError as e:
        return {"error": str(e)}


def mp3_file(song, at, dest=""):
    """One piece of a finished copy, for the add-on to write into a Kodi folder."""
    def work(home):
        path = _inside(home, (_mp3_read(home).get(song) or {}).get("file"))
        if not path:
            raise ValueError("no copy of that song")
        with open(path, "rb") as f:
            f.seek(at)
            data = f.read(512 * 1024)
            return {"data": base64.b64encode(data).decode("ascii"), "more": bool(f.read(1))}
    return _mp3_try(work, dest)


def _mp3_read(home):
    try:
        with open(os.path.join(home, MP3_LIST), encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return {}


def _mp3_save(home, name, text):
    path = os.path.join(home, name)
    with open(path + ".part", "w", encoding="utf-8") as f:
        f.write(text)
    os.replace(path + ".part", path)


def _mp3_try(work, dest=""):
    try:
        with MP3_LOCK:
            return work(_mp3_home(dest))
    except (OSError, ValueError, subprocess.SubprocessError) as e:
        log("mp3 copies: %s" % e)
        return {"error": str(e)}


def mp3_have(dest=""):
    """{"songs": {song: sig} of the copies still here, "free": bytes left there}."""
    def work(home):
        songs = dict((k, v["sig"]) for k, v in _mp3_read(home).items() if os.path.isfile(os.path.join(home, v["file"])))
        return {"songs": songs, "free": shutil.disk_usage(home).free}
    return _mp3_try(work, dest)


def mp3_part(song, at, size, stream, dest=""):
    """One piece of a song, in order. The app passes on at most 1 MB at a time."""
    def work(home):
        if not _inside(home, song):
            raise ValueError("not a path inside the music folder")
        path = os.path.join(home, ".incoming")
        have = os.path.getsize(path) if at and os.path.exists(path) else 0
        if at != have:
            raise ValueError("a piece went missing")
        with open(path, "ab" if at else "wb") as f:
            f.write(stream.read(size))
        return {"have": os.path.getsize(path)}
    return _mp3_try(work, dest)


# Where DJ programs, Kodi and Windows look for each field. Any name not here goes into a TXXX frame of its own.
ID3_TEXT = dict(x.split(":") for x in (
    "TITLE:TIT2 ARTIST:TPE1 ALBUM:TALB ALBUMARTIST:TPE2 DATE:TDRC ORIGINALDATE:TDOR GENRE:TCON COMPOSER:TCOM "
    "LYRICIST:TEXT CONDUCTOR:TPE3 REMIXER:TPE4 GROUPING:TIT1 SUBTITLE:TIT3 LABEL:TPUB ISRC:TSRC BPM:TBPM "
    "KEY:TKEY MOOD:TMOO COPYRIGHT:TCOP ENCODEDBY:TENC LANGUAGE:TLAN MEDIA:TMED COMPILATION:TCMP "
    "ARTISTSORT:TSOP ALBUMSORT:TSOA TITLESORT:TSOT ALBUMARTISTSORT:TSO2 COMPOSERSORT:TSOC").split())
SAME_FIELD = dict(x.split(":") for x in (
    "ALBUM_ARTIST:ALBUMARTIST YEAR:DATE ORIGINALYEAR:ORIGINALDATE MIXARTIST:REMIXER CONTENTGROUP:GROUPING "
    "VERSION:SUBTITLE MIXNAME:SUBTITLE PUBLISHER:LABEL ORGANIZATION:LABEL TEMPO:BPM INITIALKEY:KEY "
    "INITIAL_KEY:KEY ENCODED-BY:ENCODEDBY UNSYNCEDLYRICS:LYRICS DESCRIPTION:COMMENT TOTALTRACKS:TRACKTOTAL "
    "TOTALDISCS:DISCTOTAL ENERGY:ENERGYLEVEL URL:WEBSITE").split())
SAME_FIELD["ALBUM ARTIST"] = "ALBUMARTIST"
MP4_FIELD = {"\xa9nam": "TITLE", "\xa9ART": "ARTIST", "\xa9alb": "ALBUM", "aART": "ALBUMARTIST",
             "\xa9day": "DATE", "\xa9gen": "GENRE", "\xa9wrt": "COMPOSER", "\xa9grp": "GROUPING",
             "\xa9cmt": "COMMENT", "\xa9lyr": "LYRICS", "\xa9too": "ENCODEDBY", "tmpo": "BPM",
             "cpil": "COMPILATION", "cprt": "COPYRIGHT", "soar": "ARTISTSORT", "soal": "ALBUMSORT",
             "sonm": "TITLESORT", "soaa": "ALBUMARTISTSORT", "soco": "COMPOSERSORT", "rtng": "ITUNESADVISORY"}
# Traktor and Windows count stars differently; each finds its own.
POPM = (("traktor@native-instruments.de", (0, 51, 102, 153, 204, 255)),
        ("Windows Media Player 9 Series", (0, 1, 64, 128, 196, 255)))


def serato_frame(value):
    """Serato keeps cues and grids in FLAC and M4A as base64 of what an MP3 holds in a GEOB frame."""
    try:
        text = "".join(value.split()).rstrip("=")
        if len(text) % 4 == 1:  # Serato leaves a stray letter
            text += "A"
        raw = base64.b64decode(text + "=" * (-len(text) % 4))
        mime, name, desc, data = raw.split(b"\0", 3)
    except (ValueError, TypeError):
        return None
    if mime != b"application/octet-stream" or not desc.startswith(b"Serato "):
        return None
    return desc.decode("latin-1"), data


def source_fields(f):
    """({NAME: [words]}, [(type, mime, data)], [(name, data)]) from a Vorbis comment or MP4 file."""
    from mutagen import flac, mp4
    fields, pictures, blobs = {}, [], []

    def add(name, values):
        name = name.upper()
        fields.setdefault(SAME_FIELD.get(name, name), []).extend(values)

    if isinstance(f.tags, mp4.MP4Tags):
        for key, value in f.tags.items():
            if key == "covr":
                pictures += [(0 if i else 3, "image/png" if c.imageformat == c.FORMAT_PNG else "image/jpeg", bytes(c))
                             for i, c in enumerate(value)]
                continue
            if key in ("trkn", "disk"):
                number, total = value[0]
                add("TRACKNUMBER" if key == "trkn" else "DISCNUMBER", [str(number)] if number else [])
                add("TRACKTOTAL" if key == "trkn" else "DISCTOTAL", [str(total)] if total else [])
                continue
            values = value if isinstance(value, list) else [value]
            name = MP4_FIELD.get(key, key)
            if key.startswith("----:"):
                mean, name = key[5:].split(":", 1)
                if mean == "com.serato.dj":
                    name = "SERATO_" + name
                elif mean != "com.apple.iTunes":
                    name = mean + ":" + name
            for v in values:
                if isinstance(v, bytes):
                    try:
                        v = v.decode("utf-8")
                    except UnicodeDecodeError:
                        blobs.append((key, bytes(v)))
                        continue
                add(name, [str(int(v)) if isinstance(v, bool) else str(v)])
    else:
        pictures = [(p.type, p.mime, p.data) for p in getattr(f, "pictures", [])]
        for key in f.tags.keys() if f.tags is not None else []:
            values = f.tags[key]
            if key.lower() == "metadata_block_picture":  # Opus and Ogg
                for v in values:
                    p = flac.Picture(base64.b64decode(v))
                    pictures.append((p.type, p.mime, p.data))
            else:
                add(key, [str(v) for v in values])
    return fields, pictures, blobs


def id3_from(f, over):
    """A whole ID3 tag from the song's own fields. over: {NAME: value} that wins over them."""
    from mutagen import id3
    fields, pictures, blobs = source_fields(f)
    for name, value in over.items():
        fields[name] = [value]
    tag = id3.ID3()

    def txxx(desc, values):
        tag.add(id3.TXXX(encoding=3, desc=desc, text=values))

    for number, total, frame in (("TRACKNUMBER", "TRACKTOTAL", "TRCK"), ("DISCNUMBER", "DISCTOTAL", "TPOS")):
        n, of = fields.pop(number, []), fields.pop(total, [])
        if n:
            text = n[0] if "/" in n[0] or not of else "%s/%s" % (n[0], of[0])
            tag.add(getattr(id3, frame)(encoding=3, text=[text]))
    for name, values in sorted(fields.items()):
        if not values:
            continue
        serato = serato_frame(values[0]) if name.startswith("SERATO_") else None
        frame = ID3_TEXT.get(name)
        if serato:
            tag.add(id3.GEOB(encoding=0, mime="application/octet-stream", filename="", desc=serato[0],
                             data=serato[1]))
        elif frame:
            tag.add(getattr(id3, frame)(encoding=3, text=["; ".join(values)]))
            if frame in ("TDRC", "TDOR") and str(tag[frame].text[0]) != values[0]:
                txxx(name, values)  # not a date ID3 can hold as written
        elif name == "COMMENT":
            for i, words in enumerate(values):
                tag.add(id3.COMM(encoding=3, lang="eng", desc=str(i + 1) if i else "", text=[words]))
        elif name == "LYRICS":
            tag.add(id3.USLT(encoding=3, lang="eng", desc="", text=values[0]))
        elif name == "WEBSITE":
            tag.add(id3.WOAS(url=values[0]))
        else:
            txxx("EnergyLevel" if name == "ENERGYLEVEL" else
                 name.lower() if name.startswith("REPLAYGAIN_") else name, values)
    # M4A's "Markers_" has 19-byte entries, MP3's 22 (318 bytes in all). Serato reads it before Markers2, so
    # it is never put under that name as is. Nothing published says how M4A marks an unset cue: not converted.
    old = tag.get("GEOB:Serato Markers_")
    if old and len(old.data) < 318:
        del tag["GEOB:Serato Markers_"]
        if "GEOB:Serato Markers2" not in tag:  # the only copy of the cues: kept where nothing misreads it
            tag.add(id3.GEOB(encoding=0, mime=old.mime, filename="", desc="M4A Serato Markers_", data=old.data))
    stars = id3_stars(fields)
    if stars:
        for email, scale in POPM:
            tag.add(id3.POPM(email=email, rating=scale[stars]))
    for key, data in blobs:
        tag.add(id3.GEOB(encoding=3, mime="application/octet-stream", filename="", desc=key, data=data))
    seen = set()
    for i, (kind, mime, data) in enumerate(sorted(pictures, key=lambda p: p[0] != 3)):
        desc = str(i + 1) if i else ""  # each picture needs a name of its own
        if (kind, data) not in seen:
            seen.add((kind, data))
            tag.add(id3.APIC(encoding=3, mime=mime, type=kind, desc=desc, data=data))
    return tag


def id3_stars(fields):
    """1-5 from RATING (kept on 0-5, 0-10 or 0-100) or FMPS_RATING (0-1); 0 for none."""
    for name, most in (("RATING", None), ("FMPS_RATING", 1)):
        try:
            value = float(fields[name][0])
        except (KeyError, IndexError, ValueError):
            continue
        most = most or next(m for m in (5, 10, 100, 255) if value <= m)
        return max(0, min(5, int(value * 5 / most + 0.5)))
    return 0


def carried_tag(src, tags):
    """The MP3's tag made from src, or None when mutagen can't read it (ffmpeg then does what it can)."""
    try:
        import mutagen
        from mutagen import id3, mp4
        from mutagen._vorbis import VCommentDict
        f = mutagen.File(src)
        over = dict((name, str(tags[k])) for k, name in (("key", "KEY"), ("bpm", "BPM"), ("energy", "ENERGYLEVEL"))
                    if tags.get(k))
        if f is None or not (f.tags is None or isinstance(f.tags, (VCommentDict, mp4.MP4Tags, id3.ID3))):
            return None
        if isinstance(f.tags, id3.ID3):  # WAV and AIFF hold ID3 already
            for name, value in over.items():
                frame = ID3_TEXT.get(name)
                f.tags.setall(frame or "TXXX:EnergyLevel", [getattr(id3, frame)(encoding=3, text=[value]) if frame
                                                           else id3.TXXX(encoding=3, desc="EnergyLevel", text=[value])])
            return f.tags
        return id3_from(f, over)
    except Exception as e:
        log("tags for the mp3: %s" % e)
        return None


def id3_v23(path):
    """The same tag as ID3 2.3, for older players. Lists are joined with " / "; what 2.3 lacks goes into TXXX."""
    from mutagen import id3
    tag = id3.ID3(path)
    for frame in ("TSOA", "TSOP", "TSOT", "TMOO", "TDRL", "TDTG", "TSST", "TDEN", "TPRO"):
        if frame in tag:
            tag.add(id3.TXXX(encoding=1, desc=frame, text=[str(x) for x in tag[frame].text]))
            tag.delall(frame)
    for frame, name in (("TDRC", "DATE"), ("TDOR", "ORIGINALDATE")):
        if frame in tag and len(str(tag[frame].text[0])) > 4:
            tag.add(id3.TXXX(encoding=1, desc=name, text=[str(tag[frame].text[0])]))
    tag.update_to_v23()
    tag.save(path, v2_version=3, v23_sep=" / ")


def mp3_convert(src, out, tags, rate):
    """src as an MP3 with its tags and cover. Key, tempo and energy go where DJ programs look for them."""
    with open(src, "rb") as f:
        ogg = f.read(4) == b"OggS"  # Opus and Ogg keep their tags with the sound
    carried = carried_tag(src, tags)
    cmd = [ffmpeg() or "ffmpeg", "-y", "-loglevel", "error", "-i", src, "-map", "0:a:0"]
    cmd += [] if carried is not None else ["-map", "0:v?", "-c:v", "copy"]
    cmd += ["-c:a", "libmp3lame", "-b:a", "%dk" % rate, "-id3v2_version", "4",
            "-map_metadata", "-1" if carried is not None else "0:s:a:0" if ogg else "0"]
    for frame, field, old in (("TKEY", "key", ("INITIALKEY", "KEY")), ("TBPM", "bpm", ("BPM", "TEMPO")),
                              ("EnergyLevel", "energy", ("ENERGYLEVEL", "ENERGY"))):
        if tags.get(field) and carried is None:
            for name in old:
                cmd += ["-metadata", name + "="]
            cmd += ["-metadata", "%s=%s" % (frame, tags[field])]
    r = subprocess.run(cmd + ["-f", "mp3", out], capture_output=True, timeout=600)
    if r.returncode or not os.path.exists(out) or not os.path.getsize(out):
        raise OSError("couldn't convert it: %s" % r.stderr.decode("utf-8", "replace").strip()[-200:])
    if carried is None:
        add_tags(out, lists_of(src))
    else:
        carried.save(out, v2_version=4)


def lists_of(path):
    """What ffmpeg can't carry across: every artist by itself, and the words where players look for them."""
    try:
        import mutagen
        tags = mutagen.File(path).tags
    except Exception:
        return {}

    def get(*keys):
        for key in keys:
            try:
                value = tags.get(key) if tags else None
            except ValueError:  # not a name this kind of file can have
                continue
            if value:
                return [x.decode("utf-8", "replace") if isinstance(x, bytes) else str(x) for x in value]
        return []
    return {"artists": get("artists", "----:com.apple.iTunes:ARTISTS"),
            "albumartist": (get("albumartists", "----:com.apple.iTunes:ALBUMARTISTS") or [""])[0],
            "lyrics": (get("lyrics", "unsyncedlyrics", "\xa9lyr") or [""])[0],
            "comment": (get("comment", "\xa9cmt") or [""])[0]}


def embed_lyrics(path, words):
    """Put the words inside the MP3, unless it has some already."""
    try:
        from mutagen import id3
        try:
            tag = id3.ID3(path, translate=False)
        except id3.ID3NoHeaderError:
            tag = id3.ID3()
        if any(x.text for x in tag.getall("USLT") + tag.getall("SYLT")) or any(
                x.desc.lower() in ("lyrics", "unsyncedlyrics") for x in tag.getall("TXXX")):
            return
        old = tag.version[1] == 3
        tag.add(id3.USLT(encoding=1 if old else 3, lang="eng", desc="", text=words))
        tag.save(path, v2_version=3 if old else 4)
    except Exception as e:  # the lyrics file beside it still goes
        log("lyrics into the mp3: %s" % e)


def mp3_make(b):
    """The song just sent, as an MP3 in its place. An MP3 is kept as it is."""
    def work(home):
        song, sent, out = b.get("song"), os.path.join(home, ".incoming"), os.path.join(home, ".making")
        if not _inside(home, song):
            raise ValueError("not a path inside the music folder")
        if not os.path.exists(sent) or os.path.getsize(sent) != b.get("size"):
            raise ValueError("the song didn't arrive whole")
        saved = _mp3_read(home)
        stem, ext = os.path.splitext(song)
        rel = stem + ".mp3"
        if any(v["file"].lower() == rel.lower() and k != song for k, v in saved.items()):
            rel = "%s (%s).mp3" % (stem, ext[1:].lower())
        dst = os.path.join(home, rel)
        # a file already there that this didn't make (the library's own song) is left as it is
        theirs = os.path.exists(dst) and not any(
            v["file"].lower() == rel.lower() and not v.get("theirs") for v in saved.values())
        words = dict((k, v) for k, v in (b.get("lyrics") or {}).items()
                     if k in (".lrc", ".txt") and isinstance(v, str) and v.strip())
        mine = list((saved.get(song) or {}).get("lyrics") or [])
        try:
            if not theirs:
                if ext.lower() == ".mp3":
                    os.replace(sent, out)
                else:
                    mp3_convert(sent, out, b.get("tags") or {}, int(b.get("rate") or 320))
                if words:
                    embed_lyrics(out, words.get(".lrc") or words[".txt"])
                if b.get("id3") == 3:
                    try:
                        id3_v23(out)
                    except Exception as e:  # no tags, or no mutagen: the copy still goes
                        log("id3 2.3: %s" % e)
                os.makedirs(os.path.dirname(dst), exist_ok=True)
                os.replace(out, dst)
                for e, text in sorted(words.items()):
                    beside = rel[:-4] + e
                    try:
                        with open(os.path.join(home, beside), "x", encoding="utf-8", newline="") as f:
                            f.write(text)
                        mine.append(beside)
                    except FileExistsError:
                        pass
        finally:
            for path in (sent, out):
                if os.path.exists(path):
                    os.remove(path)
        saved[song] = dict({"sig": b.get("sig") or "", "file": rel}, **({"theirs": True} if theirs else {}))
        if mine:
            saved[song]["lyrics"] = mine
        _mp3_save(home, MP3_LIST, json.dumps(saved))
        return {"made": rel}
    return _mp3_try(work, b.get("dest") or "")


def mp3_remove(songs, dest=""):
    """Take out copies of songs that left the library. Only files made here, never others in the folder."""
    def work(home):
        saved, n = _mp3_read(home), 0
        for song in songs:
            entry = saved.pop(song, None) or {}
            path = None if entry.get("theirs") else _inside(home, entry.get("file"))
            for rel in entry.get("lyrics") or []:  # only the ones written here
                words = _inside(home, rel)
                if words and os.path.isfile(words):
                    os.remove(words)
            if path and os.path.isfile(path):
                os.remove(path)
                n += 1
                try:
                    os.removedirs(os.path.dirname(path))  # stops at the first folder with something in it
                except OSError:
                    pass
        _mp3_save(home, MP3_LIST, json.dumps(saved))
        return {"removed": n}
    return _mp3_try(work, dest)


def mp3_playlists(lists, dest=""):
    """{name: [[song, "Artist - Title"]]} as M3U8 files next to the copies. One deleted in Kodi goes here too; others are left alone."""
    def work(home):
        saved, folder, missing = _mp3_read(home), os.path.join(home, "Playlists"), 0
        os.makedirs(folder, exist_ok=True)
        try:
            with open(os.path.join(home, ".sortovia-playlists.json"), encoding="utf-8") as f:
                before = json.load(f)
        except (OSError, ValueError):
            before = []
        names = []
        for name, songs in lists.items():
            here = [(s, label) for s, label in songs if s in saved]
            rows = [x for s, label in here for x in ("#EXTINF:-1," + " ".join(label.split()), "../" + saved[s]["file"])]
            missing += len(songs) - len(here)
            names.append((re.sub(r'[\\/:*?"<>|]+', "_", name).strip(". ") or "Playlist") + ".m3u8")
            _mp3_save(folder, names[-1], "\n".join(["#EXTM3U"] + rows) + "\n")
        for gone in set(before) - set(names):
            if os.path.isfile(os.path.join(folder, gone)):
                os.remove(os.path.join(folder, gone))
        _mp3_save(home, ".sortovia-playlists.json", json.dumps(names))
        return {"saved": len(names), "missing": missing}
    return _mp3_try(work, dest)


# ---------- torrent search (same public indexes/categories as Sortovia's Search page) ----------
def torrent_search(query, category="Everything"):
    """Search built-in public indexes concurrently; preserve partial results when a source is offline."""
    q = (query or "").strip()
    if len(q) < 2:
        return [], {}
    # Match Kodi's category to the indexes it enables. The safe indexes do not expose adult categories.
    categories = {
        "Everything": ("knaben", "tpb", "nyaa", "tcsv", "yts", "rutracker"),
        "Movies": ("knaben", "tpb", "tcsv", "yts"),
        "TV": ("knaben", "tpb", "tcsv"),
        "Music": ("knaben", "tpb", "nyaa", "tcsv", "rutracker"),
        "Tutorials": ("knaben", "tpb", "nyaa", "tcsv", "yts", "rutracker"),
        "Comics": ("knaben", "tpb", "nyaa", "tcsv", "yts"),
    }
    category = category if category in categories else "Everything"
    indexes = categories[category]
    clean_q = q[1:-1].strip() if len(q) > 1 and q[0] in '\"“' and q[-1] in '\"”' else q
    if not (len(q) > 1 and q[0] in '\"“' and q[-1] in '\"”'):
        clean_q = re.sub(r"(?i)^it['’]s\s+", "", clean_q)
        clean_q = re.sub(r"['’]", "", clean_q)
    headers = {"User-Agent": "Mozilla/5.0 (Sortovia Helper)"}
    trackers = ("udp://tracker.opentrackr.org:1337/announce", "udp://open.stealth.si:80/announce",
                "udp://tracker.torrent.eu.org:451/announce")
    def get(url, data=None, json_body=False):
        h = dict(headers)
        if json_body:
            h["Content-Type"] = "application/json"
        req = urllib.request.Request(url, data=data, headers=h)
        with urllib.request.urlopen(req, timeout=12) as r:
            return r.read()
    def number(value):
        try:
            return int(float(value or 0))
        except (TypeError, ValueError):
            try:
                import calendar, email.utils
                parsed = email.utils.parsedate_tz(str(value))
                if parsed:
                    return int(email.utils.mktime_tz(parsed))
                m = re.match(r"^(\d{4})-(\d\d)-(\d\d)(?:[T ](\d\d):(\d\d)(?::(\d\d))?)?", str(value))
                if m:
                    return calendar.timegm(tuple(int(x or 0) for x in m.groups()) + (0, 0, 0))
            except Exception:
                pass
            return 0
    def hit(title, infohash, size=0, seeds=0, source="", magnet="", added=0, leechers=0):
        if not title or not re.match(r"^[0-9a-fA-F]{40}$", str(infohash or "")):
            return None
        name = str(title)
        link = magnet or ("magnet:?xt=urn:btih:" + str(infohash).lower() + "&dn=" + quote(name))
        if link.startswith("magnet:") and "&tr=" not in link:
            link += "".join("&tr=" + quote(tracker, safe="") for tracker in trackers)
        return {"kind":"tor", "title":name, "hash":str(infohash).lower(), "magnet":link,
                "size":number(size), "seeders":number(seeds), "leechers":number(leechers),
                "source":source, "added":number(added)}
    def one(ix):
        out = []
        if ix == "knaben":
            body = json.dumps({"search_type":"100%", "search_field":"title", "query":clean_q,
                "size":50, "from":0, "order_by":"seeders", "order_direction":"desc",
                "hide_unsafe":True, "hide_xxx":True}).encode()
            data = json.loads(get("https://api.knaben.org/v1", body, True))
            for h in data.get("hits", []):
                x = hit(h.get("title"), h.get("hash"), h.get("bytes"), h.get("seeders"),
                        "Knaben", h.get("magnetUrl", ""), h.get("date"), h.get("peers"))
                if x: out.append(x)
        elif ix == "rutracker":  # Knaben marks all of RuTracker "unsafe", so the search above never shows it
            body = json.dumps({"search_type":"100%", "search_field":"title", "query":clean_q,
                "size":300, "from":0, "order_by":"seeders", "order_direction":"desc",
                "hide_unsafe":False, "hide_xxx":True}).encode()
            data = json.loads(get("https://api.knaben.org/v1", body, True))
            for h in data.get("hits", []):
                if "rutracker" not in str(h.get("tracker")).lower():
                    continue
                x = hit(h.get("title"), h.get("hash"), h.get("bytes"), h.get("seeders"),
                        "RuTracker", h.get("magnetUrl", ""), h.get("date"), h.get("peers"))
                if x: out.append(x)
        elif ix == "tpb":
            cats = {"Music":"100", "Movies":"200", "TV":"200"}
            rows = json.loads(get("https://apibay.org/q.php?q=%s&cat=%s" %
                                  (quote(clean_q), cats.get(category, "0"))))
            for h in rows:
                x = hit(h.get("name"), h.get("info_hash"), h.get("size"), h.get("seeders"),
                        "The Pirate Bay", "", h.get("added"), h.get("leechers"))
                if x: out.append(x)
        elif ix == "tcsv":
            data = json.loads(get("https://torrents-csv.com/service/search?q=%s&size=50&page=1" % quote(clean_q)))
            for h in data.get("torrents", []):
                x = hit(h.get("name"), h.get("infohash"), h.get("size_bytes"), h.get("seeders"),
                        "Torrents-CSV", "", h.get("created_unix"), h.get("leechers"))
                if x: out.append(x)
        elif ix == "yts" and category in ("Everything", "Movies", "Tutorials", "Comics"):
            path = "/api/v2/list_movies.json?limit=20&query_term=" + quote(clean_q)  # yts.mx is gone
            try:
                data = json.loads(get("https://movies-api.accel.li" + path))
            except Exception:
                data = json.loads(get("https://yts.pw" + path))
            for movie in (data.get("data") or {}).get("movies", []):
                for t in movie.get("torrents", []):
                    title = "%s (%s) %s %s" % (movie.get("title"), movie.get("year"), t.get("quality"), t.get("type", ""))
                    x = hit(title, t.get("hash"), t.get("size_bytes"), t.get("seeds"), "YTS", "",
                            t.get("date_uploaded_unix"), t.get("peers"))
                    if x: out.append(x)
        elif ix == "nyaa" and category in ("Everything", "Music", "Tutorials", "Comics"):
            root = ET.fromstring(get("https://nyaa.si/?page=rss&q=" + quote(clean_q)))
            for item in root.iter("item"):
                attrs = {e.tag.split("}")[-1]: (e.text or "").strip() for e in item}
                for e in item:
                    if e.tag.split("}")[-1] == "attr": attrs[e.get("name")] = e.get("value")
                link = attrs.get("magneturl") or ""
                if not link.startswith("magnet:"): link = ""
                m = re.search(r"btih:([0-9a-fA-F]{40})", link)
                x = hit(attrs.get("title"), attrs.get("infoHash") or attrs.get("infohash") or (m.group(1) if m else ""),
                        attrs.get("size", 0), attrs.get("seeders", 0), "Nyaa", link,
                        0, attrs.get("leechers", 0))
                if x: out.append(x)
        return out
    results, problems = [], {}
    labels = {"knaben":"Knaben", "tpb":"The Pirate Bay", "nyaa":"Nyaa",
              "tcsv":"Torrents-CSV", "yts":"YTS", "rutracker":"RuTracker"}
    def safe_one(ix):
        try:
            return one(ix), ""
        except Exception as e:
            return [], str(e).strip() or type(e).__name__
    with concurrent.futures.ThreadPoolExecutor(max_workers=len(indexes)) as pool:
        for ix, (rows, error) in zip(indexes, pool.map(safe_one, indexes)):
            results.extend(rows)
            if error:
                problems[labels.get(ix, ix)] = error[:120]
    best = {}
    for r in results:
        k = r["hash"]
        if k not in best or r["seeders"] > best[k]["seeders"]: best[k] = r
    return sorted(best.values(), key=lambda r: -r["seeders"])[:100], problems


# ---------- HTTP ----------
class Handler(BaseHTTPRequestHandler):
    server_version = "SortoviaYT/1"

    def log_message(self, fmt, *args):
        pass

    def _authed(self):
        h = self.headers.get("Authorization", "")
        try:
            user, _, pw = base64.b64decode(h.split(" ", 1)[1]).decode().partition(":")
        except Exception:
            user = pw = None
        if user == "kodi" and pw == password():
            return True
        self.send_response(401)
        self.send_header("WWW-Authenticate", 'Basic realm="kodisorter-youtube"')
        self.end_headers()
        return False

    def _send(self, obj, code=200):
        body = json.dumps(obj).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _body(self):
        n = int(self.headers.get("Content-Length") or 0)
        try:
            return json.loads(self.rfile.read(n) or b"{}")
        except ValueError:
            return {}

    def _yt_only(self, path):
        """The app's copy answers only /yt/*: the app does downloads, files and Music itself."""
        if YT_ONLY and not path.startswith("/yt/"):
            self._send({"error": "not found"}, 404)
            return True
        return False

    def do_GET(self):
        if not self._authed():
            return
        u = urlparse(self.path)
        if self._yt_only(u.path):
            return
        q = parse_qs(u.query)
        if u.path == "/yt/ping":
            try:
                ver = subprocess.run(ytdlp_cmd() + ["--version"], capture_output=True, text=True, timeout=60).stdout.strip()
            except (OSError, subprocess.TimeoutExpired):
                ver = ""
            return self._send({"ok": True, "cookies": cookies_status(), "yt_dlp": ver,
                               "node": bool(js_runtime()), "folder": OUT, "by": "app" if YT_ONLY else "termux"})
        if u.path == "/yt/search":
            cookies_status()
            try:
                where = q.get("where", [""])[0]
                if where == "info":  # one result's details page
                    return self._send({"results": [], "info": video_info(q.get("q", [""])[0])})
                if where == "direct":  # the other place only: [] when it isn't there
                    return self._send({"results": mark_protected(direct_songs(q.get("q", [""])[0], strict=True))})
                if where == "soundcloud":  # the mark tells the add-on this app has it
                    return self._send({"results": mark_protected(soundcloud_search(q.get("q", [""])[0])), "soundcloud": True})
                if where == "music":  # YouTube Music alone
                    return self._send({"results": mark_protected(music_search(q.get("q", [""])[0]))})
                if where == "open":  # one of its artists or albums
                    return self._send(open_there(q.get("q", [""])[0]))
                args = q.get("q", [""])[0], min(int(q.get("n", ["15"])[0]), 40), q.get("order", ["best"])[0]
                lists = q.get("lists", [""])[0] == "1"
                res = search_songs(*args, lists=lists) if where == "songs" else search_all(*args, lists=lists) if where == "all" else search(*args)
                return self._send({"results": mark_protected(res), "orders": ORDERS, "note": DIRECT_NOTE["text"] if where == "songs" else ""})
            except Exception as e:
                return self._send({"error": str(e)}, 502)
        if u.path == "/yt/torrents":
            try:
                results, errors = torrent_search(q.get("q", [""])[0], q.get("category", ["Everything"])[0])
                return self._send({"results": results, "errors": errors, "sources": ["Knaben", "The Pirate Bay",
                    "Nyaa", "Torrents-CSV", "YTS"]})
            except Exception as e:
                return self._send({"error": str(e)}, 502)
        if u.path == "/yt/jobs":
            with LOCK:  # 2.1.0: a done one whose file has gone (moved to the Xbox, deleted) says so
                jobs = [listed(j) for j in JOBS if not (j.get("trailer") or j.get("preview"))]
            return self._send({"jobs": jobs})  # not with LOCK held: a slow Xbox would hold every download up
        if u.path == "/yt/meta":
            return self._send(dict(META_STATE, meta=META))
        if u.path == "/yt/direct":  # the helper app's sign-in button and the add-on ask this
            return self._send(SONGS_FROM.status() if SONGS_FROM else {"signed_in": False})
        if u.path == "/yt/leftovers":
            return self._send({"leftovers": leftovers()})
        if u.path == "/tor/jobs":
            try:
                return self._send({"installed": bool(tool("aria2c")), "jobs": tor_jobs(), "folder": TOR_OUT,
                                   "space": {"free": free_bytes(), "min": min_free(), "low": SPACE["low"] or space_low()}})
            except Exception as e:
                return self._send({"installed": bool(tool("aria2c")), "jobs": [], "error": str(e)})
        self._send({"error": "not found"}, 404)

    def do_PUT(self):
        if not self._authed():
            return
        u = urlparse(self.path)
        if self._yt_only(u.path):
            return
        if u.path == "/yt/mp3/part":
            q = parse_qs(u.query)
            return self._send(mp3_part(q.get("to", [""])[0], int(q.get("at", ["0"])[0]), int(self.headers.get("Content-Length") or 0), self.rfile,
                                       q.get("dest", [""])[0]))
        if u.path == "/phone/music/file":
            rel =parse_qs(u.query).get("to", [""])[0]
            return self._send(save_to_music(rel, int(self.headers.get("Content-Length") or 0), self.rfile))
        self._send({"error": "not found"}, 404)

    def do_POST(self):
        if not self._authed():
            return
        u = urlparse(self.path)
        if self._yt_only(u.path):
            return
        b = self._body()
        if u.path.startswith("/yt/mp3/"):
            dest = b.get("dest") or ""
            work = {"have": lambda: mp3_have(dest), "make": lambda: mp3_make(b),
                    "remove": lambda: mp3_remove(b.get("songs") or [], dest),
                    "playlists": lambda: mp3_playlists(b.get("lists") or {}, dest),
                    "places": lambda: mp3_places(b.get("path") or ""),
                    "file": lambda: mp3_file(b.get("song"), int(b.get("at") or 0), dest)}.get(u.path[8:])
            return self._send(work() if work else {"error": "not found"}, 200 if work else 404)
        if u.path == "/yt/add":
            url = (b.get("url") or "").strip()
            if not re.match(r"https?://", url):
                url = "https://www.youtube.com/watch?v=" + url if re.match(r"^[\w-]{11}$", url) else ""
            if not url:
                return self._send({"error": "that isn't a YouTube link"}, 400)
            cookies_status()
            return self._send({"job": add_job(url, b.get("title", ""), b.get("quality"), b.get("tags"))})
        if u.path in ("/yt/pause", "/yt/resume"):
            pause = u.path == "/yt/pause"
            with LOCK:
                hit = [j for j in JOBS if (b.get("all") or j["id"] == b.get("id")) and not j.get("preview") and
                       j["state"] in (("queued", "downloading") if pause else ("paused",))]
                for j in hit:
                    if pause and j["state"] == "downloading" and proc_of(j["id"]):
                        proc_of(j["id"]).terminate()  # yt-dlp keeps the part file and carries on from it later
                    j["state"] = "paused" if pause else "queued"
                    j["speed"] = j["eta"] = ""
                save_jobs()
            if hit:
                log("%s %d download(s)" % ("paused" if pause else "resumed", len(hit)))
                WAKE.set()
            return self._send({"ok": bool(hit), "count": len(hit)})
        if u.path == "/yt/cancel":
            with LOCK:
                job = next((j for j in JOBS if j["id"] == b.get("id")), None)
                if job and job["state"] == "downloading" and proc_of(job["id"]):
                    job["state"] = "cancelled"
                    proc_of(job["id"]).terminate()
                elif job:
                    JOBS.remove(job)
                    if job["state"] != "done" and not b.get("keep"):  # keep: Try again carries on from it
                        drop_job_files(job)
                save_jobs()
            if job:
                log("removed %s download: %s" % (job["state"], job.get("title") or job["url"]))
            return self._send({"ok": bool(job)})
        if u.path == "/yt/next":
            return self._send({"ok": bool(try_next(b.get("id")))})
        if u.path == "/yt/move":
            return self._send({"ok": move_job(b.get("id"), b.get("to"))})
        if u.path == "/yt/stream":
            return self._send(stream(b.get("id")))
        if u.path == "/yt/preview":
            return self._send(preview((b.get("url") or "").strip(), str(b.get("title") or "")))
        if u.path == "/yt/trailer":
            return self._send(trailer(b.get("id")))
        if u.path == "/yt/start_now":
            job = None
            with LOCK:  # 2.4.12: it downloads beside the running one(s); nothing is stopped
                job = next((j for j in JOBS if j["id"] == b.get("id") and j["state"] in ("queued", "paused")), None)
                if job:
                    job["state"], job["error"] = "downloading", ""
                    save_jobs()
            if job:
                threading.Thread(target=run_extra, args=(job,), daemon=True).start()
            return self._send({"ok": bool(job)})
        if u.path == "/yt/leftovers/delete":
            return self._send({"ok": delete_leftover(b.get("key") or "")})
        if u.path in ("/yt/direct/login", "/yt/direct/logout") and SONGS_FROM:
            try:
                return self._send(SONGS_FROM.login() if u.path.endswith("login") else SONGS_FROM.sign_out() or {"ok": True})
            except Exception as e:
                return self._send({"error": str(e)}, 502)
        if u.path == "/yt/settings":
            s = settings()
            for g in quality_groups(s):
                if g["key"] != "quality" and b.get(g["key"]) in dict(g["qualities"]):
                    s[g["key"]] = b[g["key"]]
                    save_settings(s)
                    log("%s quality: %s" % (g["name"], dict(g["qualities"])[s[g["key"]]]))
            for k, n in (b.get("at_once") if isinstance(b.get("at_once"), dict) else {}).items():
                if k in AT_ONCE and n in range(1, AT_ONCE_MOST + 1):
                    s["at_once"][k] = int(n)
                    save_settings(s)
                    log("downloads at a time, %s: %d" % (k, n))
                    WAKE.set()
            if b.get("quality") in QUALITIES:
                s["quality"] = b["quality"]
                save_settings(s)
                log("download quality: %s" % QUALITIES[s["quality"]][0])
            if b.get("order") in dict(ORDERS):
                s["order"] = b["order"]
                save_settings(s)
            s.setdefault("order", "best")
            return self._send({"settings": s, "qualities": [[k, v[0]] for k, v in QUALITIES.items()], "groups": quality_groups(s),
                               "orders": ORDERS})
        if u.path == "/yt/cookies":
            # "Import cookies now": look in Download right away and say what happened
            st = cookies_status()
            return self._send({"cookies": st})
        if u.path == "/yt/meta":
            # look up the channel and upload date of videos downloaded before this was saved
            names = [n for n in (b.get("files") or []) if isinstance(n, str)]
            if b.get("all"):
                names += [f for f in os.listdir(OUT) if re.search(r"\.(mp4|mkv|webm)$", f, re.I)] if os.path.isdir(OUT) else []
                names += [j["file"] for j in JOBS if j.get("state") == "done" and j.get("file")]
            if not META_STATE["busy"]:
                threading.Thread(target=look_up, args=(sorted(set(names)),), daemon=True).start()
                META_STATE["busy"] = True
            return self._send(dict(META_STATE, meta=META))
        if u.path == "/tor/limit":  # how many download at once: {"n": 1-20} sets it, {} just asks
            n = b.get("n")
            if n:
                n = max(1, min(20, int(n)))
                with open(TOR_LIMIT_FILE, "w") as f:
                    f.write(str(n))
                if aria_start():
                    aria("aria2.changeGlobalOption", {"max-concurrent-downloads": str(n)})
                log("downloads at once: %d" % n)
            return self._send({"n": tor_at_once()})
        if u.path == "/tor/mode":  # 2.3.0: {"rd_only": bool} sets it, {} just asks
            if "rd_only" in b and bool(b["rd_only"]) != rd_only():
                set_rd_only(bool(b["rd_only"]))
            return self._send({"rd_only": rd_only()})
        if u.path == "/tor/position":  # {"id", "to": "top" | "up" | "down" | "bottom"}: where it is in the queue
            try:
                how, n = {"top": ("POS_SET", 0), "up": ("POS_CUR", -1), "down": ("POS_CUR", 1)}.get(
                    b.get("to"), ("POS_END", 0))
                return self._send({"ok": aria("aria2.changePosition", b.get("id") or "", n, how)})
            except Exception as e:
                return self._send({"error": str(e)}, 502)
        if u.path.startswith("/tor/"):
            if not aria_start():
                return self._send({"error": "aria2 isn't installed on the phone: in Termux type  pkg install aria2"}, 400)
            try:
                if u.path == "/tor/add":
                    uri = (b.get("uri") or "").strip()
                    if not re.match(r"^(magnet:\?|https?://)", uri):
                        return self._send({"error": "that isn't a magnet link or a torrent address"}, 400)
                    kind = "Real-Debrid" if b.get("kind") == "Real-Debrid" else "Torrents"
                    if rd_only() and (kind != "Real-Debrid" or uri.startswith("magnet:")):
                        return self._send({"error": "the phone's own downloader does Real-Debrid only (it's outside "
                                                    "your VPN): torrents go to BiglyBT", "rd_only": True}, 409)
                    sub = re.sub(r'[\\/:*?"<>|]+', " ", b.get("group") or "").strip()
                    opts = {"dir": os.path.join(TOR_WORK, kind, sub) if sub else os.path.join(TOR_WORK, kind)}
                    if rd_only():
                        opts["follow-torrent"] = "false"  # a link that turns out to be a .torrent isn't started
                    if b.get("out"):
                        opts["out"] = re.sub(r'[\\/:*?"<>|]+', " ", b["out"]).strip()
                    want = (opts.get("out") or b.get("name") or "").lower()
                    if kind == "Real-Debrid" and want:  # already queued in that folder under that name: not a second copy
                        for d in aria("aria2.tellActive", ["gid", "files", "dir"]) + aria("aria2.tellWaiting", 0, 1000, ["gid", "files", "dir"]):
                            if os.path.basename((d.get("files") or [{}])[0].get("path") or "").lower() == want and \
                                    os.path.normcase(d.get("dir") or opts["dir"]) == os.path.normcase(opts["dir"]):
                                return self._send({"id": d["gid"], "already": True})
                        # 2.3.22: finished and still in Download (a whole season sent twice made a second copy of each)
                        done = os.path.join(SHARE, kind, sub, opts.get("out") or b.get("name") or "")
                        if opts.get("out") and os.path.isfile(done) and os.path.getsize(done) > 0:
                            return self._send({"id": "", "already": True, "done": True})
                    if kind == "Real-Debrid":  # a plain file from a server: never waits behind torrents with no peers
                        # behind the Real-Debrid files already waiting (a pack keeps its order), ahead of torrents
                        rd_dir = os.path.normcase(os.path.join(TOR_WORK, "Real-Debrid"))
                        ahead = 0
                        try:
                            for d in aria("aria2.tellWaiting", 0, 1000, ["gid", "dir"]):
                                if os.path.normcase(d.get("dir") or "").startswith(rd_dir):
                                    ahead += 1
                        except Exception:
                            ahead = 0
                        gid = aria("aria2.addUri", [uri], opts, ahead)
                    else:
                        gid = aria("aria2.addUri", [uri], opts)
                    log("torrent added: %s" % (b.get("name") or uri[:60]))
                    return self._send({"id": gid})
                if u.path == "/tor/retry" and b.get("gaveup"):  # every "tried 3x" one back on the queue
                    return self._send({"ok": sum(1 for h in list(_gave_up()["items"]) if tor_try_gave_up(h))})
                if str(b.get("id") or "").startswith("gaveup:"):
                    h = b["id"][len("gaveup:"):]
                    if u.path == "/tor/retry":
                        return self._send({"ok": int(bool(tor_try_gave_up(h)))})
                    if u.path == "/tor/remove":
                        st = _gave_up()
                        n = int(st["items"].pop(h, None) is not None)
                        _gave_up_save(st)
                        return self._send({"ok": n})
                if u.path == "/tor/retry":  # failed downloads again, from the part already on the phone
                    return self._send({"ok": tor_retry_all() if b.get("all") else int(bool(tor_retry(b.get("id"))))})
                kb = lambda n: "%dK" % max(0, int(n or 0))  # aria2 speeds; 0 = no limit
                if u.path == "/tor/option":  # {"id", "down", "up"} KB/s for one download
                    return self._send({"ok": aria("aria2.changeOption", b.get("id") or "", {
                        "max-download-limit": kb(b.get("down")), "max-upload-limit": kb(b.get("up"))})})
                if u.path == "/tor/global":  # {"down"?, "up"?} KB/s for everything
                    opts = {}
                    if "down" in b:
                        opts["max-overall-download-limit"] = kb(b["down"])
                    if "up" in b:
                        opts["max-overall-upload-limit"] = kb(b["up"])
                    return self._send({"ok": aria("aria2.changeGlobalOption", opts) if opts else "OK"})
                if u.path == "/tor/files":  # {"id", "indices" (0-based), "wanted"}: which files to download
                    gid = b.get("id") or ""
                    fs = aria("aria2.getFiles", gid)
                    want = set(int(f["index"]) - 1 for f in fs if f.get("selected") == "true")
                    idx = set(int(i) for i in b.get("indices") or [])
                    want = (want | idx) if b.get("wanted", True) else (want - idx)
                    if not want:
                        return self._send({"error": "at least one file has to stay"}, 400)
                    running = aria("aria2.tellStatus", gid, ["status"]).get("status") == "active"
                    if running:  # aria2 only changes the files of a paused or waiting download
                        aria("aria2.forcePause", gid)
                        for _ in range(20):
                            if aria("aria2.tellStatus", gid, ["status"]).get("status") != "active":
                                break
                            time.sleep(0.25)
                    try:
                        ok = aria("aria2.changeOption", gid, {"select-file": ",".join(str(i + 1) for i in sorted(want))})
                    finally:
                        if running:
                            aria("aria2.unpause", gid)
                    return self._send({"ok": ok})
                if u.path == "/tor/details":  # {"id"}: files, peers, limits for one download
                    gid = b.get("id") or ""
                    st = aria("aria2.tellStatus", gid, ["files", "status"])
                    try:
                        opt = aria("aria2.getOption", gid)
                    except Exception:
                        opt = {}
                    try:
                        peers = aria("aria2.getPeers", gid)
                    except Exception:
                        peers = []
                    root = os.path.commonpath([os.path.dirname(f["path"]) for f in st.get("files") or [] if f.get("path")] or ["/"])
                    files = [{"index": int(f["index"]) - 1, "name": os.path.relpath(f["path"], root) if f.get("path") else "?",
                              "length": int(f.get("length") or 0), "done": int(f.get("completedLength") or 0),
                              "wanted": f.get("selected") == "true"} for f in st.get("files") or []]
                    return self._send({"files": files, "peers": [
                        {"ip": p.get("ip", "?"), "client": "seed" if p.get("seeder") == "true" else "",
                         "down": int(p.get("downloadSpeed") or 0)} for p in peers],
                        "down_limit": opt.get("max-download-limit", "0"), "up_limit": opt.get("max-upload-limit", "0")})
                gids = [j["id"] for j in tor_jobs() if j["state"] != "gaveup"] if b.get("all") else [b.get("id")]
                method = {"/tor/pause": "aria2.forcePause", "/tor/resume": "aria2.unpause",
                          "/tor/remove": "aria2.forceRemove"}.get(u.path)
                if not method:
                    return self._send({"error": "not found"}, 404)
                done = 0
                if u.path == "/tor/remove":
                    old = [g for g in gids if str(g).startswith("done:")]
                    if old or gids:
                        _done_forget(gids)
                    done += len(old)
                    gids = [g for g in gids if not str(g).startswith("done:")]
                if u.path == "/tor/remove" and not b.get("keep"):  # an unfinished one's part goes too, unless kept
                    for g in gids:
                        tor_drop_part(g)
                for g in gids:
                    try:
                        aria(method, g)
                        done += 1
                    except Exception:
                        try:
                            aria("aria2.removeDownloadResult", g)  # finished or failed: just off the list
                            done += 1
                        except Exception:
                            pass
                return self._send({"ok": done})
            except Exception as e:
                return self._send({"error": str(e)}, 502)
        if u.path == "/phone/scan":  # {"exts"}: media on internal storage and the SD card(s), in one pass
            roots = phone_roots()
            return self._send({"files": scan_phone(roots, b.get("exts") or []), "roots": [n for n, _ in roots]})
        if u.path == "/phone/delete":  # {"files": [paths from the scan], "keep_music"?}: Move, after the copies
            return self._send(delete_copied(b.get("files") or [], bool(b.get("keep_music"))))
        if u.path == "/phone/whole":  # {"stop"?}: the read-only share of the whole phone (port 8086)
            return self._send(whole_share(bool(b.get("stop"))))
        if u.path == "/phone/music":
            # Sortovia moving music off the phone: keep a copy in the phone's own Music folder first
            return self._send(copy_to_music(b.get("files") or [], bool(b.get("whole"))))
        if u.path == "/files/unpack":
            return self._send(unpack_music(b.get("src") or ""))
        if u.path == "/files/move":
            # a finished torrent's folder into Download/Torrents, done here on the phone (the share's own move
            # can't handle some names, like ones with @ in them)
            return self._send(move_in_share(b.get("src") or "", b.get("dst") or ""))
        if u.path == "/files/delete":  # a download the user deleted from the Xbox's list, with its part files
            return self._send(delete_in_share(b.get("path") or ""))
        if u.path == "/yt/clear":
            with LOCK:
                drop = set(b.get("states") or ("done", "failed", "cancelled"))  # 2.1.0: {"states": ["done"]}
                JOBS[:] = [j for j in JOBS if j["state"] in ("queued", "downloading", "paused") or j["state"] not in drop]
                save_jobs()
            return self._send({"ok": True})
        self._send({"error": "not found"}, 404)


def move_in_share(src, dst):
    """Move a file or folder inside the shared Download folder (both paths relative to it). Never outside it,
    never over something that's already there."""
    root = os.path.realpath(SHARE)
    a = os.path.realpath(os.path.join(root, src.strip("/")))
    b = os.path.realpath(os.path.join(root, dst.strip("/")))
    if not src.strip("/") or not dst.strip("/") or not a.startswith(root + os.sep) or not b.startswith(root + os.sep):
        return {"error": "only inside Download"}
    if not os.path.exists(a):
        return {"error": "not there: " + src}
    if os.path.exists(b):
        return {"error": "already there: " + dst}
    try:
        os.makedirs(os.path.dirname(b), exist_ok=True)
        shutil.move(a, b)
    except OSError as e:
        return {"error": str(e)}
    log("moved %s -> %s" % (src, dst))
    return {"ok": True}


DELETE_ROOTS = ("Torrents", "Real-Debrid", "BiglyBT", "YouTube")  # (YouTube: 2.0.4)


def delete_in_share(rel):
    """Delete a download (file or folder) under Download/Torrents, Real-Debrid, BiglyBT or YouTube, plus its part files
    (.part, .aria2, BiglyBT's .dnd_az! copies). Nothing else in the share can be deleted this way."""
    root = os.path.realpath(SHARE)
    a = os.path.realpath(os.path.join(root, rel.strip("/")))
    top = os.path.relpath(a, root).split(os.sep)
    if len(top) < 2 or top[0] not in DELETE_ROOTS or top[0] == os.pardir:
        return {"error": "only downloads can be deleted"}
    gone = 0
    parent, name = os.path.dirname(a), os.path.basename(a)
    for p in (a, a + ".part", a + ".aria2", os.path.join(parent, ".dnd_az!", name)):
        try:
            if os.path.isdir(p) and not os.path.islink(p):
                shutil.rmtree(p)
            elif os.path.lexists(p):
                os.remove(p)
            else:
                continue
            gone += 1
        except OSError as e:
            return {"error": str(e)}
    if not gone:
        return {"error": "not there: " + rel}
    if len(top) > 2:  # the last file of a pack: its empty folder goes too
        try:
            os.rmdir(parent)
        except OSError:
            pass
    log("deleted %s (%d item(s))" % (rel, gone))
    return {"ok": gone}


MUSIC_EXTS = (".mp3", ".flac", ".m4a", ".aac", ".ogg", ".opus", ".wav", ".aiff", ".aif", ".alac", ".wma")
LATER_VOL = re.compile(r"(?i)\.(part0*[2-9]\d*\.rar|r\d\d|z\d\d)$")


def _archive_list(path):
    """[(name, size)] inside a .zip or .rar, or None when it can't be read here (no unrar/bsdtar for a .rar)."""
    import zipfile
    if path.lower().endswith(".zip"):
        with zipfile.ZipFile(path) as z:
            return [(i.filename, i.file_size) for i in z.infolist() if not i.is_dir()]
    env = dict(os.environ, LANG="C.UTF-8", LC_ALL="C.UTF-8")  # names like "Future’s" need a UTF-8 locale
    if tool("unrar"):
        out = subprocess.run([tool("unrar"), "lt", "-c-", path], capture_output=True, text=True, env=env).stdout
        names, sizes = re.findall(r"(?m)^\s*Name: (.*)$", out), re.findall(r"(?m)^\s*Size: (\d+)", out)
        types = re.findall(r"(?m)^\s*Type: (\S+)", out)
        return [(n, int(z)) for n, z, t in zip(names, sizes, types) if t.lower() == "file"]
    if tool("bsdtar"):
        out = subprocess.run([tool("bsdtar"), "-tvf", path], capture_output=True, text=True, env=env).stdout
        rows = []
        for line in out.splitlines():
            m = re.match(r"^(\S)\S+\s+\S+\s+\S+\s+\S+\s+(\d+)\s+\S+\s+\S+\s+\S+\s+(.*)$", line)
            if m and m.group(1) == "-":
                rows.append((m.group(3), int(m.group(2))))
        return rows
    return None


def unpack_music(rel):
    """Unpack a music archive in the share (rel: its path inside Download) into a folder of the same name next
    to it, through a hidden name. Every file's size is checked, then the archive (all its volumes) is deleted.
    Only archives with music in them, and only when the phone has room. {"ok": folder} or {"error": why}."""
    import zipfile
    root = os.path.realpath(SHARE)
    path = os.path.realpath(os.path.join(root, rel.strip("/")))
    if not path.startswith(root + os.sep) or not os.path.isfile(path):
        return {"error": "not there: " + rel}
    try:
        items = _archive_list(path)
    except Exception as e:
        return {"error": "can't read it: %s" % e}
    if items is None:
        return {"error": "no-tool", "help": "In Termux: pkg install unrar"}
    if not any(n.lower().endswith(MUSIC_EXTS) for n, _ in items):
        return {"error": "no music inside"}
    total = sum(z for _, z in items)
    if _free() < total + KEEP_FREE:
        return {"error": "the phone is too full to unpack it (%d MB)" % (total // 1048576)}
    stem = re.sub(r"(?i)(\.part0*1)?\.(rar|zip)$", "", os.path.basename(path))
    final = os.path.join(os.path.dirname(path), stem)
    if os.path.exists(final):
        return {"error": "a folder with its name is already there"}
    hidden = os.path.join(os.path.dirname(path), "." + stem + ".unpacking")
    shutil.rmtree(hidden, ignore_errors=True)
    os.makedirs(hidden)
    env = dict(os.environ, LANG="C.UTF-8", LC_ALL="C.UTF-8")
    try:
        if path.lower().endswith(".zip"):
            with zipfile.ZipFile(path) as z:
                z.extractall(hidden)
        elif tool("unrar"):
            r = subprocess.run([tool("unrar"), "x", "-o+", "-y", "-c-", path, hidden + os.sep], capture_output=True,
                               text=True, env=env)
            if r.returncode:
                raise OSError((r.stdout + r.stderr).strip().splitlines()[-1:] or "unrar failed")
        else:
            r = subprocess.run([tool("bsdtar"), "-xf", path, "-C", hidden], capture_output=True, text=True, env=env)
            if r.returncode:
                raise OSError(r.stderr.strip() or "bsdtar failed")
        for n, z in items:
            got = os.path.join(hidden, n.replace("\\", "/"))
            if not os.path.isfile(got) or os.path.getsize(got) != z:
                raise OSError("%s didn't come out whole" % n)
    except Exception as e:
        shutil.rmtree(hidden, ignore_errors=True)
        return {"error": "couldn't unpack it: %s" % e}
    os.replace(hidden, final)
    head = re.sub(r"(?i)(\.part0*1)?\.(rar|zip)$", "", path)
    for f in os.listdir(os.path.dirname(path)):
        p = os.path.join(os.path.dirname(path), f)
        if p == path or (p.startswith(head) and LATER_VOL.search(f)):
            os.remove(p)
    log("unpacked %s (%d files)" % (rel, len(items)))
    return {"ok": os.path.relpath(final, root)}


def _stop_now(sig, frame):
    for p in [CURRENT.get("proc")] + list(EXTRA.values()):
        if p:
            try:
                p.terminate()
                p.wait(5)
            except Exception:
                pass
    os._exit(0)


def main():
    if not os.path.exists(os.path.join(CONF, "password")):
        sys.exit("no kodi-share password yet - start kodi-share once first")
    if not YT_ONLY and not tool("yt-dlp"):
        log("yt-dlp is missing: in plain Termux run  pkg install yt-dlp ffmpeg nodejs")
    load_jobs()
    load_meta()
    st = cookies_status()
    log("YouTube downloads on port %d -> %s (cookies: %s)" % (
        PORT, OUT, "OK" if st.get("present") else "none yet - export cookies.txt into Download"))
    threading.Thread(target=worker, daemon=True).start()
    threading.Thread(target=names_watch, daemon=True).start()
    if YT_ONLY:
        signal.signal(signal.SIGTERM, _stop_now)  # the app stopping: yt-dlp stops too (its part file is kept)
    else:
        if os.path.getsize(TOR_SESSION) if os.path.exists(TOR_SESSION) else 0:
            aria_start()  # torrents that were going when the phone stopped carry on
        threading.Thread(target=tor_watch, daemon=True).start()
        for kind in KINDS:  # so Sortovia can open them before anything has finished downloading
            os.makedirs(os.path.join(SHARE, kind), exist_ok=True)
    ThreadingHTTPServer((HOST, PORT), Handler).serve_forever()


if __name__ == "__main__":
    SAVE_TIMES = True
    main()
