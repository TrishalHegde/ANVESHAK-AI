from __future__ import annotations

from pathlib import Path

from app.schemas.authenticity import ProvenanceReport
from app.schemas.media import MediaMetadata
from app.services.forensic_service import forensic_service


def run_provenance_analyzer(file_path: Path, media_info: MediaMetadata) -> ProvenanceReport:
    return forensic_service.inspect_c2pa(file_path, media_info)
