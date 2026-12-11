"""No GPU, TTS model or textbook required for capability and owner checks."""
from services.api.app.audio_tickets import issue_audio_ticket, verify_audio_ticket, TTL_SECONDS
from services.avatar_runtime.streaming_manager import create_stream_session, cancel_stream_session

def test_ticket_file_scope_expiry_and_tampering():
    name = "a" * 24 + ".wav"
    ticket = issue_audio_ticket("test-secret", name, "student-a", "book-a", now=100)
    grant = verify_audio_ticket("test-secret", name, ticket, now=101)
    assert grant and grant["u"] == "student-a" and grant["b"] == "book-a"
    assert verify_audio_ticket("test-secret", name, ticket, now=100+TTL_SECONDS) is None
    assert verify_audio_ticket("other-secret", name, ticket, now=101) is None
    assert verify_audio_ticket("test-secret", "b"*24+".wav", ticket, now=101) is None
    assert verify_audio_ticket("test-secret", name, ticket+"!", now=101) is None
    assert verify_audio_ticket("test-secret", "../a.wav", ticket, now=101) is None

def test_only_owner_can_cancel_stream():
    session = create_stream_session("student-a")
    assert not cancel_stream_session(session.session_id, owner_user_id="student-b")
    assert not session.cancelled
    assert cancel_stream_session(session.session_id, owner_user_id="student-a")
    assert session.cancelled
