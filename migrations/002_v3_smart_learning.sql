-- TLU SmartBook Studio V3.0 Migration (PostgreSQL + RLS + SQLite compatible reference)
-- Preserves all V2 data cleanly, resolves missing user_mind_maps from 001, and adds 22 V3 tables.

ALTER TABLE books ADD COLUMN IF NOT EXISTS organization_id VARCHAR(64) REFERENCES organizations(id) ON DELETE SET NULL;
ALTER TABLE books ADD COLUMN IF NOT EXISTS academic_unit_id VARCHAR(64) REFERENCES academic_units(id) ON DELETE SET NULL;
ALTER TABLE books ADD COLUMN IF NOT EXISTS department_id VARCHAR(64) REFERENCES departments(id) ON DELETE SET NULL;
ALTER TABLE resources ADD COLUMN IF NOT EXISTS expert_verified BOOLEAN DEFAULT FALSE;
ALTER TABLE hotspots ADD COLUMN IF NOT EXISTS expert_verified BOOLEAN DEFAULT FALSE;
ALTER TABLE simulations ADD COLUMN IF NOT EXISTS expert_verified BOOLEAN DEFAULT FALSE;

CREATE TABLE IF NOT EXISTS user_mind_maps (
  id VARCHAR(64) PRIMARY KEY,
  user_id VARCHAR(64) NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  book_version_id VARCHAR(64) NOT NULL REFERENCES book_versions(id) ON DELETE CASCADE,
  chapter_number INT,
  title VARCHAR(255) NOT NULL,
  nodes_json JSONB DEFAULT '[]'::jsonb,
  edges_json JSONB DEFAULT '[]'::jsonb,
  updated_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS avatars (
  id VARCHAR(64) PRIMARY KEY,
  slug VARCHAR(128) UNIQUE NOT NULL,
  name VARCHAR(255) NOT NULL,
  role_title VARCHAR(255) DEFAULT 'Trợ giảng AI Sinh viên TLU',
  origin_type VARCHAR(64) DEFAULT 'google_flow_reused',
  source_project VARCHAR(255),
  identity_hash VARCHAR(128),
  preview_image_url VARCHAR(512),
  default_voice_id VARCHAR(64),
  is_default BOOLEAN DEFAULT FALSE,
  status VARCHAR(32) DEFAULT 'active',
  created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS avatar_versions (
  id VARCHAR(64) PRIMARY KEY,
  avatar_id VARCHAR(64) REFERENCES avatars(id) ON DELETE CASCADE,
  version_tag VARCHAR(64) NOT NULL,
  musetalk_avatar_id VARCHAR(128),
  resolution VARCHAR(32) DEFAULT '1280x720',
  fps INT DEFAULT 25,
  notes TEXT,
  is_active BOOLEAN DEFAULT TRUE,
  created_at TIMESTAMPTZ DEFAULT NOW(),
  UNIQUE(avatar_id, version_tag)
);

CREATE TABLE IF NOT EXISTS avatar_state_assets (
  id VARCHAR(64) PRIMARY KEY,
  avatar_version_id VARCHAR(64) REFERENCES avatar_versions(id) ON DELETE CASCADE,
  state_name VARCHAR(64) NOT NULL,
  video_url VARCHAR(512) NOT NULL,
  loop BOOLEAN DEFAULT TRUE,
  has_original_audio BOOLEAN DEFAULT FALSE,
  mute_original_audio BOOLEAN DEFAULT TRUE,
  duration_sec FLOAT DEFAULT 8.0,
  sha256 VARCHAR(128),
  metadata_json JSONB DEFAULT '{}'::jsonb,
  UNIQUE(avatar_version_id, state_name)
);

CREATE TABLE IF NOT EXISTS avatar_profiles (
  id VARCHAR(64) PRIMARY KEY,
  avatar_version_id VARCHAR(64) REFERENCES avatar_versions(id) ON DELETE CASCADE,
  name VARCHAR(128) NOT NULL,
  placement VARCHAR(32) DEFAULT 'sidebar',
  width_px INT DEFAULT 300,
  height_px INT DEFAULT 240,
  config_json JSONB DEFAULT '{}'::jsonb
);

CREATE TABLE IF NOT EXISTS avatar_preparation_cache (
  id VARCHAR(64) PRIMARY KEY,
  avatar_version_id VARCHAR(64) UNIQUE REFERENCES avatar_versions(id) ON DELETE CASCADE,
  runtime_avatar_id VARCHAR(128) NOT NULL,
  prepared BOOLEAN DEFAULT FALSE,
  cache_dir VARCHAR(512),
  landmarks_count INT DEFAULT 0,
  viseme_bank_ready BOOLEAN DEFAULT FALSE,
  metadata_json JSONB DEFAULT '{}'::jsonb,
  updated_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS voice_profiles (
  id VARCHAR(64) PRIMARY KEY,
  code VARCHAR(64) UNIQUE NOT NULL,
  provider VARCHAR(64) NOT NULL,
  language VARCHAR(16) DEFAULT 'vi-VN',
  gender VARCHAR(16) DEFAULT 'female',
  display_name VARCHAR(255) NOT NULL,
  model_path VARCHAR(512),
  sample_rate INT DEFAULT 24000,
  is_default BOOLEAN DEFAULT FALSE,
  is_offline_capable BOOLEAN DEFAULT TRUE
);

CREATE TABLE IF NOT EXISTS narration_scripts (
  id VARCHAR(64) PRIMARY KEY,
  book_id VARCHAR(64) REFERENCES books(id) ON DELETE CASCADE,
  book_version_id VARCHAR(64) REFERENCES book_versions(id) ON DELETE CASCADE,
  chapter_id VARCHAR(64) REFERENCES chapters(id) ON DELETE SET NULL,
  page_number INT,
  script_type VARCHAR(32) DEFAULT 'verbatim',
  source_hash VARCHAR(128),
  review_status VARCHAR(32) DEFAULT 'pending_review',
  created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS narration_segments (
  id VARCHAR(64) PRIMARY KEY,
  script_id VARCHAR(64) REFERENCES narration_scripts(id) ON DELETE CASCADE,
  segment_index INT NOT NULL,
  original_text TEXT NOT NULL,
  spoken_text TEXT NOT NULL,
  start_sec FLOAT DEFAULT 0.0,
  end_sec FLOAT DEFAULT 0.0,
  page_anchor VARCHAR(128),
  target_action_json JSONB DEFAULT '{}'::jsonb
);

CREATE TABLE IF NOT EXISTS avatar_render_jobs (
  id VARCHAR(64) PRIMARY KEY,
  avatar_version_id VARCHAR(64) REFERENCES avatar_versions(id) ON DELETE SET NULL,
  voice_profile_id VARCHAR(64) REFERENCES voice_profiles(id) ON DELETE SET NULL,
  mode VARCHAR(32) DEFAULT 'ondemand',
  status VARCHAR(32) DEFAULT 'queued',
  text_hash VARCHAR(128),
  input_text TEXT NOT NULL,
  priority INT DEFAULT 2,
  gpu_used BOOLEAN DEFAULT FALSE,
  progress_pct INT DEFAULT 0,
  output_url VARCHAR(512),
  error_message TEXT,
  requested_by VARCHAR(64) REFERENCES users(id) ON DELETE SET NULL,
  created_at TIMESTAMPTZ DEFAULT NOW(),
  finished_at TIMESTAMPTZ
);

CREATE TABLE IF NOT EXISTS avatar_render_outputs (
  id VARCHAR(64) PRIMARY KEY,
  job_id VARCHAR(64) REFERENCES avatar_render_jobs(id) ON DELETE CASCADE,
  media_type VARCHAR(32) DEFAULT 'mp4_h264_aac',
  file_url VARCHAR(512) NOT NULL,
  duration_sec FLOAT DEFAULT 0.0,
  fps FLOAT DEFAULT 25.0,
  av_offset_ms FLOAT,
  subtitle_vtt_url VARCHAR(512),
  file_size_bytes INT DEFAULT 0
);

CREATE TABLE IF NOT EXISTS avatar_media_cache (
  id VARCHAR(64) PRIMARY KEY,
  cache_key VARCHAR(128) UNIQUE NOT NULL,
  book_id VARCHAR(64),
  book_version_id VARCHAR(64),
  content_id VARCHAR(128),
  content_hash VARCHAR(128) NOT NULL,
  avatar_version_id VARCHAR(64) NOT NULL,
  voice_id VARCHAR(64) NOT NULL,
  speech_rate FLOAT DEFAULT 1.0,
  lipsync_engine VARCHAR(64) DEFAULT 'viseme_bank',
  render_profile VARCHAR(32) DEFAULT 'standard',
  language VARCHAR(16) DEFAULT 'vi',
  access_scope VARCHAR(32) DEFAULT 'authenticated',
  is_personal BOOLEAN DEFAULT FALSE,
  owner_user_id VARCHAR(64) REFERENCES users(id) ON DELETE CASCADE,
  video_url VARCHAR(512),
  audio_url VARCHAR(512),
  subtitle_vtt_url VARCHAR(512),
  alignment_json JSONB DEFAULT '{}'::jsonb,
  duration_sec FLOAT DEFAULT 0.0,
  size_bytes INT DEFAULT 0,
  last_accessed_at TIMESTAMPTZ DEFAULT NOW(),
  created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS smart_lessons (
  id VARCHAR(64) PRIMARY KEY,
  book_id VARCHAR(64) REFERENCES books(id) ON DELETE CASCADE,
  book_version_id VARCHAR(64) REFERENCES book_versions(id) ON DELETE SET NULL,
  chapter_id VARCHAR(64) REFERENCES chapters(id) ON DELETE SET NULL,
  section_id VARCHAR(64) REFERENCES sections(id) ON DELETE SET NULL,
  slug VARCHAR(128) UNIQUE NOT NULL,
  title VARCHAR(512) NOT NULL,
  lesson_mode VARCHAR(32) DEFAULT 'standard_10_20m',
  learning_objectives_json JSONB DEFAULT '[]'::jsonb,
  estimated_duration_sec INT DEFAULT 300,
  review_status VARCHAR(32) DEFAULT 'published',
  expert_verified BOOLEAN DEFAULT FALSE,
  created_by VARCHAR(64) REFERENCES users(id) ON DELETE SET NULL,
  approved_by VARCHAR(64) REFERENCES users(id) ON DELETE SET NULL,
  created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS lesson_versions (
  id VARCHAR(64) PRIMARY KEY,
  lesson_id VARCHAR(64) REFERENCES smart_lessons(id) ON DELETE CASCADE,
  version_number INT DEFAULT 1,
  changelog TEXT,
  is_published BOOLEAN DEFAULT TRUE,
  created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS lesson_segments (
  id VARCHAR(64) PRIMARY KEY,
  lesson_version_id VARCHAR(64) REFERENCES lesson_versions(id) ON DELETE CASCADE,
  segment_index INT NOT NULL,
  title VARCHAR(255) NOT NULL,
  start_sec FLOAT DEFAULT 0.0,
  end_sec FLOAT DEFAULT 30.0,
  narration_text TEXT NOT NULL,
  page_number INT,
  highlight_target_json JSONB DEFAULT '{}'::jsonb,
  image_ref VARCHAR(512),
  video_ref VARCHAR(512),
  simulation_slug VARCHAR(128),
  simulation_stage INT,
  camera_preset VARCHAR(64),
  avatar_state VARCHAR(32) DEFAULT 'explaining',
  avatar_video_url VARCHAR(512),
  question_prompt TEXT,
  pause_for_question BOOLEAN DEFAULT FALSE,
  source_ref VARCHAR(255)
);

CREATE TABLE IF NOT EXISTS lesson_timeline_events (
  id VARCHAR(64) PRIMARY KEY,
  lesson_version_id VARCHAR(64) REFERENCES lesson_versions(id) ON DELETE CASCADE,
  segment_id VARCHAR(64) REFERENCES lesson_segments(id) ON DELETE CASCADE,
  timestamp_sec FLOAT NOT NULL,
  event_type VARCHAR(64) NOT NULL,
  payload_json JSONB DEFAULT '{}'::jsonb
);

CREATE TABLE IF NOT EXISTS lecture_sessions (
  id VARCHAR(64) PRIMARY KEY,
  user_id VARCHAR(64) REFERENCES users(id) ON DELETE CASCADE,
  lesson_id VARCHAR(64) REFERENCES smart_lessons(id) ON DELETE CASCADE,
  current_segment_index INT DEFAULT 0,
  current_time_sec FLOAT DEFAULT 0.0,
  status VARCHAR(32) DEFAULT 'in_progress',
  updated_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS dialogue_sessions (
  id VARCHAR(64) PRIMARY KEY,
  user_id VARCHAR(64) REFERENCES users(id) ON DELETE CASCADE,
  book_id VARCHAR(64) REFERENCES books(id) ON DELETE SET NULL,
  avatar_version_id VARCHAR(64) REFERENCES avatar_versions(id) ON DELETE SET NULL,
  context_page INT,
  context_section VARCHAR(128),
  status VARCHAR(32) DEFAULT 'active',
  created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS dialogue_messages (
  id VARCHAR(64) PRIMARY KEY,
  session_id VARCHAR(64) REFERENCES dialogue_sessions(id) ON DELETE CASCADE,
  role VARCHAR(16) NOT NULL,
  content TEXT NOT NULL,
  sources_json JSONB DEFAULT '[]'::jsonb,
  avatar_state VARCHAR(32) DEFAULT 'speaking',
  media_cache_id VARCHAR(64),
  audio_url VARCHAR(512),
  latency_ms FLOAT,
  created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS media_sync_manifests (
  id VARCHAR(64) PRIMARY KEY,
  target_type VARCHAR(64) NOT NULL,
  target_id VARCHAR(128) NOT NULL,
  audio_clock_ms FLOAT DEFAULT 0.0,
  video_fps FLOAT DEFAULT 25.0,
  measured_av_offset_ms FLOAT,
  manifest_json JSONB DEFAULT '{}'::jsonb,
  created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS simulation_manifests (
  id VARCHAR(64) PRIMARY KEY,
  simulation_id VARCHAR(64) UNIQUE REFERENCES simulations(id) ON DELETE CASCADE,
  model_url VARCHAR(512),
  blender_blend_url VARCHAR(512),
  video_url VARCHAR(512),
  subtitle_vtt_url VARCHAR(512),
  quality_tier VARCHAR(32) DEFAULT 'preview',
  camera_presets_json JSONB DEFAULT '[]'::jsonb,
  section_planes_json JSONB DEFAULT '{}'::jsonb,
  labels_json JSONB DEFAULT '[]'::jsonb,
  timeline_json JSONB DEFAULT '[]'::jsonb,
  review_status VARCHAR(32) DEFAULT 'pending_review',
  audit_notes TEXT,
  updated_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS animation_clips (
  id VARCHAR(64) PRIMARY KEY,
  simulation_manifest_id VARCHAR(64) REFERENCES simulation_manifests(id) ON DELETE CASCADE,
  clip_name VARCHAR(128) NOT NULL,
  stage_index INT DEFAULT 1,
  start_sec FLOAT DEFAULT 0.0,
  end_sec FLOAT DEFAULT 1.0,
  camera_preset VARCHAR(64),
  target_objects_json JSONB DEFAULT '[]'::jsonb,
  description TEXT
);

CREATE TABLE IF NOT EXISTS gpu_job_queue (
  id VARCHAR(64) PRIMARY KEY,
  job_type VARCHAR(32) NOT NULL,
  priority INT DEFAULT 3,
  status VARCHAR(32) DEFAULT 'queued',
  payload_ref VARCHAR(255),
  estimated_vram_mb INT DEFAULT 1800,
  worker_pid INT,
  created_at TIMESTAMPTZ DEFAULT NOW(),
  started_at TIMESTAMPTZ,
  finished_at TIMESTAMPTZ
);

-- Enable PostgreSQL Row Level Security on user-owned & review-gated tables
ALTER TABLE user_mind_maps ENABLE ROW LEVEL SECURITY;
ALTER TABLE lecture_sessions ENABLE ROW LEVEL SECURITY;
ALTER TABLE dialogue_sessions ENABLE ROW LEVEL SECURITY;
ALTER TABLE avatar_media_cache ENABLE ROW LEVEL SECURITY;

CREATE POLICY user_mind_maps_owner ON user_mind_maps USING (user_id = current_setting('app.current_user_id', true));
CREATE POLICY lecture_sessions_owner ON lecture_sessions USING (user_id = current_setting('app.current_user_id', true));
CREATE POLICY dialogue_sessions_owner ON dialogue_sessions USING (user_id = current_setting('app.current_user_id', true));
CREATE POLICY avatar_cache_scope ON avatar_media_cache USING (
  is_personal = FALSE OR owner_user_id = current_setting('app.current_user_id', true)
);
