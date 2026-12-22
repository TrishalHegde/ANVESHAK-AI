from __future__ import annotations

import json
import logging
import re
import shutil
import subprocess
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from app.core.config import get_settings
from app.schemas.media import MediaMetadata
from app.services.media_service import compute_sha256

logger = logging.getLogger(__name__)


def get_ffmpeg_exe() -> Optional[str]:
    """Return system ffmpeg if on PATH, otherwise the bundled imageio-ffmpeg binary."""
    system_exe = shutil.which("ffmpeg")
    if system_exe:
        return system_exe
    try:
        import imageio_ffmpeg  # type: ignore

        exe = imageio_ffmpeg.get_ffmpeg_exe()
        if exe and Path(exe).exists():
            return exe
    except Exception as exc:
        logger.debug("imageio-ffmpeg lookup failed: %s", exc)
    return None


def ffmpeg_available() -> bool:
    return bool(get_ffmpeg_exe())


def format_timestamp(seconds: float) -> str:
    total = max(0, int(round(seconds)))
    mins, secs = divmod(total, 60)
    hrs, mins = divmod(mins, 60)
    if hrs > 0:
        return f"{hrs:02d}:{mins:02d}:{secs:02d}"
    return f"{mins:02d}:{secs:02d}"


def _parse_ffmpeg_probe(stderr_text: str) -> Dict[str, Any]:
    """Parse duration, resolution, fps, audio presence, and encoder tags from `ffmpeg -i` output."""
    info: Dict[str, Any] = {
        "duration_seconds": None,
        "width": None,
        "height": None,
        "frame_rate": None,
        "has_audio": False,
        "metadata_tags": {},
    }

    dur_match = re.search(r"Duration:\s*(\d{2}):(\d{2}):(\d{2}(?:\.\d+)?)", stderr_text)
    if dur_match:
        hrs = int(dur_match.group(1))
        mins = int(dur_match.group(2))
        secs = float(dur_match.group(3))
        info["duration_seconds"] = round(hrs * 3600 + mins * 60 + secs, 2)

    vid_match = re.search(r"Stream\s+#\d+:\d+.*?Video:\s*[^\n]*?,\s*(\d{2,5})x(\d{2,5})", stderr_text)
    if vid_match:
        info["width"] = int(vid_match.group(1))
        info["height"] = int(vid_match.group(2))

    fps_match = re.search(r"Stream\s+#\d+:\d+.*?Video:.*?,\s*(\d+(?:\.\d+)?)\s*fps", stderr_text)
    if fps_match:
        info["frame_rate"] = round(float(fps_match.group(1)), 2)

    if re.search(r"Stream\s+#\d+:\d+.*?Audio:", stderr_text):
        info["has_audio"] = True

    enc_match = re.search(r"\bencoder\s*:\s*([^\r\n]+)", stderr_text, re.IGNORECASE)
    if enc_match:
        info["metadata_tags"]["encoder"] = enc_match.group(1).strip()[:160]

    brand_match = re.search(r"\bmajor_brand\s*:\s*([^\r\n]+)", stderr_text, re.IGNORECASE)
    if brand_match:
        info["metadata_tags"]["major_brand"] = brand_match.group(1).strip()[:64]

    return info


