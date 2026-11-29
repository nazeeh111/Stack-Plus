#!/usr/bin/env python3
# /// script
# requires-python = ">=3.11"
# dependencies = ["youtube-transcript-api==1.2.5"]
# ///
"""Fetch one public caption track or query its explicit project cache."""

import argparse
from datetime import datetime, timezone
import hashlib
import json
import math
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
from urllib.parse import parse_qs, urlsplit

from captions import Cue, describe, locate, plain_text

VERSION = "1.2.5"
MAX_CACHE_BYTES = 12 * 1024 * 1024
MAX_OUTPUT_BYTES = 64 * 1024
MAX_CUES = 50_000
ID = re.compile(r"[A-Za-z0-9_-]{11}")
LANGUAGE = re.compile(r"[A-Za-z]{2,3}(?:-[A-Za-z0-9]{2,8})*")


def video_id(value):
    if ID.fullmatch(value):
        return value
    if value.startswith(("youtube.com/", "www.youtube.com/", "m.youtube.com/", "music.youtube.com/", "youtu.be/", "www.youtu.be/")):
        value = "https://" + value
    parsed = urlsplit(value)
    hosts = {"youtube.com", "www.youtube.com", "m.youtube.com", "music.youtube.com", "youtube-nocookie.com", "www.youtube-nocookie.com"}
    if parsed.scheme not in ("https", "http") or parsed.username or parsed.password or parsed.port:
        raise ValueError("Use an 11-character video ID or a normal YouTube watch, short, embed or youtu.be URL")
    parts = parsed.path.strip("/").split("/")
    if parsed.hostname in {"youtu.be", "www.youtu.be"} and len(parts) == 1:
        result = parts[0]
    elif parsed.hostname in hosts and parsed.path.rstrip("/") == "/watch":
        values = parse_qs(parsed.query).get("v", [])
        result = values[0] if len(values) == 1 else ""
    elif parsed.hostname in hosts and len(parts) == 2 and parts[0] in {"shorts", "embed", "live"}:
        result = parts[1]
    else:
        result = ""
    if not ID.fullmatch(result):
        raise ValueError("URL does not identify one supported YouTube video")
    return result


def finite(value):
    return isinstance(value, (float, int)) and not isinstance(value, bool) and math.isfinite(value)


def validate(payload, identity, language, track):
    if not isinstance(payload, dict) or payload.get("schema") != 1:
        raise ValueError("Unsupported caption cache schema")
    if payload.get("video_id") != identity or payload.get("language_code") != language:
        raise ValueError("Caption cache video identity or language differs from the request; use --refresh intentionally")
    if payload.get("requested_language") != language or payload.get("track_request") != track:
        raise ValueError("Caption cache selection differs from the request")
    generated = payload.get("is_generated")
    if not isinstance(generated, bool) or (track == "manual" and generated) or (track == "generated" and not generated):
        raise ValueError("Caption cache track kind differs from the request")
    if payload.get("provider") != {"package": "youtube-transcript-api", "version": VERSION}:
        raise ValueError("Caption cache provider version is not the tested pin")
    if not isinstance(payload.get("language"), str) or not 1 <= len(payload["language"]) <= 160:
        raise ValueError("Caption cache language metadata is invalid")
    if not isinstance(payload.get("fetched_at"), str) or len(payload["fetched_at"]) > 48:
        raise ValueError("Caption cache track metadata is incomplete")
    if datetime.fromisoformat(payload["fetched_at"]).tzinfo is None:
        raise ValueError("Caption cache retrieval time must include its timezone")
    entries = payload.get("cues")
    if not isinstance(entries, list) or not 0 < len(entries) <= MAX_CUES:
        raise ValueError("Caption track has no usable cues or exceeds the 50,000-cue bound")
    cues = []
    text_size = 0
    for entry in entries:
        if not isinstance(entry, dict):
            raise ValueError("Invalid caption cue")
        start, end, text = entry.get("start_ms"), entry.get("end_ms"), entry.get("text")
        if not all(isinstance(t, int) and not isinstance(t, bool) for t in (start, end)) or start < 0 or end < start:
            raise ValueError("Invalid caption cue timing")
        if not isinstance(text, str) or not text.strip():
            raise ValueError("Invalid caption cue text")
        text_size += len(text.encode("utf-8"))
        if text_size > 6 * 1024 * 1024:
            raise ValueError("Caption text exceeds the 6 MiB track bound")
        cues.append(Cue(start, end, text))
    return sorted(dict.fromkeys(cues), key=lambda cue: cue.start_ms)


