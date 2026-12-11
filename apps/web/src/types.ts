export interface SystemBrandingConfig {
  platform_name: string;
  platform_subtitle: string;
  slogan: string;
  institution: string;
  development_team: string;
  advisors: string;
  logo_url: string;
  primary_color: string;
  secondary_color: string;
  accent_color: string;
  ai_mode: string;
  ai_base_url?: string;
  ai_model?: string;
}

export interface UserInfo {
  id: string;
  email: string;
  full_name: string;
  roles: string[];
}

export interface BookSummary {
  id: string;
  slug: string;
  title: string;
  subtitle?: string;
  domain: string;
  language: string;
  authors: string[];
  publisher_info: Record<string, any>;
  description?: string;
  cover_image_url?: string;
  cover_is_official: boolean;
  access_scope: string;
  status: string;
  updated_at?: string;
  courses: { id: string; code: string; name: string }[];
  current_version?: {
    id: string;
    version_label: string;
    total_pdf_pages: number;
    total_chapters: number;
    status: string;
  };
  stats: {
    hotspots: number;
    simulations: number;
    videos: number;
  };
  reading_progress: {
    last_pdf_page: number;
    completion_pct: number;
  };
}

export interface HotspotItem {
  id: string;
  anchor_text: string;
  x: number;
  y: number;
  w: number;
  h: number;
  polygon?: number[][] | null;
  hotspot_type: string;
  resource_ids: string[];
  explanation?: string;
  source_ref?: string;
  status: string;
  pdf_page_index?: number;
  printed_page_number?: number;
  media_3d?: {
    simulation_slug?: string;
    asset_code?: string;
    glb_url?: string | null;
    scene_glb_url?: string | null;
    asset_glb_url?: string | null;
    images?: string[];
  };
}

export interface ResourceItem {
  id: string;
  slug: string;
  title: string;
  resource_type: string;
  category?: string;
  description?: string;
  body?: Record<string, any>;
  media_url?: string;
  source_citation?: string;
  is_ai_generated?: boolean;
  ai_label?: string;
  license_info?: string;
  status: string;
}

export interface SimulationStep {
  step_index: number;
  title: string;
  purpose: string;
  tasks: string[];
  equipment_used: string[];
  qc_checks: string[];
  technical_notes: string;
  source_ref: string;
}

export interface SimulationItem {
  id: string;
  slug: string;
  title: string;
  book_id?: string;
  chapter_number?: number;
  simulation_level: number;
  level_badge: string;
  domain: string;
  description?: string;
  glb_url?: string;
  video_url?: string;
  captions_vtt_url?: string;
  thumbnail_url?: string;
  steps: SimulationStep[];
  parameters: { name: string; label: string; unit: string; min: number; max: number; default: number }[];
  simplification_note?: string;
  source_ref?: string;
  status: string;
  expert_verified?: boolean;
  youtube_refs?: {
    video_id: string;
    title: string;
    channel: string;
    note: string;
    watch_url: string;
    embed_url: string;
  }[];
}

export type WorkspaceMode = "student" | "lecturer" | "admin";

export type AvatarStateName =
  | "greeting"
  | "idle"
  | "listening"
  | "thinking"
  | "preparing"
  | "speaking"
  | "explaining"
  | "presenting"
  | "questioning"
  | "waiting"
  | "clarifying"
  | "paused"
  | "interrupted"
  | "error";

export type AvatarPlacement = "sidebar" | "floating_pip" | "collapsed" | "fullscreen" | "audio_only" | "hidden";
