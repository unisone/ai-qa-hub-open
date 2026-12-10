"""Readiness policy and evidence record for the standalone preview."""

from dataclasses import dataclass
from pathlib import Path

from .evidence import Track, read_track

RECORD_SCHEMA = "ai-qa-hub.readiness.v1"
PROFILES = {
    "hybrid": ("conventional", "ai-agent"),
    "conventional-only": ("conventional",),
    "agent-only": ("ai-agent",),
}
TRACK_NAMES = ("conventional", "ai-agent")
EXIT_CODES = {"proceed": 0, "hold": 1, "insufficient_evidence": 3}


@dataclass(frozen=True)
class Assessment:
    subject: str
    profile: str
    recommendation: str
    reason: str
    tracks: dict[str, Track]

    def to_record(self) -> dict[str, object]:
        return {
            "schema": RECORD_SCHEMA,
            "subject": self.subject,
            "profile": self.profile,
            "recommendation": self.recommendation,
            "reason": self.reason,
            "tracks": {name: track.to_record() for name, track in self.tracks.items()},
        }


def apply_policy(required_states: tuple[str, ...]) -> tuple[str, str]:
    if not required_states or any(state not in {"passed", "failed"} for state in required_states):
        return "insufficient_evidence", "required_track_unresolved"
    if "failed" in required_states:
        return "hold", "required_track_failed"
    return "proceed", "required_tracks_passed"


def assess(
    subject: str, profile: str, junit: Path | None, agent_eval: Path | None
) -> Assessment:
    required = PROFILES[profile]
    paths = {"conventional": junit, "ai-agent": agent_eval}
    tracks = {
        name: read_track(name, paths[name], subject) if name in required else Track("not_applicable")
        for name in TRACK_NAMES
    }
    outcome, reason = apply_policy(tuple(tracks[name].state for name in required))
    return Assessment(subject, profile, outcome, reason, tracks)
