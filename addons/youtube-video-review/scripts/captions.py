#!/usr/bin/env python3
"""Find phrases and cue-level timestamp links in a local caption file."""

import argparse
from dataclasses import dataclass
from html import unescape
import json
from pathlib import Path
import re
import unicodedata

CLOCK = r"(?:\d+:)?\d+:[0-5]\d"
TIMING = re.compile(rf"^({CLOCK}[.,]\d{{3}})\s+-->\s+({CLOCK}[.,]\d{{3}})(?:\s.*)?$")
PANEL_CLOCK = re.compile(rf"^(?:({CLOCK})|\[({CLOCK})\]\s*(.*))$")
VIDEO_ID = re.compile(r"[A-Za-z0-9_-]{11}")


@dataclass(frozen=True)
class Cue:
    start_ms: int
    end_ms: int | None
    text: str


def milliseconds(clock):
    whole, _, fraction = clock.replace(",", ".").partition(".")
    parts = [int(part) for part in whole.split(":")]
    if len(parts) == 3 and parts[1] > 59:
        raise ValueError(f"Invalid minutes in {clock}")
    seconds = sum(value * 60 ** index for index, value in enumerate(reversed(parts)))
    return seconds * 1000 + int(fraction or "0")


def plain_text(payload):
    payload = re.sub(r"<v(?:\.[^\s>]+)*\s+([^>]+)>", r"\1: ", payload)
    payload = re.sub(r"<[^>]*>", "", payload)
    return " ".join(unescape(payload).split())


def timed_cues(text, kind):
    if kind == "vtt":
        parts = re.split(r"\n[ \t]*\n", text, maxsplit=1)
        header = parts[0].splitlines()
        if not header or not re.fullmatch(r"WEBVTT(?:[ \t].*)?", header[0]):
            raise ValueError("Expected a WEBVTT header")
        text = parts[1] if len(parts) == 2 else ""
    for block in re.split(r"\n[ \t]*\n", text):
        lines = block.strip().splitlines()
        if not lines or (kind == "vtt" and re.match(r"^(NOTE|STYLE|REGION)(?:\s|$)", lines[0])):
            continue
        timing_index = 0 if "-->" in lines[0] else 1
        match = TIMING.fullmatch(lines[timing_index].strip()) if timing_index < len(lines) else None
        if not match:
            raise ValueError(f"Invalid {kind.upper()} cue timing")
        start, end = map(milliseconds, match.groups())
        if end <= start:
            raise ValueError("Cue end must follow its start")
        caption = plain_text("\n".join(lines[timing_index + 1:]))
        if caption:
            yield Cue(start, end, caption)


def panel_cues(text):
    start, payload = None, []
    for line in text.splitlines():
        line = line.strip()
        marker = PANEL_CLOCK.fullmatch(line)
        if marker:
            if start is not None and payload:
                yield Cue(start, None, " ".join(payload))
            clock = marker[1] or marker[2]
            start, payload = milliseconds(clock), [marker[3]] if marker[3] else []
        elif start is not None and line:
            payload.append(line)
    if start is not None and payload:
        yield Cue(start, None, " ".join(payload))


def read_cues(text, kind):
    source = panel_cues(text) if kind == "panel" else timed_cues(text, kind)
    cues = sorted(dict.fromkeys(source), key=lambda cue: cue.start_ms)
    if not cues:
        raise ValueError("No usable timed captions found")
    return cues


def words(text):
    normalized = unicodedata.normalize("NFKC", text).casefold()
    return re.findall(r"[^\W_]+(?:['’][^\W_]+)*", normalized, flags=re.UNICODE)


def search_runs(cues):
    run, previous, previous_words = [], None, []
    for cue in cues:
        current = words(cue.text)
        if previous:
            max_gap = 8_000 if previous.end_ms is None else 2_000
            gap = cue.start_ms - (previous.start_ms if previous.end_ms is None else previous.end_ms)
            if gap > max_gap:
                yield run
                run = []
        overlap = 0
        if previous and previous.end_ms is not None and cue.start_ms < previous.end_ms:
            if current == previous_words:
                overlap = len(current)
            else:
                for width in range(min(len(previous_words), len(current)), 1, -1):
                    if previous_words[-width:] == current[:width]:
                        overlap = width
                        break
            if not overlap and run:
                yield run
                run = []
        run.extend((word, cue) for word in current[overlap:])
        previous, previous_words = cue, current
    if run:
        yield run


def locate(cues, query, limit):
    wanted = words(query)
    if not wanted:
        raise ValueError("Search phrase must contain words or numbers")
    hits = []
    for run in search_runs(cues):
        terms = [term for term, _ in run]
        for start in range(len(terms) - len(wanted) + 1):
            if terms[start:start + len(wanted)] == wanted:
                hits.append(list(dict.fromkeys(cue for _, cue in run[start:start + len(wanted)])))
                if len(hits) == limit:
                    return hits
    return hits


def describe(cues, video_id):
    start = cues[0].start_ms
    ends = [cue.end_ms for cue in cues]
    return {
        "start_ms": start,
        "end_ms": max(ends) if all(end is not None for end in ends) else None,
        "watch_url": f"https://www.youtube.com/watch?v={video_id}&t={start // 1000}s" if video_id else None,
        "cues": [vars(cue) for cue in cues],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("captions", type=Path)
    parser.add_argument("--format", choices=("vtt", "srt", "panel"), help="Default: infer format from extension (.txt for panel)")
    parser.add_argument("--video-id", help="YouTube video ID for watch links")
    parser.add_argument("--query", help="Case-insensitive phrase (omit to list cues)")
    parser.add_argument("--limit", type=int, default=12, help="Maximum results (1–100)")
    args = parser.parse_args()
    kind = args.format or {".vtt": "vtt", ".srt": "srt", ".txt": "panel"}.get(args.captions.suffix.lower())
    if not kind:
        parser.error("Specify --format for this extension")
    if args.video_id and not VIDEO_ID.fullmatch(args.video_id):
        parser.error("Expected an 11-character YouTube video ID")
    if not 1 <= args.limit <= 100:
        parser.error("Expected a result limit between 1 and 100")
    try:
        text = args.captions.read_text(encoding="utf-8-sig").strip()
        embedded_id = re.match(r"^YouTube transcript\nVideo ID:[ \t]*([^\n]+)\n", text) if kind == "panel" else None
        if embedded_id:
            detected_id = embedded_id[1].strip()
            if not VIDEO_ID.fullmatch(detected_id):
                raise ValueError("Invalid video ID in transcript header")
            if args.video_id and args.video_id != detected_id:
                raise ValueError("Transcript video ID differs from the requested video ID")
        video_id = args.video_id or (embedded_id[1].strip() if embedded_id else None)
        cues = read_cues(text, kind)
        hits = locate(cues, args.query, args.limit) if args.query is not None else [[cue] for cue in cues[:args.limit]]
    except (OSError, UnicodeError, ValueError) as error:
        parser.error(str(error))
    print(json.dumps([describe(hit, video_id) for hit in hits], indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
