from __future__ import annotations

import ipaddress
import logging
import socket
from typing import Any, Dict, Optional
from urllib.parse import urlparse

import httpx
import trafilatura
from bs4 import BeautifulSoup

from app.core.config import get_settings

logger = logging.getLogger(__name__)


def is_safe_public_url(url: str) -> bool:
    """Block non-HTTP(S) schemes and private/loopback/reserved IPs to prevent SSRF."""
    try:
        parsed = urlparse(url)
        if parsed.scheme not in ("http", "https"):
            return False
        hostname = parsed.hostname
        if not hostname:
            return False
        lower_host = hostname.lower()
        if lower_host in ("localhost", "127.0.0.1", "0.0.0.0", "::1"):
            return False

        addr_infos = socket.getaddrinfo(hostname, None)
        for info in addr_infos:
            ip_str = info[4][0]
            ip = ipaddress.ip_address(ip_str)
            if (
                ip.is_private
                or ip.is_loopback
                or ip.is_link_local
                or ip.is_multicast
                or ip.is_reserved
                or ip.is_unspecified
            ):
                return False
        return True
    except Exception:
        return False


class ArticleService:
    """Safe, SSRF-guarded article fetcher using Trafilatura with BeautifulSoup fallback."""

    def __init__(self) -> None:
        self.settings = get_settings()

    def fetch_article(self, url: str, fallback_snippet: str = "") -> Dict[str, Any]:
        """Fetch article text from a public HTTP/HTTPS URL.

        Never executes scripts, never bypasses paywalls/auth, enforces timeouts and size cap.
        """
        if not is_safe_public_url(url):
            return {
                "text": fallback_snippet,
                "title": None,
                "publication_date": None,
                "extraction_limited": True,
                "note": "URL blocked by safety policy (non-public or invalid address).",
            }

        headers = {
            "User-Agent": (
                "ANVESHAK-AI/1.0 (+Fact-Checking Research Bot; respects access limits)"
            ),
            "Accept": "text/html,application/xhtml+xml",
        }

        try:
            with httpx.Client(
                timeout=self.settings.article_fetch_timeout_seconds,
                follow_redirects=True,
                max_redirects=3,
                headers=headers,
            ) as client:
                with client.stream("GET", url) as resp:
                    if resp.status_code >= 400:
                        return {
                            "text": fallback_snippet,
                            "title": None,
                            "publication_date": None,
                            "extraction_limited": True,
                            "note": f"HTTP {resp.status_code} (inaccessible or restricted).",
                        }
                    content_type = resp.headers.get("content-type", "").lower()
                    if "html" not in content_type and "text" not in content_type:
                        return {
                            "text": fallback_snippet,
                            "title": None,
                            "publication_date": None,
                            "extraction_limited": True,
                            "note": f"Unsupported content type: {content_type}",
                        }

                    chunks = []
                    total = 0
                    for chunk in resp.iter_bytes():
                        total += len(chunk)
                        if total > self.settings.max_article_bytes:
                            break
                        chunks.append(chunk)
                    raw_html = b"".join(chunks).decode("utf-8", errors="replace")

            # Primary extraction with Trafilatura
            extracted_text: Optional[str] = None
            pub_date: Optional[str] = None
            title: Optional[str] = None

            try:
                downloaded_meta = trafilatura.extract_metadata(raw_html)
                if downloaded_meta:
                    title = downloaded_meta.title
                    pub_date = downloaded_meta.date
                extracted_text = trafilatura.extract(
                    raw_html,
                    include_comments=False,
                    include_tables=False,
                    favor_recall=False,
                )
            except Exception as exc:
                logger.debug("Trafilatura extraction error for %s: %s", url, exc)

            # Fallback to BeautifulSoup text extraction
            if not extracted_text:
                soup = BeautifulSoup(raw_html, "html.parser")
                if not title and soup.title and soup.title.string:
                    title = soup.title.string.strip()
                for tag in soup(["script", "style", "noscript", "nav", "footer", "header"]):
                    tag.decompose()
                body_text = " ".join(soup.get_text(separator=" ").split())
                extracted_text = body_text[:3500] if body_text else None

            if not extracted_text or len(extracted_text.strip()) < 80:
                return {
                    "text": fallback_snippet,
                    "title": title,
                    "publication_date": pub_date,
                    "extraction_limited": True,
                    "note": "Article content was too short or inaccessible; using search snippet.",
                }

            return {
                "text": extracted_text.strip()[:3500],
                "title": title,
                "publication_date": pub_date,
                "extraction_limited": False,
                "note": None,
            }

        except Exception as exc:
            logger.debug("Article fetch failed for %s: %s", url, exc)
            return {
                "text": fallback_snippet,
                "title": None,
                "publication_date": None,
                "extraction_limited": True,
                "note": "Article could not be retrieved; using search snippet.",
            }


article_service = ArticleService()
