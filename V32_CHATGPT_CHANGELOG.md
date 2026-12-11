# V3.2 – Smart Learning Reliability (ChatGPT)
Base: b9b0545cd5b2753e4af8c7604b4dcad0ead73763. This branch is an independent source-code upgrade, not a production release.

## Implemented
- Short-lived, file-bound HMAC audio tickets with user revocation and current book access check; no full login token needed in the TTS URL. Direct unsigned TTS requests denied. Edge-TTS fallback uses the same protected endpoint.
- Stream cancellation limited to owner; stream generation carries book scope. Scoped shared-cache creation, global-admin-only cross-owner deletion, current book ACL checked for cached avatar video, including when stored scope says public.
- Lesson segment render cannot target a segment from another lesson.
- Unknown simulation slugs no longer silently resolve to unrelated foundation scenes; prefer provided GLB for unknown plugins, clear clips on change, and remount GLB error boundary. Page-level error recovery.
- Private no-store for API/media, no-referrer response policy; API health version 3.2.
- Regression tests for audio grants and stream ownership; existing TTS test updated.

## Evidence and limitations
Source review and patch-anchor validation only at this commit. Full Python/Node/browser tests, local GPU rendering and subjective Lipsync review NOT RUN by ChatGPT. Run pytest and npm build in the existing V3.1 installation before merging. 38 preview-only Blender groups remain, and physical/technical expert review is pending. Signed audio URL is a time-limited bearer capability; avoid logging query parameters. No user content, secrets or new video assets added. Existing query JWTs on non-TTS routes remain a production hardening item. No production deployment or merge performed.

## Playback reliability follow-up
Abort stale frontend requests, resolve stopped playback promises, await prerender completion, initialize reading cues before playback, prevent auto-turn after interruption and avoid unrelated simulation selection in Smart Classroom. Unknown 2D diagrams show an explicit unavailable state. Correct README setup commands. Full browser verification remains pending.

## Isolated test evidence
ChatGPT executed two Python regression tests against copied source of `audio_tickets.py` and the session create/cancel functions from `streaming_manager.py`: **2 passed in 0.06 s**. This does not validate integrated API or browser behavior. Added guard for cancelled Avatar Studio requests, media error completion and hidden avatar fallback; completion progress is written after successful narration, not before it.
