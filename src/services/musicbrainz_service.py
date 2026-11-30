"""
MusicBrainz API Integration Service for MVidarr 0.9.7
Provides authoritative music metadata from the MusicBrainz database.
"""

import json
import re
import time
from datetime import datetime
from typing import Dict, List, Optional, Tuple
from urllib.parse import quote_plus

import requests

from src.utils.logger import get_logger

logger = get_logger("mvidarr.services.musicbrainz")


class MusicBrainzService:
    """Service for MusicBrainz API integration and metadata enrichment"""

    def __init__(self):
        self.base_url = "https://musicbrainz.org/ws/2"
        self.user_agent = "MVidarr/0.9.7 (https://github.com/prefect421/mvidarr)"
        self.rate_limit_delay = 1.0  # MusicBrainz rate limit: 1 request per second
        self.last_request_time = 0

        # Load settings
        self._settings_loaded = False
        self._enabled = None

    def _load_settings(self):
        """Load MusicBrainz settings from database"""
        if self._settings_loaded:
            return

        # TEMPORARY FIX: Force MusicBrainz to be enabled
        # MusicBrainz doesn't require API keys and should always work
        self._enabled = True
        self._settings_loaded = True
        logger.info("MusicBrainz forced to enabled (no API key required)")

        # Original code for reference (commented out to force enable)
        # try:
        #     setting_value = settings.get("musicbrainz_enabled", "true")
        #     logger.debug(f"Raw musicbrainz_enabled setting value: '{setting_value}' (type: {type(setting_value)})")
        #     self._enabled = (setting_value.lower() == "true")
        #     self._settings_loaded = True
        #     logger.info(f"MusicBrainz settings loaded - enabled: {self._enabled}")
        # except Exception as e:
        #     logger.warning(f"Failed to load MusicBrainz settings: {e}")
        #     logger.info("Defaulting MusicBrainz to enabled (no API key required)")
        #     self._enabled = True  # Default to enabled since no auth required
        #     self._settings_loaded = True

    @property
    def enabled(self):
        """Check if MusicBrainz integration is enabled"""
        self._load_settings()
        return self._enabled

    @enabled.setter
    def enabled(self, value: bool):
        """Set the enabled state for MusicBrainz integration"""
        self._enabled = value
        self._settings_loaded = True

    def _safe_get_annotation(self, data: Dict) -> str:
        """Safely extract annotation text from API response"""
        annotation = data.get("annotation", "")
        if isinstance(annotation, str):
            return annotation
        elif isinstance(annotation, dict):
            return annotation.get("text", "")
        else:
            return ""

    def _respect_rate_limit(self):
        """Ensure we respect MusicBrainz rate limiting (1 request per second)"""
        current_time = time.time()
        time_since_last_request = current_time - self.last_request_time

        if time_since_last_request < self.rate_limit_delay:
            sleep_time = self.rate_limit_delay - time_since_last_request
            logger.debug(f"Rate limiting: sleeping for {sleep_time:.2f} seconds")
            time.sleep(sleep_time)

        self.last_request_time = time.time()

    # Count of failed requests (network errors, timeouts, bad JSON). Lets a caller
    # tell "MusicBrainz has no match" from "MusicBrainz could not be reached".
    request_errors = 0

    def _make_request(self, endpoint: str, params: Dict = None) -> Optional[Dict]:
        """Make rate-limited request to MusicBrainz API"""
        if not self.enabled:
            logger.warning("MusicBrainz integration is disabled - returning None")
            return None

        self._respect_rate_limit()

        if params is None:
            params = {}

        # Always request JSON format
        params["fmt"] = "json"

        headers = {"User-Agent": self.user_agent, "Accept": "application/json"}

        url = f"{self.base_url}/{endpoint}"

        try:
            logger.debug(f"Making MusicBrainz request to: {url} with params: {params}")
            # Disable SSL verification for MusicBrainz due to certificate issues
            # TODO: Investigate if MusicBrainz certificate issues are resolved and re-enable verify=True
            # nosec B501 - SSL verification disabled due to known MusicBrainz API certificate issues
            import urllib3

            urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
            response = requests.get(
                url,
                params=params,
                headers=headers,
                timeout=30,
                verify=False,  # nosec B501
            )
            response.raise_for_status()

            return response.json()

        except requests.RequestException as e:
            self.request_errors += 1
            logger.error(f"MusicBrainz API request failed: {e}")
            return None
        except json.JSONDecodeError as e:
            self.request_errors += 1
            logger.error(f"Failed to parse MusicBrainz response: {e}")
            return None

    def search_artist(self, artist_name: str) -> List[Dict]:
        """Search for artists by name in MusicBrainz database"""
        if not artist_name:
            return []

        # Clean and prepare search query
        query = quote_plus(artist_name.strip())

        params = {"query": f'artist:"{artist_name}"', "limit": 10, "offset": 0}

        data = self._make_request("artist", params)
        if not data:
            return []

        artists = []
        for artist in data.get("artists", []):
            # Calculate confidence based on name similarity
            confidence = self._calculate_name_similarity(
                artist_name, artist.get("name", "")
            )

            artist_info = {
                "mbid": artist.get("id"),
                "name": artist.get("name"),
                "sort_name": artist.get("sort-name"),
                "type": artist.get("type"),
                "country": artist.get("country"),
                "area": (
                    artist.get("area", {}).get("name") if artist.get("area") else None
                ),
                "begin_area": (
                    artist.get("begin-area", {}).get("name")
                    if artist.get("begin-area")
                    else None
                ),
                "life_span": artist.get("life-span", {}),
                "aliases": [alias.get("name") for alias in artist.get("aliases", [])],
                "tags": [tag.get("name") for tag in artist.get("tags", [])],
                "genres": [genre.get("name") for genre in artist.get("genres", [])],
                "confidence": confidence,
                "disambiguation": artist.get("disambiguation", ""),
            }
            artists.append(artist_info)

        # Sort by confidence score
        artists.sort(key=lambda x: x["confidence"], reverse=True)

        logger.info(f"Found {len(artists)} MusicBrainz artists for '{artist_name}'")
        return artists

    def get_artist_by_mbid(self, mbid: str) -> Optional[Dict]:
        """Get detailed artist information by MusicBrainz ID"""
        if not mbid:
            return None

        params = {
            "inc": "genres+tags+aliases+annotation+area-rels+artist-rels+label-rels+place-rels+recording-rels+release-rels+release-group-rels+series-rels+url-rels+work-rels"
        }

        data = self._make_request(f"artist/{mbid}", params)
        if not data:
            return None

        # Process relationships for additional metadata
        urls = {}
        labels = []
        relations_data = data.get("relations", [])
        if relations_data:
            for relation in relations_data:
                try:
                    rel_type = relation.get("type")

                    # Extract URL relationships
                    if rel_type in [
                        "official homepage",
                        "social network",
                        "streaming music",
                        "purchase for download",
                    ]:
                        url_info = relation.get("url")
                        if url_info and isinstance(url_info, dict):
                            url = url_info.get("resource", "")
                            if url:
                                if "spotify.com" in url:
                                    urls["spotify"] = url
                                elif "last.fm" in url or "lastfm" in url:
                                    urls["lastfm"] = url
                                elif "youtube.com" in url or "youtu.be" in url:
                                    urls["youtube"] = url
                                elif "twitter.com" in url or "x.com" in url:
                                    urls["twitter"] = url
                                elif "facebook.com" in url:
                                    urls["facebook"] = url
                                elif "instagram.com" in url:
                                    urls["instagram"] = url
                                elif (
                                    "music.apple.com" in url
                                    or "itunes.apple.com" in url
                                ):
                                    urls["apple_music"] = url
                                elif rel_type == "official homepage":
                                    urls["homepage"] = url

                    # Extract label relationships
                    elif relation.get("target-type") == "label":
                        label_info = relation.get("label")
                        if label_info and isinstance(label_info, dict):
                            label_name = label_info.get("name")
                            if label_name and label_name not in labels:
                                labels.append(label_name)

                except Exception as e:
                    # Skip problematic relations
                    continue

        artist_info = {
            "mbid": data.get("id"),
            "name": data.get("name"),
            "sort_name": data.get("sort-name"),
            "type": data.get("type"),
            "country": data.get("country"),
            "area": data.get("area", {}).get("name") if data.get("area") else None,
            "begin_area": (
                data.get("begin-area", {}).get("name")
                if data.get("begin-area")
                else None
            ),
            "life_span": data.get("life-span", {}),
            "aliases": [alias.get("name") for alias in data.get("aliases", [])],
            "tags": [tag.get("name") for tag in data.get("tags", [])],
            "genres": [genre.get("name") for genre in data.get("genres", [])],
            "labels": labels,  # Add extracted labels
            "disambiguation": data.get("disambiguation", ""),
            "annotation": self._safe_get_annotation(data),
            "external_urls": urls,
            "relations": data.get("relations", []),
        }

        logger.info(f"Retrieved MusicBrainz artist details for MBID: {mbid}")
        return artist_info

    def get_artist_releases(self, mbid: str, limit: int = 50) -> List[Dict]:
        """Get artist's releases from MusicBrainz"""
        if not mbid:
            return []

        params = {"artist": mbid, "limit": limit, "inc": "release-groups+media"}

        data = self._make_request("release", params)
        if not data:
            return []

        releases = []
        for release in data.get("releases", []):
            release_info = {
                "mbid": release.get("id"),
                "title": release.get("title"),
                "date": release.get("date"),
                "country": release.get("country"),
                "status": release.get("status"),
                "packaging": release.get("packaging"),
                "media": release.get("media", []),
                "release_group": release.get("release-group", {}),
            }
            releases.append(release_info)

        logger.info(f"Retrieved {len(releases)} releases for MBID: {mbid}")
        return releases

    def get_artist_metadata_for_enrichment(
        self, artist_name: str, mbid: str = None
    ) -> Optional[Dict]:
        """Get artist metadata formatted for the enrichment system"""
        if mbid:
            # Use existing MBID for direct lookup
            artist_data = self.get_artist_by_mbid(mbid)
        else:
            # Search for artist and use best match
            search_results = self.search_artist(artist_name)
            if not search_results:
                logger.warning(
                    f"No MusicBrainz results found for artist: {artist_name}"
                )
                return None

            # Use the highest confidence result
            best_match = search_results[0]
            if best_match.get("confidence", 0) < 0.7:
                logger.warning(
                    f"Low confidence MusicBrainz match for {artist_name}: {best_match.get('confidence', 0)}"
                )
                return None

            artist_data = self.get_artist_by_mbid(best_match.get("mbid"))

        if not artist_data:
            return None

        # Format for enrichment system
        metadata = {
            "name": artist_data.get("name"),
            "source": "musicbrainz",
            "confidence": 0.95,  # MusicBrainz is highly authoritative
            # Core metadata
            "genres": artist_data.get("genres", [])
            + artist_data.get("tags", [])[:5],  # Use tags as additional genres
            "labels": artist_data.get("labels", []),  # Add record labels
            "mbid": artist_data.get("mbid"),
            # Rich metadata
            "country": artist_data.get("country"),
            "area": artist_data.get("area"),
            "disambiguation": artist_data.get("disambiguation"),
            "type": artist_data.get("type"),
            "aliases": artist_data.get("aliases", []),
            "life_span": artist_data.get("life_span", {}),
            # External links
            "external_urls": artist_data.get("external_urls", {}),
            # Source-specific data
            "raw_data": artist_data,
            "last_updated": datetime.now(),
        }

        # Extract formed year from life span if available
        life_span = artist_data.get("life_span", {})
        if life_span.get("begin"):
            try:
                formed_year = int(life_span["begin"].split("-")[0])
                metadata["formed_year"] = formed_year
            except (ValueError, AttributeError):
                pass

        logger.info(
            f"Successfully enriched artist metadata from MusicBrainz: {metadata['name']}"
        )
        return metadata

    def _calculate_name_similarity(self, name1: str, name2: str) -> float:
        """Calculate similarity between two artist names"""
        if not name1 or not name2:
            return 0.0

        name1_clean = name1.lower().strip()
        name2_clean = name2.lower().strip()

        # Exact match
        if name1_clean == name2_clean:
            return 1.0

        # Simple substring matching for now
        # This could be enhanced with more sophisticated algorithms like Levenshtein distance
        if name1_clean in name2_clean or name2_clean in name1_clean:
            return 0.8

        # Check for common word overlap
        words1 = set(name1_clean.split())
        words2 = set(name2_clean.split())

        if words1 and words2:
            overlap = len(words1.intersection(words2))
            union = len(words1.union(words2))
            jaccard_similarity = overlap / union if union > 0 else 0
            return jaccard_similarity

        return 0.0

    def search_recording(
        self, track_name: str, artist_name: str, limit: int = 5
    ) -> List[Dict]:
        """
        Search for recordings (songs) by track name and artist name.

        Returns list of recordings with release dates.

        Args:
            track_name: Name of the track/song
            artist_name: Name of the artist
            limit: Maximum number of results to return

        Returns:
            List of recording dictionaries with metadata including first-release-date
        """
        if not self.enabled:
            logger.debug("MusicBrainz is disabled, skipping recording search")
            return []

        try:
            # Build search query - search for recording with artist name
            query = f'recording:"{track_name}" AND artist:"{artist_name}"'

            params = {
                "query": query,
                "limit": limit,
                "inc": "artist-credits+releases",  # Include release information
            }

            logger.debug(f"Searching MusicBrainz recordings: {query}")
            data = self._make_request("recording", params)

            if not data or "recordings" not in data:
                logger.debug(f"No recordings found for: {track_name} by {artist_name}")
                return []

            recordings = data["recordings"]
            results = []

            for recording in recordings:
                result = {
                    "id": recording.get("id"),
                    "title": recording.get("title"),
                    "disambiguation": recording.get("disambiguation") or "",
                    "score": recording.get("score", 0),
                    "first_release_date": recording.get("first-release-date"),
                    "artist_credits": [],
                    "releases": [],
                }

                # Extract artist credits
                if "artist-credit" in recording:
                    for credit in recording["artist-credit"]:
                        if isinstance(credit, dict) and "artist" in credit:
                            result["artist_credits"].append(
                                {
                                    "name": credit["artist"].get("name"),
                                    "id": credit["artist"].get("id"),
                                }
                            )

                # Extract release information
                if "releases" in recording:
                    for release in recording["releases"][
                        :3
                    ]:  # Limit to first 3 releases
                        result["releases"].append(
                            {
                                "id": release.get("id"),
                                "title": release.get("title"),
                                "date": release.get("date"),
                                "status": release.get("status"),
                            }
                        )

                results.append(result)
                logger.debug(
                    f"Found recording: {result['title']} - "
                    f"First release: {result.get('first_release_date', 'Unknown')}"
                )

            return results

        except Exception as e:
            logger.error(f"Error searching MusicBrainz recordings: {e}")
            return []

    def find_official_video(self, artist_name: str, track_name: str) -> Optional[Dict]:
        """
        Find the official music video URL for a track, using MusicBrainz's
        curated `music video` and `free streaming` (video attribute)
        recording relationships.

        Returns None if MusicBrainz is disabled, the recording can't be
        found, or no video relationship exists for it -- callers should
        fall back to heuristic YouTube search in that case.
        """
        if not self.enabled:
            logger.debug("MusicBrainz is disabled, skipping video lookup")
            return None

        query = f'recording:"{track_name}" AND artist:"{artist_name}"'
        params = {
            "query": query,
            "limit": 25,
            "inc": "url-rels+recording-rels",
        }

        data = self._make_request("recording", params)
        if not data or not data.get("recordings"):
            return None

        # MusicBrainz frequently returns many same-title/same-artist
        # candidates tied at the top relevance score (DJ-mix inclusions,
        # live versions, remasters) -- the actual video-carrying recording
        # is often not first. Recordings MusicBrainz itself flags as
        # `video: true` are the most reliable signal, so check those first;
        # a stable sort keeps MusicBrainz's own relevance order otherwise.
        candidates = sorted(
            data["recordings"], key=lambda r: r.get("video") is not True
        )

        for recording in candidates:
            video_url, relationship_type = self._extract_video_relationship(recording)

            # MusicBrainz's recording *search* endpoint never reliably
            # inlines `relations`, even with inc=url-rels requested --
            # confirmed live against the real API. A direct entity lookup
            # does return them. Recordings MusicBrainz itself flags
            # `video: true` are a strong enough signal to be worth that
            # extra request; anything else falls through without one, to
            # bound the cost of an artist/track with many candidates.
            if video_url is None and recording.get("video") is True:
                full_recording = self._make_request(
                    f"recording/{recording.get('id')}", {"inc": "url-rels"}
                )
                if full_recording:
                    video_url, relationship_type = self._extract_video_relationship(
                        full_recording
                    )

            if video_url is not None:
                return {
                    "video_url": video_url,
                    "recording_id": recording.get("id"),
                    "recording_title": recording.get("title"),
                    "relationship_type": relationship_type,
                    "score": recording.get("score", 0),
                }

        return None

    def _extract_video_relationship(
        self, recording: Dict
    ) -> Tuple[Optional[str], Optional[str]]:
        """Walk a recording's relations for a music-video URL. Returns (url, type)."""
        for relation in recording.get("relations", []):
            rel_type = relation.get("type")

            if rel_type == "free streaming" and "video" in relation.get(
                "attributes", []
            ):
                url = relation.get("url", {}).get("resource")
                if url:
                    return url, "free streaming"

            if rel_type == "music video" and relation.get("target-type") == "recording":
                video_recording = relation.get("recording", {})
                video_recording_id = video_recording.get("id")
                if video_recording_id:
                    video_data = self._make_request(
                        f"recording/{video_recording_id}", {"inc": "url-rels"}
                    )
                    if video_data:
                        for video_relation in video_data.get("relations", []):
                            if video_relation.get(
                                "type"
                            ) == "free streaming" and "video" in video_relation.get(
                                "attributes", []
                            ):
                                url = video_relation.get("url", {}).get("resource")
                                if url:
                                    return url, "music video"

        return None, None

    # Words that mark a recording as a variant of the original (#646). A variant
    # is skipped unless the searched title carries exactly the same variant words.
    _VARIANT_WORDS = (
        "live",
        "remaster",
        "remastered",
        "remix",
        "acoustic",
        "demo",
        "instrumental",
        "karaoke",
        "cover",
        "version",
        "edit",
        "mix",
        "unplugged",
        "session",
        "mono",
        "stereo",
        "reprise",
        "rehearsal",
        "commentary",
    )

    @staticmethod
    def _normalize_title(title: str) -> str:
        """Casefold, drop bracketed parts and 'feat.' tails, strip punctuation."""
        text = (title or "").casefold()
        text = re.sub(r"[\(\[][^)\]]*[\)\]]", " ", text)
        text = re.sub(r"\b(feat|ft|featuring)\b\.?.*$", " ", text)
        text = re.sub(r"[^\w\s]", " ", text)
        return " ".join(text.split())

    @classmethod
    def _variant_words(cls, text: str) -> set:
        words = set(re.findall(r"[a-z]+", (text or "").casefold()))
        return words.intersection(cls._VARIANT_WORDS)

    @staticmethod
    def _candidate_date(recording: Dict) -> Optional[str]:
        """Earliest known date for one candidate, or None."""
        dates = []
        if recording.get("first_release_date"):
            dates.append(recording["first_release_date"])
        dates.extend(r["date"] for r in recording.get("releases", []) if r.get("date"))
        dates = [d for d in dates if re.match(r"^(19|20)\d{2}(-\d{2}){0,2}$", d)]
        return min(dates) if dates else None

    def get_recording_release_date(
        self, track_name: str, artist_name: str
    ) -> Optional[str]:
        """
        Get the original release date for a recording.

        MusicBrainz's top search hit is often a later compilation, live or
        remastered recording, so the single best hit is not trusted (#646).
        Instead several candidates are fetched, variants (live, remaster, remix,
        ...) and candidates whose title or artist do not match are discarded,
        and the earliest date among the remaining candidates is returned.

        Args:
            track_name: Name of the track/song
            artist_name: Name of the artist

        Returns:
            Release date string (YYYY-MM-DD, YYYY-MM or YYYY), or None when no
            candidate matches confidently -- callers should leave the year empty
            rather than guess.
        """
        recordings = self.search_recording(track_name, artist_name, limit=15)
        if not recordings:
            return None

        wanted_title = self._normalize_title(track_name)
        wanted_artist = self._normalize_title(artist_name)
        wanted_variants = self._variant_words(track_name)
        if not wanted_title or not wanted_artist:
            return None

        dated = []
        for rec in recordings:
            if self._normalize_title(rec.get("title")) != wanted_title:
                continue
            variants = self._variant_words(
                f"{rec.get('title') or ''} {rec.get('disambiguation') or ''}"
            )
            if variants != wanted_variants:
                continue
            artists = [
                self._normalize_title(c.get("name"))
                for c in rec.get("artist_credits", [])
            ]
            if not any(
                a and (a == wanted_artist or a in wanted_artist or wanted_artist in a)
                for a in artists
            ):
                continue
            date = self._candidate_date(rec)
            if date:
                dated.append(date)

        if not dated:
            logger.debug(
                f"No confident MusicBrainz match for '{track_name}' by '{artist_name}'"
            )
            return None

        earliest = min(dated)
        logger.info(
            f"Found MusicBrainz release date for '{track_name}' by '{artist_name}': {earliest}"
        )
        return earliest

    def test_connection(self) -> bool:
        """Test MusicBrainz API connectivity"""
        try:
            # Simple test query
            data = self._make_request(
                "artist/5b11f4ce-a62d-471e-81fc-a69a8278c7da"
            )  # The Beatles MBID
            return data is not None and "id" in data
        except Exception as e:
            logger.error(f"MusicBrainz connection test failed: {e}")
            return False


# Create global instance
musicbrainz_service = MusicBrainzService()