def fetch(identity, language, track, timeout):
    # Imported only in the bounded network worker: offline cache lookup needs
    # neither the package nor a network-capable process.
    from importlib.metadata import version
    from requests import Session
    from youtube_transcript_api import YouTubeTranscriptApi

    if version("youtube-transcript-api") != VERSION:
        raise ValueError(f"Expected youtube-transcript-api=={VERSION}; use the pinned uv script recipe")

    class TimedSession(Session):
        def request(self, *args, **kwargs):
            kwargs["timeout"] = timeout
            return super().request(*args, **kwargs)

    with TimedSession() as session:
        session.trust_env = False  # Do not import .netrc credentials or proxy configuration.
        tracks = YouTubeTranscriptApi(http_client=session).list(identity)
        selector = {"any": tracks.find_transcript, "manual": tracks.find_manually_created_transcript,
                    "generated": tracks.find_generated_transcript}[track]
        selected = selector([language])
        fetched = selected.fetch()
    if fetched.video_id != identity or fetched.language_code != language:
        raise ValueError("Provider returned a different video or language")
    cues = []
    for snippet in fetched:
        if not finite(snippet.start) or not finite(snippet.duration) or snippet.start < 0 or snippet.duration < 0:
            raise ValueError("Provider returned invalid cue timing")
        text = plain_text(snippet.text)
        if text:
            cues.append({"start_ms": round(snippet.start * 1000), "end_ms": round((snippet.start + snippet.duration) * 1000), "text": text})
    payload = {"schema": 1, "video_id": identity, "requested_language": language,
               "language_code": fetched.language_code, "language": fetched.language,
               "is_generated": fetched.is_generated, "track_request": track,
               "provider": {"package": "youtube-transcript-api", "version": VERSION},
               "fetched_at": datetime.now(timezone.utc).isoformat(), "cues": cues}
    validate(payload, identity, language, track)
    raw = json.dumps(payload, ensure_ascii=False)
    if len(raw.encode("utf-8")) > MAX_CACHE_BYTES:
        raise ValueError("Caption response exceeds the cache size bound")
    return payload


def network_fetch(identity, language, track, timeout):
    # A separate process enforces the overall wall-clock limit, even if the
    # provider trickles bytes continuously through a socket read timeout.
    try:
        completed = subprocess.run([sys.executable, str(Path(__file__).resolve()), "--_worker", identity, language, track, str(timeout)],
                                   capture_output=True, text=True, timeout=timeout)
    except subprocess.TimeoutExpired as error:
        raise ValueError(f"Caption fetch exceeded the {timeout:g}-second deadline; no automatic retry") from error
    if len(completed.stdout.encode("utf-8")) > MAX_CACHE_BYTES:
        raise ValueError("Caption response exceeds the cache size bound")
    try:
        response = json.loads(completed.stdout)
    except (ValueError, TypeError) as error:
        raise ValueError("Caption worker could not run; use the pinned uv recipe or an existing matching environment") from error
    if completed.returncode:
        raise ValueError(response.get("error", "Caption provider unavailable; no automatic retry"))
    return response


def cache_read(path):
    if path.is_symlink() or not path.is_file() or path.stat().st_size > MAX_CACHE_BYTES:
        raise ValueError("Caption cache must be a regular JSON file within the size bound")
    raw = path.read_bytes()
    return json.loads(raw), hashlib.sha256(raw).hexdigest()


def cache_write(path, payload):
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.is_symlink():
        raise ValueError("Refusing to replace a linked cache file")
    raw = (json.dumps(payload, ensure_ascii=False) + "\n").encode("utf-8")
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as temporary:
        temporary.write(raw)
        staged = Path(temporary.name)
    try:
        os.replace(staged, path)
    finally:
        staged.unlink(missing_ok=True)
    return hashlib.sha256(raw).hexdigest()


