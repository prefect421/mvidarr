#!/usr/bin/env python3
"""Re-check video years against MusicBrainz's original recording (#646).

Before v1.2.0 the enricher took MusicBrainz's single top search hit, which is
often a later compilation, live or remastered recording, so some videos carry
a year that is too late. This re-runs the (fixed) lookup for every video that
has a year and reports where MusicBrainz's original release is EARLIER.

Only ever lowers a year. A video whose lookup finds no confident match is left
alone, and a later MusicBrainz year never overwrites an existing one. The video's
``release_date`` is not touched.

Dry run by default. Nothing changes until you pass --apply. MusicBrainz allows
one request per second, so a large library takes a while.

    docker exec <container> python3 scripts/fix_musicbrainz_years.py
    docker exec <container> python3 scripts/fix_musicbrainz_years.py --apply

Back up the database first if the library matters to you.
"""

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.database.connection import get_db  # noqa: E402
from src.database.models import Video  # noqa: E402
from src.services.metadata_video_enricher import (  # noqa: E402
    clean_title_for_metadata_search,
)
from src.services.musicbrainz_service import musicbrainz_service  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument(
        "--apply", action="store_true", help="make the changes (default: dry run)"
    )
    args = parser.parse_args()

    changes = unchanged = unmatched = failed = 0
    with get_db() as session:
        videos = (
            session.query(Video)
            .filter(Video.year.isnot(None), Video.artist_id.isnot(None))
            .order_by(Video.id)
            .all()
        )
        print(f"Checking {len(videos)} videos with a year...")
        for video in videos:
            artist = video.artist.name if video.artist else None
            if not artist or not video.title:
                continue
            title = clean_title_for_metadata_search(video.title, artist)
            errors_before = musicbrainz_service.request_errors
            date = musicbrainz_service.get_recording_release_date(title, artist)
            if musicbrainz_service.request_errors > errors_before:
                # A timeout is not "no match": report it so the run can be repeated
                failed += 1
                print(f"- video {video.id}: {artist} - {video.title!r}: LOOKUP FAILED")
                continue
            if not date:
                unmatched += 1
                continue
            new_year = int(date.split("-")[0])
            if new_year < video.year:
                changes += 1
                print(
                    f"- video {video.id}: {artist} - {video.title!r}: "
                    f"{video.year} -> {new_year}"
                )
                if args.apply:
                    video.year = new_year
            else:
                unchanged += 1
        if args.apply:
            session.commit()

    mode = "APPLIED" if args.apply else "DRY RUN (no changes made)"
    print(
        f"\n== {mode} ==\nYears to lower: {changes}   Already consistent: "
        f"{unchanged}   No confident match (left alone): {unmatched}   "
        f"Lookup failed (network): {failed}"
    )
    if failed:
        print(
            "Some lookups failed, so this result is incomplete. "
            "Re-run when musicbrainz.org is responding."
        )
    if not args.apply and changes:
        print("Re-run with --apply to make these changes.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
