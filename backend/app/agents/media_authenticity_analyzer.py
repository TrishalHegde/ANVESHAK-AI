from __future__ import annotations

from pathlib import Path
from typing import List, Optional

from app.schemas.authenticity import MediaAuthenticityReport
from app.schemas.media import MediaMetadata
from app.services.forensic_service import forensic_service


def run_media_authenticity_analyzer(
    file_path: Path,
    media_info: MediaMetadata,
    frame_paths: Optional[List[Path]] = None,
) -> MediaAuthenticityReport:
    return forensic_service.assess_authenticity(file_path, media_info, frame_paths=frame_paths)