def bounded_hit(hit, identity):
    result = describe(hit, identity)
    result["cues_omitted"] = max(0, len(result["cues"]) - 12)
    result["cues"] = [dict(cue) for cue in result["cues"][:12]]
    for cue in result["cues"]:
        cue["text_truncated"] = len(cue["text"]) > 400
        cue["text"] = cue["text"][:400]
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("video", help="video ID or YouTube URL; use -- before an ID beginning with '-' ")
    parser.add_argument("--language", default="en", help="exact track language code; no automatic translation")
    parser.add_argument("--track", choices=("any", "manual", "generated"), default="any", help="any prefers a creator-supplied track")
    parser.add_argument("--query", help="phrase searched across neighboring cues by captions.py")
    parser.add_argument("--limit", type=int, default=5, help="maximum matches or preview cues, 1–20")
    parser.add_argument("--cache", type=Path, help="explicit project cache directory; no default or global cache")
    parser.add_argument("--offline", action="store_true", help="require a valid cache; never start the network worker")
    parser.add_argument("--refresh", action="store_true", help="explicitly fetch and replace this cached track")
    parser.add_argument("--timeout", type=float, default=20, help="total live-fetch deadline in seconds, 1–120")
    args = parser.parse_args()
    try:
        identity = video_id(args.video)
        if len(args.language) > 63 or not LANGUAGE.fullmatch(args.language):
            raise ValueError("Invalid language code")
        if not 1 <= args.limit <= 20 or not math.isfinite(args.timeout) or not 1 <= args.timeout <= 120:
            raise ValueError("Use --limit 1–20 and --timeout 1–120 seconds")
        if args.query is not None and (not args.query.strip() or len(args.query) > 500):
            raise ValueError("Query must contain 1–500 characters")
        if args.query is not None:
            locate([], args.query, 1)  # Reject non-searchable input before any network request.
        if args.offline and (not args.cache or args.refresh):
            raise ValueError("--offline requires --cache and cannot be combined with --refresh")
        if args.refresh and not args.cache:
            raise ValueError("--refresh requires an explicit --cache directory")
        cache = args.cache / f"{identity}.{args.language}.{args.track}.json" if args.cache else None
        if cache is not None and (cache.exists() or cache.is_symlink()) and not args.refresh:
            payload, cache_sha = cache_read(cache)
            source = "cache"
        elif args.offline:
            raise ValueError("No matching caption cache; offline mode did not attempt a fetch")
        else:
            payload = network_fetch(identity, args.language, args.track, args.timeout)
            source, cache_sha = "live", None
        cues = validate(payload, identity, args.language, args.track)
        if source == "live" and cache is not None:
            cache_sha = cache_write(cache, payload)
        hits = locate(cues, args.query, args.limit + 1) if args.query else [[cue] for cue in cues[:args.limit + 1]]
        metadata = ("schema", "video_id", "requested_language", "language_code", "language", "is_generated",
                    "track_request", "provider", "fetched_at")
        result = {"ok": True, **{key: payload[key] for key in metadata},
                  "source": source, "cache_path": str(cache.resolve()) if cache else None, "cache_sha256": cache_sha,
                  "total_cues": len(cues), "query": args.query, "more_matches": len(hits) > args.limit,
                  "evidence": "Caption track only; title/channel, audio and visual playback were not verified.",
                  "matches": [bounded_hit(hit, identity) for hit in hits[:args.limit]]}
        result["matches_returned"] = len(result["matches"])
        while len(json.dumps(result, ensure_ascii=False).encode("utf-8")) + 1 > MAX_OUTPUT_BYTES and result["matches"]:
            result["matches"].pop()
            result["more_matches"] = True
            result["matches_returned"] = len(result["matches"])
        print(json.dumps(result, ensure_ascii=False))
        return 0
    except (ValueError, OSError, TypeError, KeyError) as error:
        print(json.dumps({"ok": False, "error": str(error)[:700], "fallback": "Use an authorized visible transcript/player or supplied captions; no evasive retries were attempted."}))
        return 2


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--_worker":
        try:
            print(json.dumps(fetch(sys.argv[2], sys.argv[3], sys.argv[4], float(sys.argv[5])), ensure_ascii=False))
        except Exception as error:
            print(json.dumps({"error": f"{type(error).__name__}: {str(error)[:500]}"}))
            sys.exit(1)
    else:
        sys.exit(main())
