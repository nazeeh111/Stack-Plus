# Headless caption retrieval and repeated lookup

For a public video whose caption track is accessible without signing in, start with the small caption CLI. It uses `youtube-transcript-api==1.2.5`; its PEP 723 script metadata is the portable pinned `uv` recipe. This is an unofficial caption endpoint client, not a guarantee that YouTube will make a particular track available. An access denial ends this attempt. The helper does not configure accounts, exported cookies, proxies, or repeated access workarounds.

Run from the task's project directory, setting `skill` to this method's actual installed path:

```sh
skill=/absolute/path/to/youtube-video-review
uv run --script "$skill/scripts/fetch_captions.py" \
  'https://www.youtube.com/watch?v=z9b7h47vBbg' \
  --language en --track manual --query 'NASA' --limit 5 \
  --cache "$PWD/.cache/youtube-captions"
```

An existing project Python environment with exactly the same package version can run the script directly instead of using `uv`. `uv` may resolve/install its pinned dependency in its own tool environment on first use; it does not add dependencies to the user's project manifest. If dependency acquisition is not authorized, use an already prepared matching environment or a visible browser route.

The command accepts an 11-character ID, a watch URL, `youtu.be` link, or YouTube shorts/embed/live URL. URL time parameters are ignored for identity selection. `--language` names an exact available track code. There is no implicit translation or fallback to another language. `--track manual` requires creator-supplied captions, `generated` requires automatic captions, and `any` prefers manual captions in the requested language. Automatic captions remain a lead for disputed wording.

The JSON result identifies the video, requested and actual language, whether the track is generated, provider version and retrieval time. It returns cue-level start/end milliseconds and timestamp links using the shared `captions.py` search and presentation functions. A query can cross neighboring cue boundaries. Without a query, only a short cue preview is printed. `--limit` defaults to 5 and is capped at 20; displayed text and results are bounded to 64 KiB. Truncation is explicit. The full caption track is never dumped to the chat by default.

## Cache reuse without another request

The helper creates no default or global caption cache. `--cache` explicitly names a project directory. It saves the complete selected track under a video/language/selection-specific JSON name, then reuses it for later queries:

```sh
python3 "$skill/scripts/fetch_captions.py" z9b7h47vBbg \
  --language en --track manual --query 'space' --limit 3 \
  --cache "$PWD/.cache/youtube-captions" --offline
```

Offline lookup uses only the Python standard library and this skill's caption helper; it does not import the network package or launch its network worker. For `uv`, use `uv run --offline --script ... --offline` after its dependency environment is already available. A missing cache is an error in offline mode. A mismatched video ID, language, track selection, provider pin or malformed cue is rejected, with no automatic replacement request. The cache digest is reported for evidence. Cache contents are local evidence, not authenticated publisher records; preserve their provenance and retrieval date when handing them off.

Use `--refresh` with the same explicit cache to intentionally fetch a current copy. Refresh does not mean repeatedly trying to evade a denied track. The default live deadline is 20 seconds (`--timeout 1` through `120`); a bounded subprocess enforces the total fetch deadline, with request timeouts as well. The script does not retry after a timeout or denial. Tracks over 50,000 cues, 6 MiB of caption text or the cache size bound are rejected.

## Caption-only alternative and access fallback

`yt-dlp==2026.11.23` is a tested alternative when it is already available and caption-only retrieval is authorized. For creator-supplied English captions:

```sh
uvx --from 'yt-dlp==2026.11.23' yt-dlp \
  --skip-download --write-subs --sub-langs en --sub-format vtt \
  --no-playlist --retries 0 --extractor-retries 0 --socket-timeout 20 \
  --paths "$PWD/.cache/youtube-captions" \
  'https://www.youtube.com/watch?v=z9b7h47vBbg'
```

Request `--write-auto-subs` in place of `--write-subs` only when automatic captions are intended. This retrieves captions and metadata, not the video stream. Check the produced caption path and track identity before querying it with `scripts/captions.py`. Keep package acquisition separate when it requires additional authority. This alternative is not an instruction to cycle clients after an access denial; its ordinary network/socket limit is not the primary helper's total process deadline.

If the track is unavailable or denied, continue with an authorized visible transcript/player, an available native transcript export, or captions supplied by the user. Do not configure cookies, change accounts, rotate proxies, or automate evasive retries. A failed caption request does not establish that the video lacks spoken content.

Neither helper watches or hears the video. Verify title/channel and the intended upload separately. Inspect targeted playback for visual or audio claims and distinguish sampled coverage from a full review. Caption success establishes only the caption evidence identified in the result.

References: [youtube-transcript-api 1.2.5](https://pypi.org/project/youtube-transcript-api/1.2.5/), [client API/source](https://github.com/jdepoix/youtube-transcript-api), [yt-dlp 2026.11.23](https://pypi.org/project/yt-dlp/2026.11.23/), [caption download permission boundary](https://developers.google.com/youtube/data/reference/rest/v3/captions/download).
