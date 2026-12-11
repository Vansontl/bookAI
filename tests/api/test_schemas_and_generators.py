"""Validate JSON Schemas and all 45 Blender scene specs & parametric generators without launching full UI."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import jsonschema

ROOT_DIR = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT_DIR))

from blender.scene_templates.foundation_scenes import build_foundation_scenes


def test_scene_specs_and_storyboards_validate_against_schema():
    scenes = build_foundation_scenes()
    assert len(scenes) == 45
    assert len({s["spec"]["scene_id"] for s in scenes}) == 45
    assert len({s["simulation_slug"] for s in scenes}) == 45
    scene_schema = json.loads((ROOT_DIR / "packages" / "schemas" / "scene_spec.schema.json").read_text(encoding="utf-8"))
    sb_schema = json.loads((ROOT_DIR / "packages" / "schemas" / "storyboard.schema.json").read_text(encoding="utf-8"))
    for item in scenes:
        jsonschema.validate(instance=item["spec"], schema=scene_schema)
        if item.get("storyboard"):
            jsonschema.validate(instance=item["storyboard"], schema=sb_schema)


def test_smartbook_manifest_schema_valid():
    manifest_schema = json.loads((ROOT_DIR / "packages" / "schemas" / "smartbook_manifest.schema.json").read_text(encoding="utf-8"))
    assert "properties" in manifest_schema
    assert "package_format_version" in manifest_schema["required"]
