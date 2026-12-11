-- TLU SmartBook Studio v2.0 - PostgreSQL / Supabase Migration with Row-Level Security (RLS)
-- Multi-textbook universal architecture separating original textbook data,
-- supplementary interactive learning layers, and personal student data.

CREATE EXTENSION IF NOT EXISTS "pgcrypto";

-- 1. Organization & RBAC
CREATE TABLE IF NOT EXISTS organizations (
  id TEXT PRIMARY KEY,
  code TEXT UNIQUE NOT NULL,
  name TEXT NOT NULL,
  address TEXT,
  created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS academic_units (
  id TEXT PRIMARY KEY,
  organization_id TEXT NOT NULL REFERENCES organizations(id) ON DELETE CASCADE,
  code TEXT NOT NULL,
  name TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS departments (
  id TEXT PRIMARY KEY,
  academic_unit_id TEXT NOT NULL REFERENCES academic_units(id) ON DELETE CASCADE,
  code TEXT NOT NULL,
  name TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS courses (
  id TEXT PRIMARY KEY,
  department_id TEXT REFERENCES departments(id) ON DELETE SET NULL,
  course_code TEXT UNIQUE NOT NULL,
  name TEXT NOT NULL,
  credits INTEGER DEFAULT 3,
  domain TEXT NOT NULL DEFAULT 'generic_textbook'
);

CREATE TABLE IF NOT EXISTS users (
  id TEXT PRIMARY KEY,
  email TEXT UNIQUE NOT NULL,
  password_hash TEXT NOT NULL,
  full_name TEXT NOT NULL,
  is_active BOOLEAN NOT NULL DEFAULT TRUE,
  created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS profiles (
  user_id TEXT PRIMARY KEY REFERENCES users(id) ON DELETE CASCADE,
  organization_id TEXT REFERENCES organizations(id) ON DELETE SET NULL,
  department_id TEXT REFERENCES departments(id) ON DELETE SET NULL,
  student_or_staff_code TEXT,
  avatar_url TEXT,
  preferred_learning_mode TEXT DEFAULT 'visual',
  bio TEXT
);

CREATE TABLE IF NOT EXISTS roles (
  id TEXT PRIMARY KEY,
  name TEXT UNIQUE NOT NULL,
  description TEXT
);

CREATE TABLE IF NOT EXISTS permissions (
  id TEXT PRIMARY KEY,
  code TEXT UNIQUE NOT NULL,
  description TEXT
);

CREATE TABLE IF NOT EXISTS role_assignments (
  id TEXT PRIMARY KEY,
  user_id TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  role_id TEXT NOT NULL REFERENCES roles(id) ON DELETE CASCADE,
  scope_type TEXT DEFAULT 'global',
  scope_id TEXT,
  UNIQUE(user_id, role_id, scope_type, scope_id)
);

-- 2. Textbooks & Immutable Sources
CREATE TABLE IF NOT EXISTS books (
  id TEXT PRIMARY KEY,
  slug TEXT UNIQUE NOT NULL,
  title TEXT NOT NULL,
  subtitle TEXT,
  domain TEXT NOT NULL DEFAULT 'generic_textbook',
  language TEXT NOT NULL DEFAULT 'vi',
  authors_json JSONB NOT NULL DEFAULT '[]'::jsonb,
  publisher_info_json JSONB NOT NULL DEFAULT '{}'::jsonb,
  description TEXT,
  learning_objectives_json JSONB NOT NULL DEFAULT '[]'::jsonb,
  cover_image_url TEXT,
  cover_is_official BOOLEAN NOT NULL DEFAULT FALSE,
  access_scope TEXT NOT NULL DEFAULT 'public',
  license_type TEXT NOT NULL DEFAULT 'institutional_education',
  status TEXT NOT NULL DEFAULT 'draft',
  created_at TIMESTAMPTZ DEFAULT NOW(),
  updated_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS course_books (
  id TEXT PRIMARY KEY,
  course_id TEXT NOT NULL REFERENCES courses(id) ON DELETE CASCADE,
  book_id TEXT NOT NULL REFERENCES books(id) ON DELETE CASCADE,
  is_primary BOOLEAN DEFAULT TRUE,
  UNIQUE(course_id, book_id)
);

CREATE TABLE IF NOT EXISTS book_authors (
  id TEXT PRIMARY KEY,
  book_id TEXT NOT NULL REFERENCES books(id) ON DELETE CASCADE,
  user_id TEXT REFERENCES users(id) ON DELETE SET NULL,
  author_name TEXT NOT NULL,
  role_label TEXT DEFAULT 'Tác giả'
);

CREATE TABLE IF NOT EXISTS book_versions (
  id TEXT PRIMARY KEY,
  book_id TEXT NOT NULL REFERENCES books(id) ON DELETE CASCADE,
  version_label TEXT NOT NULL,
  status TEXT NOT NULL DEFAULT 'draft',
  approved_pdf_path TEXT,
  approved_pdf_sha256 TEXT,
  total_pdf_pages INTEGER NOT NULL DEFAULT 0,
  total_chapters INTEGER NOT NULL DEFAULT 0,
  printed_page_note TEXT,
  is_current BOOLEAN NOT NULL DEFAULT FALSE,
  published_at TIMESTAMPTZ,
  created_at TIMESTAMPTZ DEFAULT NOW(),
  UNIQUE(book_id, version_label)
);

CREATE TABLE IF NOT EXISTS source_files (
  id TEXT PRIMARY KEY,
  book_version_id TEXT NOT NULL REFERENCES book_versions(id) ON DELETE CASCADE,
  chapter_number INTEGER,
  filename TEXT NOT NULL,
  storage_path TEXT NOT NULL,
  mime_type TEXT NOT NULL,
  file_size_bytes BIGINT NOT NULL,
  sha256_hash TEXT NOT NULL,
  is_immutable BOOLEAN NOT NULL DEFAULT TRUE,
  imported_by TEXT REFERENCES users(id),
  imported_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS chapters (
  id TEXT PRIMARY KEY,
  book_version_id TEXT NOT NULL REFERENCES book_versions(id) ON DELETE CASCADE,
  chapter_number INTEGER NOT NULL,
  title TEXT NOT NULL,
  summary TEXT,
  pdf_page_start INTEGER,
  pdf_page_end INTEGER,
  printed_page_start INTEGER,
  printed_page_end INTEGER,
  UNIQUE(book_version_id, chapter_number)
);

CREATE TABLE IF NOT EXISTS sections (
  id TEXT PRIMARY KEY,
  chapter_id TEXT NOT NULL REFERENCES chapters(id) ON DELETE CASCADE,
  parent_section_id TEXT REFERENCES sections(id) ON DELETE SET NULL,
  code TEXT NOT NULL,
  title TEXT NOT NULL,
  level INTEGER NOT NULL DEFAULT 2,
  sort_order INTEGER NOT NULL DEFAULT 0,
  pdf_page_index INTEGER,
  printed_page_number INTEGER,
  bbox_json JSONB
);

CREATE TABLE IF NOT EXISTS pages (
  id TEXT PRIMARY KEY,
  book_version_id TEXT NOT NULL REFERENCES book_versions(id) ON DELETE CASCADE,
  chapter_id TEXT REFERENCES chapters(id) ON DELETE SET NULL,
  pdf_page_index INTEGER NOT NULL,
  printed_page_number INTEGER,
  width_pt DOUBLE PRECISION NOT NULL,
  height_pt DOUBLE PRECISION NOT NULL,
  text_content TEXT NOT NULL DEFAULT '',
  text_normalized TEXT NOT NULL DEFAULT '',
  UNIQUE(book_version_id, pdf_page_index)
);

CREATE TABLE IF NOT EXISTS text_blocks (
  id TEXT PRIMARY KEY,
  page_id TEXT NOT NULL REFERENCES pages(id) ON DELETE CASCADE,
  section_id TEXT REFERENCES sections(id) ON DELETE SET NULL,
  block_order INTEGER NOT NULL,
  style_name TEXT,
  raw_text TEXT NOT NULL,
  categories_json JSONB NOT NULL DEFAULT '[]'::jsonb,
  proposed_resources_json JSONB NOT NULL DEFAULT '[]'::jsonb,
  proposal_rationale TEXT,
  bbox_json JSONB
);

CREATE TABLE IF NOT EXISTS figures (
  id TEXT PRIMARY KEY,
  book_version_id TEXT NOT NULL REFERENCES book_versions(id) ON DELETE CASCADE,
  chapter_id TEXT REFERENCES chapters(id) ON DELETE SET NULL,
  section_id TEXT REFERENCES sections(id) ON DELETE SET NULL,
  figure_code TEXT NOT NULL,
  caption TEXT NOT NULL,
  pdf_page_index INTEGER,
  printed_page_number INTEGER,
  bbox_json JSONB,
  extracted_image_paths_json JSONB DEFAULT '[]'::jsonb
);

CREATE TABLE IF NOT EXISTS tables_catalog (
  id TEXT PRIMARY KEY,
  book_version_id TEXT NOT NULL REFERENCES book_versions(id) ON DELETE CASCADE,
  chapter_id TEXT REFERENCES chapters(id) ON DELETE SET NULL,
  table_code TEXT NOT NULL,
  caption TEXT NOT NULL,
  pdf_page_index INTEGER,
  printed_page_number INTEGER,
  preview_rows_json JSONB DEFAULT '[]'::jsonb,
  bbox_json JSONB
);

CREATE TABLE IF NOT EXISTS equations (
  id TEXT PRIMARY KEY,
  book_version_id TEXT NOT NULL REFERENCES book_versions(id) ON DELETE CASCADE,
  chapter_id TEXT REFERENCES chapters(id) ON DELETE SET NULL,
  equation_number TEXT,
  expression_latex TEXT,
  context_text TEXT,
  calculation_module_id TEXT,
  pdf_page_index INTEGER,
  printed_page_number INTEGER,
  bbox_json JSONB
);

CREATE TABLE IF NOT EXISTS document_indexes (
  id TEXT PRIMARY KEY,
  book_version_id TEXT NOT NULL REFERENCES book_versions(id) ON DELETE CASCADE,
  index_type TEXT NOT NULL,
  payload_json JSONB NOT NULL,
  rebuilt_at TIMESTAMPTZ DEFAULT NOW()
);

-- 3. Interactive Learning Resources & Hotspots (Independent Layer)
CREATE TABLE IF NOT EXISTS resources (
  id TEXT PRIMARY KEY,
  slug TEXT UNIQUE NOT NULL,
  title TEXT NOT NULL,
  resource_type TEXT NOT NULL,
  domain TEXT NOT NULL DEFAULT 'foundation_engineering',
  description TEXT,
  body_json JSONB NOT NULL DEFAULT '{}'::jsonb,
  media_url TEXT,
  source_citation TEXT,
  is_ai_generated BOOLEAN NOT NULL DEFAULT FALSE,
  ai_label TEXT,
  license_info TEXT NOT NULL DEFAULT 'Trường Đại học Thủy lợi - Giáo dục nội bộ',
  status TEXT NOT NULL DEFAULT 'pending_review',
  created_by TEXT REFERENCES users(id),
  reviewed_by TEXT REFERENCES users(id),
  created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS resource_links (
  id TEXT PRIMARY KEY,
  resource_id TEXT NOT NULL REFERENCES resources(id) ON DELETE CASCADE,
  book_version_id TEXT NOT NULL REFERENCES book_versions(id) ON DELETE CASCADE,
  chapter_id TEXT REFERENCES chapters(id) ON DELETE SET NULL,
  section_id TEXT REFERENCES sections(id) ON DELETE SET NULL,
  pdf_page_index INTEGER
);

CREATE TABLE IF NOT EXISTS hotspots (
  id TEXT PRIMARY KEY,
  book_id TEXT NOT NULL REFERENCES books(id) ON DELETE CASCADE,
  book_version_id TEXT NOT NULL REFERENCES book_versions(id) ON DELETE CASCADE,
  page_id TEXT NOT NULL REFERENCES pages(id) ON DELETE CASCADE,
  section_id TEXT REFERENCES sections(id) ON DELETE SET NULL,
  pdf_page_index INTEGER NOT NULL,
  printed_page_number INTEGER,
  anchor_text TEXT NOT NULL,
  x DOUBLE PRECISION NOT NULL CHECK (x >= 0 AND x <= 1),
  y DOUBLE PRECISION NOT NULL CHECK (y >= 0 AND y <= 1),
  w DOUBLE PRECISION NOT NULL CHECK (w > 0 AND w <= 1),
  h DOUBLE PRECISION NOT NULL CHECK (h > 0 AND h <= 1),
  polygon_json JSONB,
  hotspot_type TEXT NOT NULL,
  resource_ids_json JSONB NOT NULL DEFAULT '[]'::jsonb,
  explanation TEXT,
  source_ref TEXT,
  status TEXT NOT NULL DEFAULT 'pending_review',
  created_by TEXT REFERENCES users(id),
  reviewed_by TEXT REFERENCES users(id),
  updated_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_hotspots_version_page ON hotspots(book_version_id, pdf_page_index);

CREATE TABLE IF NOT EXISTS glossary_terms (
  id TEXT PRIMARY KEY,
  book_id TEXT REFERENCES books(id) ON DELETE CASCADE,
  term_vi TEXT NOT NULL,
  term_en TEXT,
  definition_vi TEXT NOT NULL,
  simple_explanation TEXT,
  illustration_url TEXT,
  source_ref TEXT,
  pdf_page_index INTEGER,
  status TEXT NOT NULL DEFAULT 'pending_review'
);

CREATE TABLE IF NOT EXISTS concept_maps (
  id TEXT PRIMARY KEY,
  book_version_id TEXT NOT NULL REFERENCES book_versions(id) ON DELETE CASCADE,
  chapter_id TEXT REFERENCES chapters(id) ON DELETE CASCADE,
  title TEXT NOT NULL,
  nodes_json JSONB NOT NULL DEFAULT '[]'::jsonb,
  edges_json JSONB NOT NULL DEFAULT '[]'::jsonb,
  status TEXT NOT NULL DEFAULT 'pending_review'
);

-- 4. Blender 3D Factory & Simulations
CREATE TABLE IF NOT EXISTS asset_library (
  id TEXT PRIMARY KEY,
  code TEXT UNIQUE NOT NULL,
  name TEXT NOT NULL,
  category TEXT NOT NULL,
  description TEXT,
  format TEXT NOT NULL DEFAULT 'blend_py',
  version TEXT NOT NULL DEFAULT '1.0.0',
  license TEXT NOT NULL DEFAULT 'Internal-TLU-Educational',
  dimensions_json JSONB NOT NULL DEFAULT '{}'::jsonb,
  blend_path TEXT,
  glb_path TEXT,
  thumbnail_path TEXT,
  metadata_json JSONB NOT NULL DEFAULT '{}'::jsonb
);

CREATE TABLE IF NOT EXISTS scene_specs (
  id TEXT PRIMARY KEY,
  scene_id TEXT UNIQUE NOT NULL,
  name TEXT NOT NULL,
  book_id TEXT REFERENCES books(id) ON DELETE SET NULL,
  chapter_ref TEXT,
  spec_json JSONB NOT NULL,
  storyboard_json JSONB,
  review_status TEXT NOT NULL DEFAULT 'pending_review',
  created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS render_jobs (
  id TEXT PRIMARY KEY,
  scene_spec_id TEXT NOT NULL REFERENCES scene_specs(id) ON DELETE CASCADE,
  profile_name TEXT NOT NULL DEFAULT 'draft',
  status TEXT NOT NULL DEFAULT 'queued',
  progress_pct INTEGER NOT NULL DEFAULT 0,
  current_frame INTEGER NOT NULL DEFAULT 0,
  total_frames INTEGER NOT NULL DEFAULT 0,
  log_path TEXT,
  output_dir TEXT,
  outputs_json JSONB NOT NULL DEFAULT '{}'::jsonb,
  error_message TEXT,
  requested_by TEXT REFERENCES users(id),
  created_at TIMESTAMPTZ DEFAULT NOW(),
  updated_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS simulations (
  id TEXT PRIMARY KEY,
  slug TEXT UNIQUE NOT NULL,
  title TEXT NOT NULL,
  book_id TEXT REFERENCES books(id) ON DELETE SET NULL,
  chapter_number INTEGER,
  simulation_level INTEGER NOT NULL DEFAULT 1,
  level_badge TEXT NOT NULL,
  domain TEXT NOT NULL DEFAULT 'foundation_engineering',
  description TEXT,
  glb_url TEXT,
  video_url TEXT,
  captions_vtt_url TEXT,
  thumbnail_url TEXT,
  steps_json JSONB NOT NULL DEFAULT '[]'::jsonb,
  parameters_json JSONB NOT NULL DEFAULT '[]'::jsonb,
  incident_scenarios_json JSONB NOT NULL DEFAULT '[]'::jsonb,
  simplification_note TEXT,
  source_ref TEXT,
  status TEXT NOT NULL DEFAULT 'pending_review'
);

-- 5. Questions, Case Studies & Student Personal Data
CREATE TABLE IF NOT EXISTS review_questions (
  id TEXT PRIMARY KEY,
  book_version_id TEXT NOT NULL REFERENCES book_versions(id) ON DELETE CASCADE,
  chapter_id TEXT NOT NULL REFERENCES chapters(id) ON DELETE CASCADE,
  order_in_chapter INTEGER NOT NULL,
  question_text TEXT NOT NULL,
  pdf_page_index INTEGER,
  printed_page_number INTEGER,
  hints_level1 TEXT NOT NULL,
  hints_level2 TEXT NOT NULL,
  hints_level3 TEXT NOT NULL,
  review_status TEXT NOT NULL DEFAULT 'pending_review'
);

CREATE TABLE IF NOT EXISTS practice_questions (
  id TEXT PRIMARY KEY,
  book_id TEXT REFERENCES books(id) ON DELETE CASCADE,
  chapter_number INTEGER,
  question_type TEXT NOT NULL,
  prompt TEXT NOT NULL,
  options_json JSONB NOT NULL DEFAULT '{}'::jsonb,
  correct_answer_json JSONB NOT NULL DEFAULT '{}'::jsonb,
  explanation TEXT,
  source_ref TEXT,
  is_ai_generated BOOLEAN NOT NULL DEFAULT TRUE,
  show_answer_in_practice BOOLEAN NOT NULL DEFAULT TRUE,
  status TEXT NOT NULL DEFAULT 'pending_review'
);

CREATE TABLE IF NOT EXISTS case_studies (
  id TEXT PRIMARY KEY,
  book_version_id TEXT NOT NULL REFERENCES book_versions(id) ON DELETE CASCADE,
  chapter_number INTEGER NOT NULL,
  title TEXT NOT NULL,
  original_prompt TEXT NOT NULL,
  pdf_page_index INTEGER,
  printed_page_number INTEGER,
  site_parameters_json JSONB NOT NULL DEFAULT '{}'::jsonb,
  options_catalog_json JSONB NOT NULL DEFAULT '[]'::jsonb,
  missing_survey_items_json JSONB NOT NULL DEFAULT '[]'::jsonb,
  safety_disclaimer TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS student_responses (
  id TEXT PRIMARY KEY,
  user_id TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  target_type TEXT NOT NULL,
  target_id TEXT NOT NULL,
  draft_text TEXT NOT NULL,
  diagram_data_url TEXT,
  selected_options_json JSONB DEFAULT '{}'::jsonb,
  feedback_json JSONB DEFAULT '{}'::jsonb,
  version_number INTEGER NOT NULL DEFAULT 1,
  is_submitted BOOLEAN NOT NULL DEFAULT FALSE,
  updated_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS bookmarks (
  id TEXT PRIMARY KEY,
  user_id TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  book_version_id TEXT NOT NULL REFERENCES book_versions(id) ON DELETE CASCADE,
  pdf_page_index INTEGER NOT NULL,
  printed_page_number INTEGER,
  label TEXT,
  created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS annotations (
  id TEXT PRIMARY KEY,
  user_id TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  book_version_id TEXT NOT NULL REFERENCES book_versions(id) ON DELETE CASCADE,
  pdf_page_index INTEGER NOT NULL,
  printed_page_number INTEGER,
  selected_text TEXT,
  note_text TEXT NOT NULL,
  color TEXT DEFAULT '#FEF08A',
  bbox_json JSONB,
  created_at TIMESTAMPTZ DEFAULT NOW(),
  updated_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS reading_progress (
  id TEXT PRIMARY KEY,
  user_id TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  book_version_id TEXT NOT NULL REFERENCES book_versions(id) ON DELETE CASCADE,
  last_pdf_page INTEGER NOT NULL DEFAULT 1,
  pages_visited_json JSONB NOT NULL DEFAULT '[]'::jsonb,
  completion_pct DOUBLE PRECISION NOT NULL DEFAULT 0,
  updated_at TIMESTAMPTZ DEFAULT NOW(),
  UNIQUE(user_id, book_version_id)
);

-- 6. Teaching, Classes, Governance & Settings
CREATE TABLE IF NOT EXISTS classes (
  id TEXT PRIMARY KEY,
  code TEXT UNIQUE NOT NULL,
  name TEXT NOT NULL,
  course_id TEXT REFERENCES courses(id) ON DELETE SET NULL,
  lecturer_id TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  semester TEXT
);

CREATE TABLE IF NOT EXISTS class_members (
  id TEXT PRIMARY KEY,
  class_id TEXT NOT NULL REFERENCES classes(id) ON DELETE CASCADE,
  user_id TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  UNIQUE(class_id, user_id)
);

CREATE TABLE IF NOT EXISTS lessons (
  id TEXT PRIMARY KEY,
  title TEXT NOT NULL,
  book_id TEXT REFERENCES books(id) ON DELETE SET NULL,
  lecturer_id TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  items_json JSONB NOT NULL DEFAULT '[]'::jsonb,
  created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS assignments (
  id TEXT PRIMARY KEY,
  class_id TEXT NOT NULL REFERENCES classes(id) ON DELETE CASCADE,
  title TEXT NOT NULL,
  assignment_type TEXT NOT NULL,
  target_ref_json JSONB NOT NULL DEFAULT '{}'::jsonb,
  due_date TIMESTAMPTZ,
  created_by TEXT REFERENCES users(id)
);

CREATE TABLE IF NOT EXISTS content_reviews (
  id TEXT PRIMARY KEY,
  target_type TEXT NOT NULL,
  target_id TEXT NOT NULL,
  from_status TEXT,
  to_status TEXT NOT NULL,
  reviewer_id TEXT REFERENCES users(id),
  comment TEXT,
  created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS audit_logs (
  id TEXT PRIMARY KEY,
  actor_user_id TEXT REFERENCES users(id),
  action TEXT NOT NULL,
  entity_type TEXT NOT NULL,
  entity_id TEXT,
  details_json JSONB NOT NULL DEFAULT '{}'::jsonb,
  created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS system_settings (
  key TEXT PRIMARY KEY,
  value_json JSONB NOT NULL,
  updated_by TEXT REFERENCES users(id),
  updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- Enable Row-Level Security (Supabase PostgreSQL compatibility)
ALTER TABLE bookmarks ENABLE ROW LEVEL SECURITY;
ALTER TABLE annotations ENABLE ROW LEVEL SECURITY;
ALTER TABLE reading_progress ENABLE ROW LEVEL SECURITY;
ALTER TABLE student_responses ENABLE ROW LEVEL SECURITY;
ALTER TABLE books ENABLE ROW LEVEL SECURITY;

CREATE POLICY bookmarks_owner_policy ON bookmarks
  USING (user_id = current_setting('app.current_user_id', TRUE));

CREATE POLICY annotations_owner_policy ON annotations
  USING (user_id = current_setting('app.current_user_id', TRUE));

CREATE POLICY progress_owner_policy ON reading_progress
  USING (user_id = current_setting('app.current_user_id', TRUE));

CREATE POLICY responses_owner_policy ON student_responses
  USING (user_id = current_setting('app.current_user_id', TRUE));

CREATE POLICY books_visibility_policy ON books FOR SELECT
  USING (access_scope = 'public' OR current_setting('app.current_user_id', TRUE) IS NOT NULL);
