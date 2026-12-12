#!/usr/bin/env python3
"""Audio-First Voiceover-to-Timeline Compiler for the 50-Category AI Video Vault.

Bridges external user/TTS voiceover audio (`--voice`), scripts (`--script` /
`--script-text`), Whisper/SRT transcripts (`--whisper-json` / `--transcript-srt`),
and `48_` prosody profiles (`--prosody-profile`) into an executable `26_`
`.edit.json` timeline + synchronized kinetic `.ass` subtitle file — 100% offline.

Exposes both Python API (`compile_voice_to_timeline(...)`) and CLI.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

import numpy as np
from scipy import signal

sys.dont_write_bytecode = True

ENGINE_DIR = Path(__file__).resolve().parent
if str(ENGINE_DIR) not in sys.path:
    sys.path.insert(0, str(ENGINE_DIR))

from ai_asset_retriever import AssetRetriever  # noqa: E402

SAMPLE_RATE = 16000
HOP_SEC = 0.010  # 10ms hop
WIN_SEC = 0.020  # 20ms frame window
MIN_BREATH_VALLEY_SEC = 0.160
MIN_ISLAND_SEC = 0.080
DRAMATIC_PAUSE_LIFT_SEC = 0.750

ASPECT_CANVAS: dict[str, tuple[int, int]] = {
    "9:16": (1080, 1920),
    "16:9": (1920, 1080),
    "3:4": (1080, 1440),
    "4:5": (1080, 1350),
    "1:1": (1080, 1080),
}

CJK_CHAR_RE = re.compile(r"[\u4e00-\u9fff]")
LATIN_WORD_RE = re.compile(r"[A-Za-z0-9]+(?:'[A-Za-z]+)?")
VOWEL_GROUP_RE = re.compile(r"[aeiouy]+", re.IGNORECASE)
SLOT_LABEL_RE = re.compile(r"\[(?:VO_SLOT|EXT_AROLL_SLOT)[^\]]*\]", re.IGNORECASE)
STAGE_CUE_RE = re.compile(
    r"\[(?:PAUSE|BREATH|EMPHASIS|TWIST|DROP|WHISPER|DATA|CHART|LOGIC|CHAPTER|SFX|CUT)[^\]]*\]",
    re.IGNORECASE,
)
TIMECODE_INLINE_RE = re.compile(r"`?\d{1,2}:\d{2}(?:\.\d+)?\s*[–—-]\s*\d{1,2}:\d{2}(?:\.\d+)?`?")
SRT_TS_RE = re.compile(
    r"(\d{1,2}):(\d{2}):(\d{2})[,.](\d{1,3})\s*-->\s*(\d{1,2}):(\d{2}):(\d{2})[,.](\d{1,3})"
)


def default_repo_root() -> Path:
    env_root = os.environ.get("AI_VIDEO_VAULT_ROOT")
    if env_root:
        return Path(env_root).resolve()
    if (ENGINE_DIR / "ai_catalog_index.jsonl").exists():
        return ENGINE_DIR
    return ENGINE_DIR.parent


def resolve_ffmpeg(explicit: str | None = None) -> str:
    if explicit and Path(explicit).is_file():
        return str(Path(explicit))
    found = shutil.which("ffmpeg")
    if found:
        return found
    brew_ff = Path("/opt/homebrew/bin/ffmpeg")
    if brew_ff.is_file():
        return str(brew_ff)
    raise FileNotFoundError("FFmpeg not found in PATH or /opt/homebrew/bin/ffmpeg.")


def normalize_aspect(aspect: str | None) -> str:
    if not aspect:
        return "9:16"
    raw = str(aspect).strip().lower()
    mapping = {
        "9:16": "9:16",
        "9x16": "9:16",
        "vertical": "9:16",
        "portrait": "9:16",
        "1080:1920": "9:16",
        "1080x1920": "9:16",
        "16:9": "16:9",
        "16x9": "16:9",
        "horizontal": "16:9",
        "landscape": "16:9",
        "1920:1080": "16:9",
        "1920x1080": "16:9",
        "3:4": "3:4",
        "3x4": "3:4",
        "1080:1440": "3:4",
        "1080x1440": "3:4",
        "xhs": "3:4",
        "xiaohongshu": "3:4",
        "4:5": "4:5",
        "4x5": "4:5",
        "1080:1350": "4:5",
        "1080x1350": "4:5",
        "1:1": "1:1",
        "1x1": "1:1",
        "square": "1:1",
    }
    if raw in mapping:
        return mapping[raw]
    s = re.sub(r"(\d+)\s*[x×]\s*(\d+)", r"\1:\2", raw)
    return mapping.get(s, "9:16")


def decode_voice_pcm_16k(voice_path: Path, ffmpeg_bin: str) -> np.ndarray:
    """Decode any FFmpeg-readable audio file to 16kHz mono float32 PCM."""
    if not voice_path.is_file():
        raise FileNotFoundError(f"Voiceover audio not found: {voice_path}")
    cmd = [
        ffmpeg_bin,
        "-hide_banner",
        "-loglevel",
        "error",
        "-i",
        str(voice_path),
        "-vn",
        "-ac",
        "1",
        "-ar",
        str(SAMPLE_RATE),
        "-f",
        "f32le",
        "-acodec",
        "pcm_f32le",
        "pipe:1",
    ]
    proc = subprocess.run(cmd, capture_output=True)
    if proc.returncode != 0:
        err = proc.stderr.decode("utf-8", errors="ignore").strip()
        raise RuntimeError(f"FFmpeg voice decode failed (rc={proc.returncode}): {err}")
    pcm = np.frombuffer(proc.stdout, dtype=np.float32)
    return np.nan_to_num(pcm, nan=0.0, posinf=0.0, neginf=0.0)


def analyze_voice_audio(voice_path: Path, ffmpeg_bin: str) -> dict[str, Any]:
    """Run 300-3400Hz 4th-order Butterworth speech-band DSP on voiceover audio."""
    pcm = decode_voice_pcm_16k(voice_path, ffmpeg_bin)
    duration_sec = float(len(pcm)) / float(SAMPLE_RATE)
    if len(pcm) < 64:
        return {
            "duration_sec": max(0.5, duration_sec),
            "noise_floor_rms": 0.0,
            "speech_thresh_rms": 0.0,
            "speech_islands": [],
            "breath_valleys": [],
            "emphasis_peaks": [],
            "rms": np.zeros(1, dtype=np.float32),
            "hop_sec": HOP_SEC,
        }

    # 4th-order 300-3400 Hz speech bandpass filter (SOS for numerical stability)
    sos = signal.butter(4, [300.0, 3400.0], btype="bandpass", fs=float(SAMPLE_RATE), output="sos")
    filtered = signal.sosfiltfilt(sos, pcm.astype(np.float64)).astype(np.float32)

    hop = int(round(HOP_SEC * SAMPLE_RATE))  # 160
    win = int(round(WIN_SEC * SAMPLE_RATE))  # 320
    n_frames = max(1, 1 + max(0, len(filtered) - win) // hop)
    rms = np.empty(n_frames, dtype=np.float32)
    for i in range(n_frames):
        s = i * hop
        frame = filtered[s : s + win]
        rms[i] = float(np.sqrt(np.mean(frame * frame) + 1e-12))

    noise_floor = float(np.percentile(rms, 15))
    peak_rms = float(np.percentile(rms, 98))
    onset_th = max(noise_floor * 2.5, noise_floor + 0.12 * max(0.0, peak_rms - noise_floor), 1e-4)
    offset_th = onset_th * 0.65

    # Hysteresis activity mask
    active = np.zeros(n_frames, dtype=bool)
    in_speech = False
    for i in range(n_frames):
        v = float(rms[i])
        if not in_speech and v >= onset_th:
            in_speech = True
        elif in_speech and v < offset_th:
            in_speech = False
        active[i] = in_speech

    # Merge micro-gaps shorter than MIN_BREATH_VALLEY_SEC (160ms)
    min_gap_frames = int(round(MIN_BREATH_VALLEY_SEC / HOP_SEC))
    min_island_frames = int(round(MIN_ISLAND_SEC / HOP_SEC))

    raw_islands: list[list[int]] = []
    i = 0
    while i < n_frames:
        if active[i]:
            j = i
            while j < n_frames and active[j]:
                j += 1
            raw_islands.append([i, j])
            i = j
        else:
            i += 1

    merged_idx: list[list[int]] = []
    for seg in raw_islands:
        if merged_idx and (seg[0] - merged_idx[-1][1]) < min_gap_frames:
            merged_idx[-1][1] = seg[1]
        else:
            merged_idx.append(seg)

    merged_idx = [seg for seg in merged_idx if (seg[1] - seg[0]) >= min_island_frames]

    speech_islands: list[tuple[float, float]] = [
        (round(s * HOP_SEC, 4), round(min(duration_sec, e * HOP_SEC + WIN_SEC * 0.5), 4))
        for s, e in merged_idx
    ]

    breath_valleys: list[dict[str, float]] = []
    for k in range(len(speech_islands) - 1):
        vs = speech_islands[k][1]
        ve = speech_islands[k + 1][0]
        vdur = ve - vs
        if vdur >= MIN_BREATH_VALLEY_SEC - 0.015:
            breath_valleys.append(
                {
                    "start": round(vs, 4),
                    "end": round(ve, 4),
                    "mid": round(0.5 * (vs + ve), 4),
                    "dur": round(vdur, 4),
                }
            )

    # Emphasis peak detection inside active speech islands
    emphasis_peaks: list[float] = []
    if speech_islands:
        kernel = np.ones(5, dtype=np.float32) / 5.0
        smooth_rms = np.convolve(rms, kernel, mode="same")
        active_vals = smooth_rms[active] if np.any(active) else smooth_rms
        hi_thresh = float(np.percentile(active_vals, 80)) if len(active_vals) else onset_th * 1.5
        prom = max(1e-4, 0.08 * max(0.0, peak_rms - noise_floor))
        peaks, _ = signal.find_peaks(smooth_rms, height=hi_thresh, distance=80, prominence=prom)
        for pk in peaks:
            t_pk = round(float(pk) * HOP_SEC, 3)
            if any(s <= t_pk <= e for s, e in speech_islands):
                emphasis_peaks.append(t_pk)

    return {
        "duration_sec": round(duration_sec, 4),
        "noise_floor_rms": round(noise_floor, 6),
        "speech_thresh_rms": round(onset_th, 6),
        "speech_islands": speech_islands,
        "breath_valleys": breath_valleys,
        "emphasis_peaks": emphasis_peaks,
        "rms": rms,
        "hop_sec": HOP_SEC,
    }


def estimate_text_weight(text: str) -> float:
    """Estimate Mandarin/English spoken syllable/character duration weight."""
    zh = len(CJK_CHAR_RE.findall(text))
    en_syl = 0.0
    for w in LATIN_WORD_RE.findall(text):
        syls = max(1, len(VOWEL_GROUP_RE.findall(w)))
        en_syl += max(1.3, syls * 0.95)
    commas = len(re.findall(r"[，,、；;：:]", text))
    stops = len(re.findall(r"[。！？.!?…]", text))
    return max(1.0, float(zh) + en_syl + 0.55 * commas + 0.95 * stops)


def count_zh_en_units(text: str) -> tuple[int, int, int, bool]:
    zh = len(CJK_CHAR_RE.findall(text))
    en = len(LATIN_WORD_RE.findall(text))
    commas = len(re.findall(r"[，,、；;：:]", text))
    has_twist = bool(re.search(r"……|\.\.\.|——|TWIST_SILENCE", text))
    return zh, en, commas, has_twist


def clean_spoken_text(raw: str) -> str:
    """Strip [VO_SLOT]/[EXT_AROLL_SLOT] markers, inline timecodes, stage cues, and quotes."""
    s = raw.strip()
    s = SLOT_LABEL_RE.sub("", s)
    s = TIMECODE_INLINE_RE.sub("", s)
    s = STAGE_CUE_RE.sub("", s)
    # Strip leading parenthetical acting direction like "(Calm, low-register hook):"
    s = re.sub(r"^\s*[\(（][^\)）]{1,48}[\)）]\s*[:：]?\s*", "", s)
    s = re.sub(r"^\s*[:：\-—–]+\s*", "", s)
    s = s.strip().strip('"').strip("'").strip("“”‘’").strip()
    s = re.sub(r"\s+", " ", s)
    return s


def parse_script(script_path: Path | None = None, script_text: str | None = None) -> list[dict[str, Any]]:
    """Parse plain line-per-beat text, 43_ Markdown shooting scripts, or JSON arrays."""
    raw_text = script_text
    is_json_file = False
    if raw_text is None and script_path is not None:
        if not script_path.is_file():
            raise FileNotFoundError(f"Script file not found: {script_path}")
        raw_text = script_path.read_text(encoding="utf-8-sig")
        is_json_file = script_path.suffix.lower() == ".json"
    if not raw_text or not raw_text.strip():
        return []

    stripped = raw_text.strip()
    if is_json_file or stripped.startswith("[") or stripped.startswith("{"):
        try:
            obj = json.loads(stripped)
            items = obj if isinstance(obj, list) else (obj.get("beats") or obj.get("lines") or obj.get("segments") or [])
            beats: list[dict[str, Any]] = []
            for item in items:
                if isinstance(item, str):
                    txt = clean_spoken_text(item)
                    if txt:
                        beats.append({"text": txt, "query": None, "category": None, "style": None})
                elif isinstance(item, dict):
                    txt = clean_spoken_text(str(item.get("text") or item.get("text_zh") or item.get("line") or ""))
                    if txt:
                        beats.append(
                            {
                                "text": txt,
                                "query": item.get("query"),
                                "category": item.get("category"),
                                "style": item.get("style"),
                            }
                        )
            if beats:
                return beats
        except json.JSONDecodeError:
            pass

    lines = raw_text.splitlines()
    # Detect 43_ Markdown shooting script (table rows or tagged slot lines)
    slot_beats: list[dict[str, Any]] = []
    for ln in lines:
        s = ln.strip()
        if not s or s.startswith(">") or s.startswith("#"):
            continue
        if s.startswith("|") and SLOT_LABEL_RE.search(s):
            cols = [c.strip() for c in s.strip("|").split("|")]
            vo_col = next((c for c in reversed(cols) if SLOT_LABEL_RE.search(c)), "")
            # Ignore table header rows
            if vo_col.lower().startswith("external") or "timing & direction" in vo_col.lower():
                continue
            txt = clean_spoken_text(vo_col)
            if txt:
                slot_beats.append({"text": txt, "query": None, "category": None, "style": None})
        elif not s.startswith("|") and SLOT_LABEL_RE.match(s):
            txt = clean_spoken_text(s)
            if txt:
                slot_beats.append({"text": txt, "query": None, "category": None, "style": None})
    if slot_beats:
        return slot_beats

    # Plain line-per-beat text (strip Markdown bullets/numbering/headings)
    plain_beats: list[dict[str, Any]] = []
    for ln in lines:
        s = ln.strip()
        if not s or s.startswith("#") or s.startswith("---") or s.startswith("<!--"):
            continue
        s = re.sub(r"^(?:[-*•]\s+|\d+[.)、]\s+)", "", s)
        txt = clean_spoken_text(s)
        if txt:
            plain_beats.append({"text": txt, "query": None, "category": None, "style": None})
    return plain_beats


def parse_whisper_json(path: Path) -> list[dict[str, Any]]:
    """Ingest Whisper / WhisperX JSON segments (with optional word-level timings)."""
    if not path.is_file():
        raise FileNotFoundError(f"Whisper JSON not found: {path}")
    data = json.loads(path.read_text(encoding="utf-8-sig"))
    raw_segs = data if isinstance(data, list) else (data.get("segments") or [])
    out: list[dict[str, Any]] = []
    for seg in raw_segs:
        if not isinstance(seg, dict):
            continue
        txt = clean_spoken_text(str(seg.get("text") or ""))
        if not txt:
            continue
        s = max(0.0, float(seg.get("start", 0.0)))
        e = max(s + 0.15, float(seg.get("end", s + 1.5)))
        words: list[dict[str, Any]] = []
        raw_words = seg.get("words") or []
        for wi, w in enumerate(raw_words):
            if not isinstance(w, dict):
                continue
            wtxt = str(w.get("word") or w.get("text") or "").strip()
            if not wtxt:
                continue
            ws = float(w["start"]) if w.get("start") is not None else (s + (e - s) * wi / max(1, len(raw_words)))
            we = float(w["end"]) if w.get("end") is not None else min(e, ws + (e - s) / max(1, len(raw_words)))
            words.append({"word": wtxt, "start": round(ws, 3), "end": round(max(ws + 0.02, we), 3)})
        out.append({"text": txt, "start": round(s, 4), "end": round(e, 4), "words": words, "query": None, "category": None})
    return out


def parse_srt(path: Path) -> list[dict[str, Any]]:
    """Ingest standard .srt subtitle timestamps into aligned beats."""
    if not path.is_file():
        raise FileNotFoundError(f"SRT transcript not found: {path}")
    text = path.read_text(encoding="utf-8-sig", errors="ignore")
    blocks = re.split(r"\r?\n\r?\n+", text.strip())
    out: list[dict[str, Any]] = []
    for blk in blocks:
        lines = [ln.strip() for ln in blk.splitlines() if ln.strip()]
        ts_idx = next((i for i, ln in enumerate(lines) if SRT_TS_RE.search(ln)), None)
        if ts_idx is None:
            continue
        m = SRT_TS_RE.search(lines[ts_idx])
        if not m:
            continue
        h1, m1, s1, ms1, h2, m2, s2, ms2 = m.groups()
        start = int(h1) * 3600 + int(m1) * 60 + int(s1) + int(ms1.ljust(3, "0")[:3]) / 1000.0
        end = int(h2) * 3600 + int(m2) * 60 + int(s2) + int(ms2.ljust(3, "0")[:3]) / 1000.0
        body = " ".join(lines[ts_idx + 1 :])
        body = re.sub(r"<[^>]+>", "", body)
        clean = clean_spoken_text(body)
        if clean:
            out.append({"text": clean, "start": round(start, 4), "end": round(max(start + 0.15, end), 4), "words": [], "query": None, "category": None})
    return out


def load_prosody_profile(profile_arg: str | Path | None, repo_root: Path) -> dict[str, Any] | None:
    if not profile_arg:
        return None
    p = Path(profile_arg)
    candidates = [p, repo_root / p]
    cat48 = repo_root / "48_ai_voiceover_pacing_and_narration_templates_AI配音口播气口与台词节奏模板库"
    if not p.is_absolute():
        candidates.append(cat48 / p.name)
    for cand in candidates:
        if cand.is_file():
            return json.loads(cand.read_text(encoding="utf-8"))
    raise FileNotFoundError(f"Prosody profile not found: {profile_arg}")


def _snap_cuts_to_valleys(
    beats: list[dict[str, Any]],
    total_duration: float,
    j_cut_sec: float = 0.08,
) -> list[dict[str, Any]]:
    """Snap visual shot cut boundaries onto breath-pause valleys with J-cut pre-roll."""
    n = len(beats)
    if n == 0:
        return []
    min_shot = min(0.35, total_duration / max(1, n) * 0.6)
    cuts: list[float] = [0.0]
    for i in range(n - 1):
        prev_e = float(beats[i]["end"])
        next_s = float(beats[i + 1]["start"])
        gap = next_s - prev_e
        if gap > 0.01:
            if j_cut_sec > 0.0 and gap >= 0.04:
                t = max(prev_e + 0.02, next_s - j_cut_sec)
                t = min(t, next_s - 0.01)
            else:
                t = 0.5 * (prev_e + next_s)
        else:
            t = next_s
        lo = cuts[-1] + min_shot
        hi = total_duration - min_shot * (n - 1 - i)
        if hi < lo:
            t = cuts[-1] + (total_duration - cuts[-1]) / (n - i)
        else:
            t = max(lo, min(hi, t))
        cuts.append(round(t, 4))
    cuts.append(round(total_duration, 4))

    for i, b in enumerate(beats):
        b["index"] = i
        b["cut_start"] = cuts[i]
        b["cut_end"] = cuts[i + 1]
    return beats


def _partition_islands_dp(
    islands: list[tuple[float, float]],
    weights: list[float],
) -> list[tuple[int, int]]:
    """Group M speech islands into N contiguous clusters matching beat text weights."""
    m = len(islands)
    n = len(weights)
    durs = [max(0.05, e - s) for s, e in islands]
    tot_d = sum(durs) or 1.0
    tot_w = sum(weights) or 1.0
    pref_d = [0.0] * (m + 1)
    for i, d in enumerate(durs):
        pref_d[i + 1] = pref_d[i] + d

    inf = 1e18
    dp = [[inf] * (m + 1) for _ in range(n + 1)]
    parent = [[-1] * (m + 1) for _ in range(n + 1)]
    dp[0][0] = 0.0

    for k in range(1, n + 1):
        target = weights[k - 1] / tot_w
        for j in range(k, m - (n - k) + 1):
            for prev in range(k - 1, j):
                share = (pref_d[j] - pref_d[prev]) / tot_d
                cost = dp[k - 1][prev] + (share - target) ** 2
                if cost < dp[k][j]:
                    dp[k][j] = cost
                    parent[k][j] = prev

    ranges: list[tuple[int, int]] = []
    cur = m
    for k in range(n, 0, -1):
        prev = parent[k][cur]
        ranges.append((prev, cur))
        cur = prev
    ranges.reverse()
    return ranges


def _snap_local_rms_min(target_t: float, lo_t: float, hi_t: float, rms: np.ndarray, hop_sec: float) -> float:
    """Snap an intra-island split to the lowest RMS dip within +/-0.25s."""
    if len(rms) < 3 or hi_t <= lo_t:
        return target_t
    win_lo = max(lo_t, target_t - 0.25)
    win_hi = min(hi_t, target_t + 0.25)
    i0 = max(0, int(round(win_lo / hop_sec)))
    i1 = min(len(rms) - 1, int(round(win_hi / hop_sec)))
    if i1 <= i0:
        return target_t
    rel_min = int(np.argmin(rms[i0 : i1 + 1]))
    return round((i0 + rel_min) * hop_sec, 4)


def align_tier_a(
    transcript_beats: list[dict[str, Any]],
    *,
    script_beats: list[dict[str, Any]] | None = None,
    audio_info: dict[str, Any] | None = None,
    j_cut_sec: float = 0.08,
) -> tuple[list[dict[str, Any]], list[tuple[float, float]], list[dict[str, float]], list[float], float]:
    """Tier A: Exact Whisper JSON or SRT timestamp alignment (+ optional acoustic enrichment)."""
    if not transcript_beats:
        raise ValueError("Tier A transcript produced zero segments.")
    beats = [dict(b) for b in transcript_beats]
    if script_beats and len(script_beats) == len(beats):
        for b, sb in zip(beats, script_beats):
            b["query"] = b.get("query") or sb.get("query")
            b["category"] = b.get("category") or sb.get("category")
            b["style"] = b.get("style") or sb.get("style")

    last_end = max(float(b["end"]) for b in beats)
    if audio_info:
        total_dur = max(float(audio_info["duration_sec"]), last_end + 0.15)
        islands = list(audio_info["speech_islands"]) or [(b["start"], b["end"]) for b in beats]
        valleys = list(audio_info["breath_valleys"])
        peaks = list(audio_info["emphasis_peaks"])
    else:
        total_dur = round(last_end + 0.35, 4)
        islands = [(float(b["start"]), float(b["end"])) for b in beats]
        valleys = [
            {
                "start": round(beats[i]["end"], 4),
                "end": round(beats[i + 1]["start"], 4),
                "mid": round(0.5 * (beats[i]["end"] + beats[i + 1]["start"]), 4),
                "dur": round(beats[i + 1]["start"] - beats[i]["end"], 4),
            }
            for i in range(len(beats) - 1)
            if (beats[i + 1]["start"] - beats[i]["end"]) >= MIN_BREATH_VALLEY_SEC
        ]
        peaks = []

    _snap_cuts_to_valleys(beats, total_dur, j_cut_sec=j_cut_sec)
    return beats, islands, valleys, peaks, round(total_dur, 4)


def align_tier_b(
    script_beats: list[dict[str, Any]],
    audio_info: dict[str, Any],
    *,
    j_cut_sec: float = 0.08,
) -> tuple[list[dict[str, Any]], list[tuple[float, float]], list[dict[str, float]], list[float], float]:
    """Tier B: Zero-ASR acoustic VAD + syllable/character proportional alignment."""
    total_dur = max(0.5, float(audio_info["duration_sec"]))
    islands: list[tuple[float, float]] = list(audio_info["speech_islands"])
    valleys: list[dict[str, float]] = list(audio_info["breath_valleys"])
    peaks: list[float] = list(audio_info["emphasis_peaks"])
    rms: np.ndarray = audio_info["rms"]
    hop_sec: float = float(audio_info["hop_sec"])

    if not script_beats:
        # Synthesize placeholder narration labels per detected speech island
        n_auto = max(1, len(islands))
        script_beats = [{"text": f"画外音片段 {i + 1}", "query": None, "category": None, "style": None} for i in range(n_auto)]

    n = len(script_beats)
    m = len(islands)
    weights = [estimate_text_weight(b["text"]) for b in script_beats]
    beats: list[dict[str, Any]] = []

    if m == 0:
        tot_w = sum(weights) or 1.0
        cur = 0.0
        for b, w in zip(script_beats, weights):
            seg_d = total_dur * (w / tot_w)
            beats.append({**b, "start": round(cur, 4), "end": round(min(total_dur, cur + seg_d), 4), "words": []})
            cur += seg_d
        islands = [(b["start"], b["end"]) for b in beats]
    elif m == n:
        for b, (s, e) in zip(script_beats, islands):
            beats.append({**b, "start": round(s, 4), "end": round(e, 4), "words": []})
    elif m > n:
        groups = _partition_islands_dp(islands, weights)
        for b, (g0, g1) in zip(script_beats, groups):
            s = islands[g0][0]
            e = islands[g1 - 1][1]
            beats.append({**b, "start": round(s, 4), "end": round(e, 4), "words": []})
    else:
        # m < n: assign beats across islands proportionally, subdividing multi-beat islands at RMS dips
        isl_durs = [max(0.05, e - s) for s, e in islands]
        tot_d = sum(isl_durs) or 1.0
        tot_w = sum(weights) or 1.0
        buckets: list[list[int]] = [[] for _ in range(m)]
        cum_w = 0.0
        isl_cum = []
        acc = 0.0
        for d in isl_durs:
            acc += d / tot_d
            isl_cum.append(acc)
        for bi, w in enumerate(weights):
            mid_share = (cum_w + 0.5 * w) / tot_w
            cum_w += w
            target_isl = next((idx for idx, th in enumerate(isl_cum) if mid_share <= th + 1e-9), m - 1)
            buckets[target_isl].append(bi)
        # Ensure no empty bucket steals all beats when m <= n
        for idx in range(m):
            if not buckets[idx]:
                donor = max(range(m), key=lambda k: len(buckets[k]))
                if len(buckets[donor]) > 1:
                    if donor < idx:
                        buckets[idx].append(buckets[donor].pop())
                    else:
                        buckets[idx].append(buckets[donor].pop(0))
        flat_order = [bi for grp in buckets for bi in grp]
        if flat_order != list(range(n)):
            # Re-index sequentially preserving bucket sizes
            sizes = [len(g) for g in buckets]
            pos = 0
            buckets = []
            for sz in sizes:
                buckets.append(list(range(pos, pos + sz)))
                pos += sz

        for isl_idx, bi_list in enumerate(buckets):
            if not bi_list:
                continue
            s_i, e_i = islands[isl_idx]
            if len(bi_list) == 1:
                b = script_beats[bi_list[0]]
                beats.append({**b, "start": round(s_i, 4), "end": round(e_i, 4), "words": []})
            else:
                sub_w = [weights[bi] for bi in bi_list]
                sub_tot = sum(sub_w) or 1.0
                span = e_i - s_i
                pts = [s_i]
                acc_w = 0.0
                for k in range(len(bi_list) - 1):
                    acc_w += sub_w[k]
                    raw_t = s_i + span * (acc_w / sub_tot)
                    snapped = _snap_local_rms_min(raw_t, pts[-1] + 0.15, e_i - 0.15 * (len(bi_list) - 1 - k), rms, hop_sec)
                    pts.append(snapped)
                pts.append(e_i)
                for k, bi in enumerate(bi_list):
                    b = script_beats[bi]
                    beats.append({**b, "start": round(pts[k], 4), "end": round(pts[k + 1], 4), "words": []})

    _snap_cuts_to_valleys(beats, total_dur, j_cut_sec=j_cut_sec)
    return beats, islands, valleys, peaks, round(total_dur, 4)


def align_tier_c(
    script_beats: list[dict[str, Any]],
    prosody: dict[str, Any],
    *,
    j_cut_sec: float = 0.08,
) -> tuple[list[dict[str, Any]], list[tuple[float, float]], list[dict[str, float]], list[float], float]:
    """Tier C: Pre-build audio-ready timeline skeleton from 48_ WPM/CPM prosody curves."""
    cpm_zh = float(prosody.get("cpm_zh_target") or 260.0)
    wpm_en = float(prosody.get("wpm_en_target") or 155.0)
    cps_zh = max(1.5, cpm_zh / 60.0)
    wps_en = max(1.0, wpm_en / 60.0)
    pb = prosody.get("pause_budget_ms") or {}
    comma_s = float(pb.get("comma", 150)) / 1000.0
    period_s = float(pb.get("period", 350)) / 1000.0
    breath_s = float(pb.get("breath_in", 220)) / 1000.0
    twist_s = float(pb.get("twist_silence", 1000)) / 1000.0
    sub_c = prosody.get("subtitle_constraints") or {}
    min_cue = max(0.7, float(sub_c.get("min_cue_sec", 0.9)))

    if not script_beats:
        sample_cues = prosody.get("sample_ssml_cues") or []
        script_beats = [
            {"text": clean_spoken_text(str(c.get("text_zh") or c.get("text_en") or "")), "query": None, "category": None, "style": None}
            for c in sample_cues
            if c.get("text_zh") or c.get("text_en")
        ]
    if not script_beats:
        raise ValueError("Tier C requires --script/--script-text or a prosody profile with sample_ssml_cues.")

    beats: list[dict[str, Any]] = []
    islands: list[tuple[float, float]] = []
    valleys: list[dict[str, float]] = []
    cur = 0.25
    for i, b in enumerate(script_beats):
        zh, en, commas, has_twist = count_zh_en_units(b["text"])
        spoken_dur = (zh / cps_zh) + (en / wps_en) + (commas * comma_s)
        spoken_dur = max(min_cue, round(spoken_dur, 3))
        s = round(cur, 4)
        e = round(cur + spoken_dur, 4)
        beats.append({**b, "start": s, "end": e, "words": []})
        islands.append((s, e))
        gap = twist_s if has_twist else max(period_s, breath_s)
        if i < len(script_beats) - 1:
            valleys.append({"start": e, "end": round(e + gap, 4), "mid": round(e + 0.5 * gap, 4), "dur": round(gap, 4)})
        cur = e + gap

    total_dur = round(beats[-1]["end"] + 0.5, 4)
    _snap_cuts_to_valleys(beats, total_dur, j_cut_sec=j_cut_sec)
    return beats, islands, valleys, [], total_dur


def compute_duck_windows(
    speech_islands: list[tuple[float, float]],
    total_duration: float,
    *,
    duck_db: float = -9.5,
    lift_pause_sec: float = DRAMATIC_PAUSE_LIFT_SEC,
    ramp_sec: float = 0.22,
) -> list[dict[str, float]]:
    """Create smooth BGM duck windows around speech islands, lifting during >=0.75s pauses."""
    if not speech_islands:
        return []
    ordered = sorted((max(0.0, float(s)), min(total_duration, float(e))) for s, e in speech_islands if e > s)
    if not ordered:
        return []

    # Merge islands separated by < lift_pause_sec (keeps >= 0.75s dramatic pauses open!)
    merged: list[list[float]] = [[ordered[0][0], ordered[0][1]]]
    for s, e in ordered[1:]:
        if (s - merged[-1][1]) < lift_pause_sec:
            merged[-1][1] = max(merged[-1][1], e)
        else:
            merged.append([s, e])

    # Apply gentle pre/post padding without closing dramatic pauses
    padded: list[list[float]] = []
    for s, e in merged:
        ps = max(0.0, s - 0.08)
        pe = min(total_duration, e + 0.12)
        if padded and ps <= padded[-1][1] + 0.05:
            padded[-1][1] = max(padded[-1][1], pe)
        else:
            padded.append([ps, pe])

    return [
        {
            "start": round(s, 3),
            "end": round(max(s + 0.1, e), 3),
            "duck_db": round(float(duck_db), 2),
            "ramp_sec": round(float(ramp_sec), 2),
        }
        for s, e in padded
    ]


GENRE_PROFILES: dict[str, dict[str, str]] = {
    "suspense": {
        "visual_cats": "08,27,01,38",
        "visual_query": "悬疑 暗夜 雨夜 走廊 霓虹 线索",
        "bgm_query": "悬疑 紧张 暗夜 suspense noir",
        "sfx_query": "冲击 悬念 金属 心跳 门锁 impact",
        "trans_query": "闪白 故障 遮罩 glitch light",
    },
    "period": {
        "visual_cats": "38,08,27,01",
        "visual_query": "古风 民国 庭院 烛光 书房 玉玺",
        "bgm_query": "古风 宫廷 民国 权谋 palace",
        "sfx_query": "火漆 羊皮纸 印章 摆钟 古风",
        "trans_query": "水墨 宫门 胶片 ink",
    },
    "explainer": {
        "visual_cats": "22,08,01",
        "visual_query": "数据 图表 科技 科普 城市 现代",
        "bgm_query": "科普 财经 科技 节奏 explainer tech",
        "sfx_query": "提示 弹窗 翻页 机械 click whoosh",
        "trans_query": "扫描 几何 划像 sweep",
    },
    "finance": {
        "visual_cats": "22,08,01",
        "visual_query": "财经 数据 金融 曲线 都市 商务",
        "bgm_query": "财经 商业 商务 深度 finance",
        "sfx_query": "提示 翻页 钟声 科技 chime",
        "trans_query": "黑曜石 扫描 划像 sweep",
    },
    "scifi": {
        "visual_cats": "08,22,01",
        "visual_query": "赛博 科幻 霓虹 全息 未来 科技",
        "bgm_query": "赛博 科幻 电子 未来 cyber scifi",
        "sfx_query": "全息 故障 电子 冲击 cyber",
        "trans_query": "赛博 故障 扫描 glitch",
    },
    "healing": {
        "visual_cats": "08,01",
        "visual_query": "自然 晨光 温暖 治愈 风景 阳光",
        "bgm_query": "治愈 温暖 抒情 情感 healing warm",
        "sfx_query": "茶杯 纸张 风铃 柔和 gentle",
        "trans_query": "漏光 柔光 渐变 light",
    },
    "commercial": {
        "visual_cats": "08,01,27",
        "visual_query": "奢华 光影 质感 极简 高级 展台",
        "bgm_query": "奢品 时尚 高级 动感 luxury",
        "sfx_query": "金属 光效 冲击 whoosh",
        "trans_query": "漏光 金属 闪白 flash",
    },
}

SUBTITLE_DEFAULTS: dict[tuple[str, str], str] = {
    ("9:16", "suspense"): "12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_07_悬疑惊悚红黑冲击标题_9x16.ass",
    ("9:16", "period"): "12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_02_古风仙侠衬线烫金柔光_9x16.ass",
    ("9:16", "scifi"): "12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_03_赛博科幻青紫发光扫描_9x16.ass",
    ("9:16", "healing"): "12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_06_治愈系奶油柔和微阴影_9x16.ass",
    ("9:16", "commercial"): "12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_13_电商红金促销角标_9x16.ass",
    ("9:16", "default"): "12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_01_抖音高能爆款黄白粗体描边_9x16.ass",
    ("16:9", "finance"): "12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_11_财经蓝金高亮_16x9.ass",
    ("16:9", "explainer"): "12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_04_视频号极简知识黑底白字卡片_16x9.ass",
    ("16:9", "suspense"): "12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_05_电影宽银幕中英双语暖白_16x9.ass",
    ("16:9", "period"): "12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_05_电影宽银幕中英双语暖白_16x9.ass",
    ("16:9", "commercial"): "12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_25_奢品极简衬线大片_16x9.ass",
    ("16:9", "healing"): "12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_14_浪漫旅拍柔光手写风_16x9.ass",
    ("16:9", "default"): "12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_04_视频号极简知识黑底白字卡片_16x9.ass",
    ("3:4", "default"): "12_subtitle_styles_and_presets_字幕样式与剪辑预设/preset_49_小红书奶油种草标题_3x4.ass",
}

BEAT_CUE_LEXICON: list[tuple[str, str]] = [
    (r"雨|暴雨|雷|风暴|rain|storm", "雨夜 暴雨 霓虹"),
    (r"病房|医院|走廊|值班|hospital|corridor", "医院 走廊 暗夜"),
    (r"门|锁|钥匙|铁柜|密码|door|lock|key", "门锁 钥匙 暗夜 特写"),
    (r"信封|火漆|纸|档案|病历|登记|envelope|letter|file", "火漆 信封 证物 档案"),
    (r"表|钟|午夜|十二点|凌晨|时间|watch|clock|midnight", "怀表 午夜 钟 特写"),
    (r"灯|霓虹|街|楼|城市|窗|light|neon|city", "霓虹 夜景 城市 灯光"),
    (r"古|宫|印章|青瓷|茶|书房|烛|seal|ancient|candle", "古风 烛光 书房 玉玺"),
    (r"数据|增长|物价|工资|经济|曲线|图表|data|market|economy", "数据 图表 财经 趋势"),
    (r"真相|反转|凶手|线索|秘密|疑点|truth|twist|clue", "线索 证物 悬疑 暗夜"),
    (r"海|山|日出|阳光|森林|咖啡|花|nature|sun|forest", "自然 晨光 风景 治愈"),
]

KEN_BURNS_CYCLE = ["zoom_in", "pan_right", "zoom_out", "pan_left"]
IMAGE_EXTS = {".png", ".jpg", ".jpeg", ".webp", ".bmp", ".tif", ".tiff"}


def _resolve_genre_key(genre: str | None) -> str:
    g = (genre or "suspense").strip().lower()
    if any(k in g for k in ("period", "ancient", "palace", "republican", "wuxia", "古风", "民国", "年代")):
        return "period"
    if any(k in g for k in ("finance", "macro", "econ", "stock", "财经", "宏观", "金融")):
        return "finance"
    if any(k in g for k in ("explain", "knowledge", "edu", "tech", "科普", "知识", "讲解")):
        return "explainer"
    if any(k in g for k in ("scifi", "cyber", "future", "科幻", "赛博")):
        return "scifi"
    if any(k in g for k in ("heal", "warm", "travel", "food", "life", "治愈", "温暖", "旅拍")):
        return "healing"
    if any(k in g for k in ("comm", "lux", "brand", "product", "商业", "奢", "带货", "产品")):
        return "commercial"
    return "suspense"


def extract_beat_query(beat: dict[str, Any], genre_profile: dict[str, str], mood: str | None) -> str:
    if beat.get("query"):
        return str(beat["query"]).strip()
    txt = str(beat.get("text") or "")
    parts: list[str] = []
    for pat, kw in BEAT_CUE_LEXICON:
        if re.search(pat, txt, re.IGNORECASE):
            parts.append(kw)
    if mood:
        parts.append(mood)
    if parts:
        return " ".join(parts[:3])
    # Fallback: combine concise text snippet with genre query
    return f"{txt[:18]} {genre_profile['visual_query']}"


def _is_valid_shot_candidate(rec: dict[str, Any], allow_cat22: bool = False) -> bool:
    rel = str(rec.get("relative_path") or "")
    mode = str(rec.get("compositing_mode") or "").lower()
    if rec.get("contains_people") or rec.get("contains_vocals"):
        return False
    if rel.startswith("22_"):
        return allow_cat22 and rel.lower().endswith(".mp4") and mode in ("direct_track", "screen_blend")
    return mode == "direct_track" and Path(rel).suffix.lower() in (IMAGE_EXTS | {".mp4", ".mov"})


def _pick_visual_shot(
    retriever: AssetRetriever,
    beat: dict[str, Any],
    *,
    aspect: str,
    genre_key: str,
    genre_profile: dict[str, str],
    mood: str | None,
    used_paths: set[str],
    last_path: str | None,
) -> dict[str, Any]:
    cats = str(beat.get("category") or genre_profile["visual_cats"])
    allow_22 = "22" in cats or genre_key in ("explainer", "finance", "scifi")
    q = extract_beat_query(beat, genre_profile, mood)

    attempts: list[dict[str, Any]] = [
        {"category": cats, "aspect": aspect, "query": q, "top_k": 24},
        {"category": genre_profile["visual_cats"], "aspect": aspect, "query": genre_profile["visual_query"], "top_k": 32},
        {"category": "08,27,01,38,22", "aspect": aspect, "query": None, "top_k": 48},
        {"category": "08,01,27,38", "aspect": None, "query": None, "top_k": 48},
    ]

    fallback_any: dict[str, Any] | None = None
    for kw in attempts:
        res = retriever.search(
            category=kw["category"],
            aspect=kw["aspect"],
            query=kw["query"],
            no_people=True,
            no_vocals=True,
            top_k=kw["top_k"],
        )
        cands = [r for r in res.get("results", []) if _is_valid_shot_candidate(r, allow_cat22=allow_22)]
        for r in cands:
            rel = r["relative_path"]
            if rel not in used_paths and rel != last_path:
                return r
        if fallback_any is None:
            for r in cands:
                if r["relative_path"] != last_path:
                    fallback_any = r
                    break
            if fallback_any is None and cands:
                fallback_any = cands[0]

    if fallback_any is None:
        raise RuntimeError(f"No non-human visual shots available in catalog for aspect={aspect}.")
    return fallback_any


def _pick_transition(
    retriever: AssetRetriever,
    *,
    aspect: str,
    genre_profile: dict[str, str],
    last_trans: str | None,
) -> dict[str, Any] | None:
    """Pick aspect-matched peak-aligned 44_ alpha or 03_ screen transition (zero drift)."""
    attempts = [
        {"category": "44,03", "aspect": aspect, "query": genre_profile["trans_query"], "top_k": 20},
        {"category": "44,03", "aspect": aspect, "query": None, "top_k": 24},
        {"category": "03", "aspect": None, "query": genre_profile["trans_query"], "top_k": 20},
        {"category": "03", "aspect": None, "query": None, "top_k": 20},
    ]
    for kw in attempts:
        res = retriever.search(
            category=kw["category"],
            aspect=kw["aspect"],
            query=kw["query"],
            no_people=True,
            no_vocals=True,
            top_k=kw["top_k"],
        )
        cands = [
            r
            for r in res.get("results", [])
            if str(r.get("compositing_mode") or "").lower() in ("alpha_over", "screen_blend")
        ]
        for r in cands:
            if r["relative_path"] != last_trans:
                return r
        if cands:
            return cands[0]
    return None


def _pick_bgm(
    retriever: AssetRetriever,
    *,
    repo_root: Path,
    genre_profile: dict[str, str],
    prosody: dict[str, Any] | None,
    mood: str | None,
) -> tuple[str, float]:
    """Prefer 48_ prosody voice-pocket mix -> 28_ -20 LUFS voice-pocket -> 02_ BGM."""
    if prosody and prosody.get("voice_pocket_mix_path"):
        rel = str(prosody["voice_pocket_mix_path"])
        if (repo_root / rel).is_file():
            return rel, 0.0

    q = f"{genre_profile['bgm_query']} {mood or ''}".strip()
    for cats, mode, gain in [
        ("28", "audio_bed_voice_pocket", 0.0),
        ("02", "audio_bus", -15.0),
    ]:
        for query_try in (q, None):
            res = retriever.search(
                category=cats,
                compositing_mode=mode,
                query=query_try,
                min_dur=10.0,
                no_people=True,
                no_vocals=True,
                top_k=10,
                with_meta=True,
            )
            for r in res.get("results", []):
                rel = r["relative_path"]
                if Path(rel).suffix.lower() in (".wav", ".mp3", ".m4a", ".flac"):
                    meta_gain = ((r.get("full_meta") or {}).get("compositing") or {}).get("recommended_gain_db")
                    use_gain = float(meta_gain) if (cats == "28" and meta_gain is not None) else gain
                    return rel, use_gain
    raise RuntimeError("No non-vocal BGM audio asset found in categories 28_ or 02_.")


def _pick_sfx_events(
    retriever: AssetRetriever,
    *,
    beats: list[dict[str, Any]],
    emphasis_peaks: list[float],
    total_duration: float,
    genre_profile: dict[str, str],
) -> list[dict[str, Any]]:
    """Select subtle peak-aligned foley/SFX accents from 41_/02_ at emphasis peaks & key cuts."""
    target_times: list[tuple[float, str]] = []
    for t in emphasis_peaks:
        if 0.25 <= t <= total_duration - 0.25:
            beat_txt = next((b["text"] for b in beats if b["cut_start"] <= t <= b["cut_end"]), "")
            target_times.append((round(t, 3), beat_txt))

    # If no acoustic peaks detected (e.g. Tier C or flat synthetic voice), accent selected cut boundaries
    if not target_times and len(beats) > 1:
        step = max(1, len(beats) // 3)
        for i in range(1, len(beats), step):
            t_cut = float(beats[i]["cut_start"])
            if 0.35 <= t_cut <= total_duration - 0.35:
                target_times.append((round(t_cut, 3), beats[i]["text"]))

    # Enforce tasteful minimum 1.6s spacing between SFX accents
    spaced: list[tuple[float, str]] = []
    for t, ctx in sorted(target_times, key=lambda x: x[0]):
        if not spaced or (t - spaced[-1][0]) >= 1.6:
            spaced.append((t, ctx))
    spaced = spaced[:6]

    events: list[dict[str, Any]] = []
    used_sfx: set[str] = set()
    for t_sec, ctx in spaced:
        q = f"{ctx[:12]} {genre_profile['sfx_query']}".strip()
        chosen: dict[str, Any] | None = None
        for q_try in (q, genre_profile["sfx_query"], None):
            res = retriever.search(
                category="41,02",
                compositing_mode="audio_bus",
                max_dur=4.5,
                query=q_try,
                no_people=True,
                no_vocals=True,
                top_k=15,
            )
            cands = [
                r
                for r in res.get("results", [])
                if Path(r["relative_path"]).suffix.lower() in (".wav", ".mp3")
                and ("foley" in r["relative_path"].lower() or "sfx" in r["relative_path"].lower() or "sting" in r["relative_path"].lower())
            ]
            for r in cands:
                if r["relative_path"] not in used_sfx:
                    chosen = r
                    break
            if chosen:
                break
        if chosen:
            used_sfx.add(chosen["relative_path"])
            events.append(
                {
                    "path": chosen["relative_path"],
                    "at": t_sec,
                    "align_peak": True,
                    "gain_db": -13.0,
                }
            )
    return events


def _resolve_room_ir(room_ir: str | None, prosody: dict[str, Any] | None, repo_root: Path) -> str | None:
    if not room_ir:
        return None
    if str(room_ir).strip().lower() == "auto":
        cand = (prosody or {}).get("recommended_ir_path")
        if cand and (repo_root / cand).is_file():
            return str(cand)
        return None
    p = Path(room_ir)
    cat36 = repo_root / "36_ai_layered_soundscapes_and_roomtones_场景空间底噪与多维环境声场"
    for cand in (p, repo_root / p, cat36 / p.name):
        if cand.is_file():
            try:
                return cand.resolve().relative_to(repo_root.resolve()).as_posix()
            except ValueError:
                return str(cand.resolve())
    raise FileNotFoundError(f"Room IR WAV not found: {room_ir}")


def _select_subtitle_preset(
    subtitle_style: str | None,
    prosody: dict[str, Any] | None,
    aspect: str,
    genre_key: str,
    repo_root: Path,
) -> str:
    cat12 = repo_root / "12_subtitle_styles_and_presets_字幕样式与剪辑预设"
    if subtitle_style:
        p = Path(subtitle_style)
        for cand in (repo_root / p, cat12 / p.name, p):
            if cand.is_file():
                try:
                    return cand.resolve().relative_to(repo_root.resolve()).as_posix()
                except ValueError:
                    return str(cand.resolve())
        raise FileNotFoundError(f"Subtitle style preset not found: {subtitle_style}")

    if aspect == "16:9":
        aspect_tag, ar_key = "16x9", "16:9"
    elif aspect == "3:4":
        aspect_tag, ar_key = "3x4", "3:4"
    else:
        aspect_tag, ar_key = "9x16", "9:16"
    if prosody and prosody.get("subtitle_preset_path"):
        rel = str(prosody["subtitle_preset_path"])
        if (repo_root / rel).is_file() and (aspect_tag in rel or aspect == "1:1"):
            return rel

    for key in ((ar_key, genre_key), (ar_key, "default")):
        rel = SUBTITLE_DEFAULTS.get(key)
        if rel and (repo_root / rel).is_file():
            return rel

    # Dynamic scan fallback in 12_
    if cat12.is_dir():
        for ass in sorted(cat12.glob(f"preset_*_{aspect_tag}.ass")):
            return ass.relative_to(repo_root).as_posix()
        for ass in sorted(cat12.glob("preset_*.ass")):
            return ass.relative_to(repo_root).as_posix()
    raise FileNotFoundError("No .ass subtitle style preset found in 12_subtitle_styles_and_presets.")


def _format_ass_time(sec: float) -> str:
    s = max(0.0, float(sec))
    h = int(s // 3600)
    m = int((s % 3600) // 60)
    rem = s % 60.0
    cs = int(round(rem * 100))
    if cs >= 6000:
        m += 1
        cs -= 6000
    if m >= 60:
        h += 1
        m -= 60
    return f"{h}:{m:02d}:{cs // 100:02d}.{cs % 100:02d}"


def _wrap_subtitle_text(text: str, max_zh: int, max_en: int) -> str:
    """Wrap long captions neatly at punctuation or balanced midpoints."""
    clean = text.strip()
    is_cjk = len(CJK_CHAR_RE.findall(clean)) >= max(2, len(clean) // 4)
    limit = max_zh if is_cjk else max_en
    if len(clean) <= limit:
        return clean
    if is_cjk:
        # Prefer splitting near center on natural Chinese punctuation
        mid = len(clean) // 2
        best_pos = -1
        best_dist = 999
        for idx, ch in enumerate(clean):
            if ch in "，。！？；：、 " and 3 <= idx <= len(clean) - 3:
                dist = abs(idx - mid)
                if dist < best_dist:
                    best_dist = dist
                    best_pos = idx + (0 if ch == " " else 1)
        if best_pos > 0:
            left = clean[:best_pos].strip()
            right = clean[best_pos:].strip()
            if left and right:
                return f"{left}\n{right}"
        return f"{clean[:mid].strip()}\n{clean[mid:].strip()}"

    words = clean.split()
    lines: list[str] = []
    cur: list[str] = []
    for w in words:
        trial = " ".join(cur + [w])
        if cur and len(trial) > limit:
            lines.append(" ".join(cur))
            cur = [w]
        else:
            cur.append(w)
    if cur:
        lines.append(" ".join(cur))
    return "\n".join(lines[:2])


def _extract_ass_header_and_styles(preset_abs: Path, width: int, height: int) -> tuple[str, list[str]]:
    """Extract [Script Info] and [V4+ Styles] verbatim from a 12_ preset .ass file."""
    raw = preset_abs.read_text(encoding="utf-8-sig", errors="ignore")
    kept_lines: list[str] = []
    style_names: list[str] = []
    for line in raw.splitlines():
        st = line.strip()
        if st.lower() == "[events]":
            break
        if st.lower().startswith("style:"):
            sname = st.split(":", 1)[1].split(",", 1)[0].strip()
            if sname:
                style_names.append(sname)
        kept_lines.append(line)
    if not kept_lines:
        kept_lines = [
            "[Script Info]",
            "ScriptType: v4.00+",
            f"PlayResX: {width}",
            f"PlayResY: {height}",
            "ScaledBorderAndShadow: yes",
            "WrapStyle: 1",
            "YCbCr Matrix: TV.709",
            "",
            "[V4+ Styles]",
            "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
            "Style: Main,PingFang SC,64,&H00FFFFFF,&H0026D8FF,&H0012100E,&H88000000,-1,0,0,0,100,100,2,0,1,5,3,2,64,64,220,1",
        ]
        style_names = ["Main"]
    header = "\n".join(kept_lines).rstrip() + "\n\n"
    return header, (style_names or ["Main"])


def _format_karaoke_ass(beat: dict[str, Any], wrapped_text: str) -> str:
    """Format \\kf centisecond word-highlight tags when word timings are available."""
    words = beat.get("words") or []
    if not words:
        return wrapped_text.replace("\n", "\\N")
    tokens: list[str] = []
    for idx, w in enumerate(words):
        dur_cs = max(2, int(round((float(w["end"]) - float(w["start"])) * 100.0)))
        wtxt = str(w["word"])
        sep = "" if (idx == 0 or CJK_CHAR_RE.search(wtxt)) else " "
        tokens.append(f"{sep}{{\\kf{dur_cs}}}{wtxt}")
    return "".join(tokens)


def generate_ass_and_lines(
    preset_abs: Path,
    beats: list[dict[str, Any]],
    *,
    width: int,
    height: int,
    aspect: str,
    karaoke: bool = False,
    prosody: dict[str, Any] | None = None,
) -> tuple[str, list[dict[str, Any]]]:
    """Build synchronized standalone .ass content + inline timeline subtitles.lines."""
    header, style_names = _extract_ass_header_and_styles(preset_abs, width, height)
    main_style = "Main" if "Main" in style_names else style_names[0]
    sub_style = "Sub" if "Sub" in style_names else main_style

    sc = (prosody or {}).get("subtitle_constraints") or {}
    max_zh = int(sc.get("max_chars_zh_per_line") or (14 if aspect in ("9:16", "3:4", "4:5") else 22))
    max_en = int(sc.get("max_chars_en_per_line") or (34 if aspect in ("9:16", "3:4", "4:5") else 48))

    ev_lines = [
        "[Events]",
        "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text",
    ]
    inline_lines: list[dict[str, Any]] = []

    for i, b in enumerate(beats):
        start = round(max(0.0, float(b["start"])), 3)
        end = round(max(start + 0.15, float(b["end"])), 3)
        if i + 1 < len(beats):
            nxt_s = float(beats[i + 1]["start"])
            if end > nxt_s - 0.02 and nxt_s > start + 0.15:
                end = round(nxt_s - 0.02, 3)

        style = b.get("style") or (main_style if (i == 0 or i == len(beats) - 1) else sub_style)
        if style not in style_names:
            style = main_style
        wrapped = _wrap_subtitle_text(str(b["text"]), max_zh=max_zh, max_en=max_en)

        if karaoke and b.get("words"):
            ass_text = "{\\fad(60,60)}" + _format_karaoke_ass(b, wrapped)
        else:
            ass_text = "{\\fad(70,70)}" + wrapped.replace("\n", "\\N")

        ev_lines.append(
            f"Dialogue: 0,{_format_ass_time(start)},{_format_ass_time(end)},{style},,0,0,0,,{ass_text}"
        )
        inline_lines.append({"start": start, "end": end, "style": style, "text": wrapped})

    return header + "\n".join(ev_lines) + "\n", inline_lines


def _safe_recipe_id(raw: str | None) -> str:
    slug = re.sub(r"[^a-zA-Z0-9_-]+", "_", (raw or "voice_compiled_edit").strip()).strip("_")
    return slug or "voice_compiled_edit"


def compile_voice_to_timeline(
    *,
    voice_path: str | Path | None = None,
    script_path: str | Path | None = None,
    script_text: str | None = None,
    whisper_json: str | Path | None = None,
    transcript_srt: str | Path | None = None,
    prosody_profile: str | Path | None = None,
    out_edit_json: str | Path | None = None,
    out_ass: str | Path | None = None,
    aspect: str = "9:16",
    fps: int = 30,
    genre: str = "suspense",
    mood: str | None = None,
    subtitle_style: str | None = None,
    room_ir: str | None = None,
    j_cut_sec: float = 0.08,
    karaoke: bool = False,
    duck_db: float | None = None,
    recipe_id: str | None = None,
    title_zh: str | None = None,
    title_en: str | None = None,
    repo_root: str | Path | None = None,
    ffmpeg_bin: str | None = None,
) -> dict[str, Any]:
    """Compile external voiceover / transcript / prosody profile into 26_ .edit.json + .ass."""
    root = Path(repo_root).resolve() if repo_root else default_repo_root()
    prosody = load_prosody_profile(prosody_profile, root)

    eff_aspect = normalize_aspect(aspect or (prosody.get("aspect_ratio") if prosody else "9:16"))
    width, height = ASPECT_CANVAS.get(eff_aspect, (1080, 1920))
    genre_key = _resolve_genre_key(genre or (prosody.get("genre_en") if prosody else "suspense"))
    genre_profile = GENRE_PROFILES[genre_key]
    eff_duck_db = float(duck_db if duck_db is not None else -9.5)

    v_path = Path(voice_path).resolve() if voice_path else None
    s_path = Path(script_path).resolve() if script_path else None
    script_beats = parse_script(script_path=s_path, script_text=script_text)

    audio_info: dict[str, Any] | None = None
    if v_path is not None:
        ff = resolve_ffmpeg(ffmpeg_bin)
        audio_info = analyze_voice_audio(v_path, ff)

    # Select alignment tier: A (Whisper/SRT) -> B (Voice DSP + Script) -> C (48_ Prosody Skeleton)
    if whisper_json or transcript_srt:
        tier = "tier_a_transcript"
        t_beats = parse_whisper_json(Path(whisper_json).resolve()) if whisper_json else parse_srt(Path(transcript_srt).resolve())
        beats, speech_islands, breath_valleys, emphasis_peaks, total_dur = align_tier_a(
            t_beats, script_beats=script_beats, audio_info=audio_info, j_cut_sec=j_cut_sec
        )
    elif audio_info is not None:
        tier = "tier_b_acoustic_vad"
        beats, speech_islands, breath_valleys, emphasis_peaks, total_dur = align_tier_b(
            script_beats, audio_info, j_cut_sec=j_cut_sec
        )
    else:
        tier = "tier_c_prosody_skeleton"
        eff_prosody = prosody or {
            "cpm_zh_target": 260,
            "wpm_en_target": 155,
            "pause_budget_ms": {"comma": 150, "period": 350, "breath_in": 220, "twist_silence": 1000},
            "subtitle_constraints": {"min_cue_sec": 0.9},
        }
        beats, speech_islands, breath_valleys, emphasis_peaks, total_dur = align_tier_c(
            script_beats, eff_prosody, j_cut_sec=j_cut_sec
        )

    # Vault Auto-Orchestration via AssetRetriever (strictly no_people=True, no_vocals=True)
    retriever = AssetRetriever(repo_root=root)
    shots: list[dict[str, Any]] = []
    used_paths: set[str] = set()
    last_path: str | None = None
    last_trans: str | None = None

    for idx, beat in enumerate(beats):
        cand = _pick_visual_shot(
            retriever,
            beat,
            aspect=eff_aspect,
            genre_key=genre_key,
            genre_profile=genre_profile,
            mood=mood,
            used_paths=used_paths,
            last_path=last_path,
        )
        rel = cand["relative_path"]
        used_paths.add(rel)
        last_path = rel
        dur = round(max(0.25, float(beat["cut_end"]) - float(beat["cut_start"])), 3)

        shot_obj: dict[str, Any] = {
            "id": f"s{idx + 1:02d}",
            "path": rel,
            "duration": dur,
            "notes": f"VO [{beat['start']:.2f}s-{beat['end']:.2f}s]: {beat['text'][:32]}",
        }
        if Path(rel).suffix.lower() in IMAGE_EXTS:
            shot_obj["ken_burns"] = KEN_BURNS_CYCLE[idx % len(KEN_BURNS_CYCLE)]
            shot_obj["zoom_amount"] = 0.10
        else:
            src_dur = float(cand.get("duration_sec") or 0.0)
            if 0.0 < src_dur < dur:
                shot_obj["loop"] = True

        # Attach peak-aligned 44_/03_ transition with micro_xfade=0.0 (zero timeline drift!)
        if idx < len(beats) - 1:
            tr = _pick_transition(retriever, aspect=eff_aspect, genre_profile=genre_profile, last_trans=last_trans)
            if tr:
                last_trans = tr["relative_path"]
                shot_obj["transition_out"] = {
                    "type": "auto",
                    "path": tr["relative_path"],
                    "micro_xfade": 0.0,
                    "use_audio": True,
                }
        shots.append(shot_obj)

    # Exact duration check: sum of shots
    sum_dur = round(sum(float(s["duration"]) for s in shots), 3)
    duck_windows = compute_duck_windows(speech_islands, sum_dur, duck_db=eff_duck_db)
    bgm_rel, bgm_gain = _pick_bgm(retriever, repo_root=root, genre_profile=genre_profile, prosody=prosody, mood=mood)
    sfx_events = _pick_sfx_events(
        retriever,
        beats=beats,
        emphasis_peaks=emphasis_peaks,
        total_duration=sum_dur,
        genre_profile=genre_profile,
    )

    audio_block: dict[str, Any] = {}
    vo_out_path: str | None = None
    resolved_ir = _resolve_room_ir(room_ir, prosody, root)
    if v_path is not None:
        try:
            vo_out_path = v_path.relative_to(root).as_posix()
        except ValueError:
            vo_out_path = str(v_path)
        vo_cfg: dict[str, Any] = {"path": vo_out_path, "gain_db": 0.0, "start": 0.0}
        if resolved_ir:
            vo_cfg["room_ir"] = resolved_ir
        audio_block["voiceover"] = vo_cfg

    audio_block["bgm"] = {
        "path": bgm_rel,
        "gain_db": round(bgm_gain, 2),
        "loop": True,
        "fade_in": 0.3,
        "fade_out": 0.6,
        "duck_windows": duck_windows,
    }
    if prosody and prosody.get("recommended_roomtone_path"):
        rt_rel = str(prosody["recommended_roomtone_path"])
        if (root / rt_rel).is_file():
            audio_block["ambience"] = {"path": rt_rel, "gain_db": -28.0, "loop": True}
    if sfx_events:
        audio_block["sfx"] = sfx_events
    audio_block["master"] = {"target_lufs": -14.0, "true_peak_db": -1.5, "lra": 11.0}

    # Subtitles: standalone .ass + repo-relative preset + inline lines inside .edit.json
    sub_preset_rel = _select_subtitle_preset(subtitle_style, prosody, eff_aspect, genre_key, root)
    ass_text, sub_lines = generate_ass_and_lines(
        root / sub_preset_rel,
        beats,
        width=width,
        height=height,
        aspect=eff_aspect,
        karaoke=karaoke,
        prosody=prosody,
    )

    rec_id = _safe_recipe_id(
        recipe_id or (Path(out_edit_json).stem.replace(".edit", "") if out_edit_json else f"vo_{genre_key}_{eff_aspect.replace(':', 'x')}")
    )
    timeline: dict[str, Any] = {
        "schema_version": "1.0",
        "recipe_id": rec_id,
        "title_zh": title_zh or f"音频优先口播自动剪辑工程（{genre_key} · {eff_aspect}）",
        "title_en": title_en or f"Audio-First Voiceover Timeline ({genre_key}, {eff_aspect})",
        "genre": f"{genre_key}_{eff_aspect.replace(':', 'x')}",
        "description_zh": f"由 voice_to_timeline_compiler.py（{tier}）自动对齐 {len(shots)} 镜气口切点、{len(duck_windows)} 段闪避包络与同步字幕。",
        "description_en": f"Auto-compiled via voice_to_timeline_compiler.py ({tier}) with {len(shots)} speech-aligned shots, {len(duck_windows)} duck windows, and synchronized ASS captions.",
        "canvas": {"width": width, "height": height, "fps": int(fps), "aspect_ratio": eff_aspect},
        "video_master": {"crf": 18, "preset": "medium", "fade_in": 0.2, "fade_out": 0.35},
        "shots": shots,
        "audio": audio_block,
        "subtitles": {"path": sub_preset_rel, "lines": sub_lines},
        "compiler_metadata": {
            "alignment_tier": tier,
            "j_cut_sec": round(float(j_cut_sec), 3),
            "speech_islands": [[round(s, 3), round(e, 3)] for s, e in speech_islands],
            "breath_valleys_count": len(breath_valleys),
            "emphasis_peaks_sec": emphasis_peaks,
            "prosody_profile": str(prosody_profile) if prosody_profile else None,
        },
    }

    written_edit: str | None = None
    if out_edit_json:
        ep = Path(out_edit_json).resolve()
        ep.parent.mkdir(parents=True, exist_ok=True)
        ep.write_text(json.dumps(timeline, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        written_edit = str(ep)

    written_ass: str | None = None
    if out_ass:
        ap = Path(out_ass).resolve()
        ap.parent.mkdir(parents=True, exist_ok=True)
        ap.write_text(ass_text, encoding="utf-8")
        written_ass = str(ap)

    return {
        "status": "ok",
        "alignment_tier": tier,
        "recipe_id": rec_id,
        "edit_json_path": written_edit,
        "ass_path": written_ass,
        "aspect_ratio": eff_aspect,
        "total_duration_sec": sum_dur,
        "shots_count": len(shots),
        "speech_islands_count": len(speech_islands),
        "breath_valleys_count": len(breath_valleys),
        "duck_windows_count": len(duck_windows),
        "emphasis_peaks_sec": emphasis_peaks,
        "sfx_count": len(sfx_events),
        "subtitle_lines_count": len(sub_lines),
        "subtitle_preset": sub_preset_rel,
        "bgm_path": bgm_rel,
        "voiceover_path": vo_out_path,
        "room_ir": resolved_ir,
        "timeline": timeline,
    }


def build_arg_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        description="Audio-First Voiceover-to-Timeline Compiler (3-tier alignment -> 26_ .edit.json + .ass)."
    )
    p.add_argument("--voice", "--audio", dest="voice", default=None, help="External voiceover WAV/MP3/M4A path.")
    p.add_argument("--script", "--script-path", dest="script", default=None, help="Script file (.txt, 43_ .md, or .json).")
    p.add_argument("--script-text", default=None, help="Inline script text (alternative to --script).")
    p.add_argument("--whisper-json", default=None, help="Tier A: Whisper/WhisperX segment/word JSON path.")
    p.add_argument("--transcript-srt", default=None, help="Tier A: SRT transcript path.")
    p.add_argument("--prosody-profile", default=None, help="Tier C / hint: 48_/vo_prosody_*.json path.")
    p.add_argument("--out", "--out-edit-json", dest="out_edit_json", default=None, help="Output .edit.json path.")
    p.add_argument("--out-ass", default=None, help="Output standalone synchronized .ass subtitle path.")
    p.add_argument("--aspect", default="9:16", help="Canvas aspect ratio: 9:16, 16:9, 3:4, 4:5, or 1:1 (default: 9:16).")
    p.add_argument("--fps", type=int, default=30, choices=[24, 25, 30, 60], help="Output FPS (default: 30).")
    p.add_argument("--genre", default="suspense", help="Genre hint (suspense, period, explainer, finance, scifi, healing, commercial).")
    p.add_argument("--mood", default=None, help="Optional bilingual mood query hint.")
    p.add_argument("--subtitle-style", default=None, help="Optional 12_/preset_*.ass template path.")
    p.add_argument("--room-ir", default=None, help="Optional 36_/ir_*.wav convolution IR path (or 'auto').")
    p.add_argument("--j-cut", type=float, default=0.08, help="J-cut visual pre-roll seconds before speech onset (default: 0.08).")
    p.add_argument("--karaoke", action="store_true", help="Emit \\kf karaoke highlight tags when word timings exist.")
    p.add_argument("--duck-db", type=float, default=-9.5, help="BGM duck attenuation in dB during speech (default: -9.5).")
    p.add_argument("--recipe-id", default=None, help="Optional recipe_id slug for emitted .edit.json.")
    p.add_argument("--title-zh", default=None, help="Optional Chinese title.")
    p.add_argument("--title-en", default=None, help="Optional English title.")
    p.add_argument("--root", default=None, help="Repository root containing 01_..50_ assets.")
    p.add_argument("--ffmpeg", default=None, help="Explicit ffmpeg binary path.")
    p.add_argument("--compact", action="store_true", help="Print compact single-line JSON summary.")
    return p


def main(argv: list[str] | None = None) -> int:
    parser = build_arg_parser()
    args = parser.parse_args(argv)
    if not any([args.voice, args.whisper_json, args.transcript_srt, args.prosody_profile, args.script, args.script_text]):
        parser.error("Provide at least one input: --voice, --whisper-json, --transcript-srt, --prosody-profile, or --script.")

    result = compile_voice_to_timeline(
        voice_path=args.voice,
        script_path=args.script,
        script_text=args.script_text,
        whisper_json=args.whisper_json,
        transcript_srt=args.transcript_srt,
        prosody_profile=args.prosody_profile,
        out_edit_json=args.out_edit_json,
        out_ass=args.out_ass,
        aspect=args.aspect,
        fps=args.fps,
        genre=args.genre,
        mood=args.mood,
        subtitle_style=args.subtitle_style,
        room_ir=args.room_ir,
        j_cut_sec=args.j_cut,
        karaoke=args.karaoke,
        duck_db=args.duck_db,
        recipe_id=args.recipe_id,
        title_zh=args.title_zh,
        title_en=args.title_en,
        repo_root=args.root,
        ffmpeg_bin=args.ffmpeg,
    )
    summary = {k: v for k, v in result.items() if k != "timeline"}
    if args.compact:
        print(json.dumps(summary, ensure_ascii=False, separators=(",", ":")))
    else:
        print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
