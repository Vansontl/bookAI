from pathlib import Path
import importlib.util
import pytest

P = Path(__file__).resolve().parents[2] / "blender/pipeline/cinematic_timing.py"
spec = importlib.util.spec_from_file_location("cinematic_timing", P)
t = importlib.util.module_from_spec(spec)
spec.loader.exec_module(t)

def test_nine_stage_native_frame_mapping(tmp_path):
    vtt = tmp_path / "test.vtt"
    vtt.write_text("WEBVTT\n\n" + "\n\n".join(f"00:00:{i:02}.000 --> 00:00:{i+1:02}.000\nStage {i}" for i in range(9)))
    ends = t.read_stage_ends(vtt)
    assert ends == list(range(24,217,24))
    assert t.remap_base_frame(1,ends) == 1
    assert t.remap_base_frame(20,ends) == 24
    assert t.remap_base_frame(21,ends) == 25
    assert t.remap_base_frame(180,ends) == 216
    assert all(a <= b for a,b in zip([t.remap_base_frame(i,ends) for i in range(1,180)],[t.remap_base_frame(i,ends) for i in range(2,181)]))

def test_invalid_stage_count(tmp_path):
    p = tmp_path/"bad.vtt"
    p.write_text("WEBVTT\n\n00:00:00.000 --> 00:00:03.000\nOne stage")
    with pytest.raises(ValueError):
        t.read_stage_ends(p)