def probe_video_metadata(path: Path, mime_type: str) -> MediaMetadata:
    """Validate & probe video metadata via FFprobe or bundled FFmpeg (never shell=True)."""
    settings = get_settings()
    file_size = path.stat().st_size
    sha256 = compute_sha256(path)

    ffprobe_exe = shutil.which("ffprobe")
    if ffprobe_exe:
        cmd = [
            ffprobe_exe,
            "-v",
            "quiet",
            "-print_format",
            "json",
            "-show_format",
            "-show_streams",
            str(path),
        ]
        try:
            proc = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=min(30, settings.media_processing_timeout_seconds),
                check=False,
            )
            if proc.returncode == 0:
                data = json.loads(proc.stdout or "{}")
                fmt = data.get("format") or {}
                streams = data.get("streams") or []

                duration: Optional[float] = (
                    round(float(fmt["duration"]), 2) if fmt.get("duration") is not None else None
                )
                width: Optional[int] = None
                height: Optional[int] = None
                fps: Optional[float] = None
                has_audio = False
                tags = {
                    k: str(v)[:160]
                    for k, v in (fmt.get("tags") or {}).items()
                    if k.lower() in ("encoder", "major_brand", "creation_time", "comment", "software")
                }

                for stream in streams:
                    codec_type = stream.get("codec_type")
                    if codec_type == "video" and width is None:
                        width = stream.get("width")
                        height = stream.get("height")
                        rate = stream.get("r_frame_rate") or ""
                        if "/" in rate:
                            num, den = rate.split("/", 1)
                            try:
                                if float(den) > 0:
                                    fps = round(float(num) / float(den), 2)
                            except ValueError:
                                pass
                    elif codec_type == "audio":
                        has_audio = True

                return MediaMetadata(
                    media_type="video",
                    mime_type=mime_type,
                    file_size_bytes=file_size,
                    sha256_hash=sha256,
                    width=width,
                    height=height,
                    duration_seconds=duration,
                    frame_rate=fps,
                    has_audio=has_audio,
                    exif_available=bool(tags),
                    exif_summary=tags,
                    metadata_note=None,
                )
        except Exception as exc:
            logger.warning("FFprobe failed for %s: %s", path.name, exc)

    # Fallback: bundled imageio-ffmpeg `ffmpeg -i` stderr probe
    ffmpeg_exe = get_ffmpeg_exe()
    if not ffmpeg_exe:
        return MediaMetadata(
            media_type="video",
            mime_type=mime_type,
            file_size_bytes=file_size,
            sha256_hash=sha256,
            metadata_note=(
                "FFmpeg is not installed on this server. "
                "Duration, resolution, frame extraction, and audio extraction are unavailable."
            ),
        )

    try:
        proc = subprocess.run(
            [ffmpeg_exe, "-hide_banner", "-i", str(path)],
            capture_output=True,
            text=True,
            timeout=min(30, settings.media_processing_timeout_seconds),
            check=False,
        )
        parsed = _parse_ffmpeg_probe(proc.stderr or "")
        tags = parsed["metadata_tags"]
        return MediaMetadata(
            media_type="video",
            mime_type=mime_type,
            file_size_bytes=file_size,
            sha256_hash=sha256,
            width=parsed["width"],
            height=parsed["height"],
            duration_seconds=parsed["duration_seconds"],
            frame_rate=parsed["frame_rate"],
            has_audio=parsed["has_audio"],
            exif_available=bool(tags),
            exif_summary=tags,
            metadata_note=None if parsed["duration_seconds"] is not None else "Container duration could not be determined.",
        )
    except Exception as exc:
        logger.warning("FFmpeg probe failed for %s: %s", path.name, exc)
        return MediaMetadata(
            media_type="video",
            mime_type=mime_type,
            file_size_bytes=file_size,
            sha256_hash=sha256,
            metadata_note=f"Video inspection failed: {exc}",
        )


def extract_video_frames(
    video_path: Path,
    output_dir: Path,
    duration_seconds: Optional[float] = None,
) -> Tuple[List[Dict[str, Any]], Optional[str]]:
    """Extract representative interval frames safely via restricted FFmpeg subprocess."""
    settings = get_settings()
    ffmpeg_exe = get_ffmpeg_exe()
    if not ffmpeg_exe:
        return [], "FFmpeg is not installed on this server; frame extraction skipped."

    output_dir.mkdir(parents=True, exist_ok=True)
    interval = max(1, settings.video_frame_interval_seconds)
    max_frames = max(1, settings.max_video_frames)

    if duration_seconds and duration_seconds > 0:
        computed_interval = max(interval, int(duration_seconds // max_frames) or 1)
    else:
        computed_interval = interval

    pattern = str(output_dir / "frame_%03d.jpg")
    cmd = [
        ffmpeg_exe,
        "-y",
        "-i",
        str(video_path),
        "-vf",
        f"fps=1/{computed_interval}",
        "-frames:v",
        str(max_frames),
        "-q:v",
        "4",
        pattern,
    ]
    try:
        proc = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=settings.media_processing_timeout_seconds,
            check=False,
        )
        if proc.returncode != 0:
            return [], "FFmpeg frame extraction failed."

        frames: List[Dict[str, Any]] = []
        for idx, img_path in enumerate(sorted(output_dir.glob("frame_*.jpg"))):
            ts = float(idx * computed_interval)
            frames.append(
                {
                    "frame_index": idx,
                    "timestamp_seconds": ts,
                    "timestamp_label": format_timestamp(ts),
                    "path": img_path,
                    "extraction_reason": "interval",
                }
            )
        return frames, None
    except subprocess.TimeoutExpired:
        return [], "FFmpeg frame extraction timed out."
    except Exception as exc:
        logger.warning("Frame extraction error: %s", exc)
        return [], f"Frame extraction error: {exc}"


def extract_audio_track(
    video_path: Path,
    output_audio_path: Path,
) -> Tuple[Optional[Path], Optional[str]]:
    """Extract mono 16kHz WAV audio track from video safely via FFmpeg."""
    settings = get_settings()
    ffmpeg_exe = get_ffmpeg_exe()
    if not ffmpeg_exe:
        return None, "FFmpeg is not installed; audio extraction skipped."

    cmd = [
        ffmpeg_exe,
        "-y",
        "-i",
        str(video_path),
        "-vn",
        "-ac",
        "1",
        "-ar",
        "16000",
        str(output_audio_path),
    ]
    try:
        proc = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=settings.media_processing_timeout_seconds,
            check=False,
        )
        if proc.returncode != 0 or not output_audio_path.exists():
            return None, "No extractable audio track found."
        return output_audio_path, None
    except Exception as exc:
        logger.warning("Audio extraction failed: %s", exc)
        return None, f"Audio extraction error: {exc}"
