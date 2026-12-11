import type { AvatarStateName } from "../types";

export interface VisemeSegment {
  t: number;
  d: number;
  v: number;
  p?: string;
}

export interface SubtitleCue {
  index: number;
  text: string;
  start_sec: number;
  end_sec: number;
}

export interface AvatarSpeakPayload {
  mode: "prerender" | "viseme_bank" | string;
  avatar_id: string;
  voice_id: string;
  original_text: string;
  spoken_text: string;
  audio_url?: string | null;
  video_url?: string | null;
  subtitle_vtt_url?: string | null;
  duration_sec: number;
  viseme_timeline?: VisemeSegment[];
  rms_envelope?: number[];
  chunks?: SubtitleCue[];
  viseme_manifest_url?: string | null;
  av_sync_metrics?: Record<string, any>;
  vram_peak_mb?: number;
}

interface FrameMeta {
  frame_id: number;
  timestamp: number;
  cx: number;
  cy: number;
  angle_deg: number;
  scale: number;
}

interface VisemeBankManifest {
  video_src: string;
  width: number;
  height: number;
  fps: number;
  duration: number;
  tile_w: number;
  tile_h: number;
  anchor_y: number;
  grid_cols: number;
  visemes: { id: number; name: string; file: string }[];
  frames: FrameMeta[];
}

const STATE_TO_VIDEO: Record<AvatarStateName, string> = {
  idle: "/storage/avatars/tlu_nu_sinh_v1/states/idle.mp4",
  greeting: "/storage/avatars/tlu_nu_sinh_v1/states/greeting.mp4",
  listening: "/storage/avatars/tlu_nu_sinh_v1/states/listening.mp4",
  thinking: "/storage/avatars/tlu_nu_sinh_v1/states/thinking.mp4",
  preparing: "/storage/avatars/tlu_nu_sinh_v1/states/thinking.mp4",
  speaking: "/storage/avatars/tlu_nu_sinh_v1/states/speaking_neutral.mp4",
  explaining: "/storage/avatars/tlu_nu_sinh_v1/states/speaking_neutral.mp4",
  presenting: "/storage/avatars/tlu_nu_sinh_v1/states/speaking.mp4",
  questioning: "/storage/avatars/tlu_nu_sinh_v1/states/listening.mp4",
  waiting: "/storage/avatars/tlu_nu_sinh_v1/states/idle.mp4",
  clarifying: "/storage/avatars/tlu_nu_sinh_v1/states/speaking_neutral.mp4",
  paused: "/storage/avatars/tlu_nu_sinh_v1/states/idle.mp4",
  interrupted: "/storage/avatars/tlu_nu_sinh_v1/states/listening.mp4",
  error: "/storage/avatars/tlu_nu_sinh_v1/states/idle.mp4",
};

function withToken(url?: string | null, token?: string | null): string | null {
  if (!url) return null;
  if (!token || url.startsWith("http://") || url.startsWith("https://") || url.startsWith("data:") || url.startsWith("blob:") || url.includes("access_token=") || url.includes("ticket=")) {
    return url;
  }
  if (!url.startsWith("/storage/") && !url.startsWith("/api/v1/")) return url;
  return `${url}${url.includes("?") ? "&" : "?"}access_token=${encodeURIComponent(token)}`;
}

export class AvatarController {
  private videoA: HTMLVideoElement | null = null;
  private videoB: HTMLVideoElement | null = null;
  private canvas: HTMLCanvasElement | null = null;
  private activeLayer: "A" | "B" = "A";
  private manifest: VisemeBankManifest | null = null;
  private sprites: Record<number, HTMLImageElement> = {};
  private bankReady = false;
  private bankPromise: Promise<boolean> | null = null;

  private audioEl: HTMLAudioElement | null = null;
  private rafId: number | null = null;
  private playToken = 0;
  private finishPlayback: ((ok: boolean) => void) | null = null;
  private state: AvatarStateName = "idle";
  private curViseme = 0;
  private prevViseme = 0;
  private visemeSwitchTs = 0;
  private activeTimeline: VisemeSegment[] = [];
  private activeRms: number[] = [];
  private activeDuration = 0;
  private activeCues: SubtitleCue[] = [];
  private isSpeaking = false;

  onStateChange?: (st: AvatarStateName) => void;
  onSubtitleCue?: (cue: SubtitleCue | null, timeSec: number) => void;
  onPrerenderedUrlChange?: (url: string | null) => void;

  attach(
    videoA: HTMLVideoElement | null,
    videoB: HTMLVideoElement | null,
    canvas: HTMLCanvasElement | null
  ) {
    this.videoA = videoA;
    this.videoB = videoB;
    this.canvas = canvas;
    if (videoA && !videoA.getAttribute("data-src-path")) {
      this.setState("idle");
    }
  }

  private get activeVideo(): HTMLVideoElement | null {
    return this.activeLayer === "A" ? this.videoA : this.videoB;
  }

  private get standbyVideo(): HTMLVideoElement | null {
    return this.activeLayer === "A" ? this.videoB : this.videoA;
  }

  async preloadVisemeBank(manifestUrl = "/storage/avatars/tlu_nu_sinh_v1/viseme_bank/speaking_neutral/manifest.json"): Promise<boolean> {
    if (this.bankReady) return true;
    if (this.bankPromise) return this.bankPromise;
    this.bankPromise = (async () => {
      try {
        const resp = await fetch(manifestUrl);
        if (!resp.ok) return false;
        const mf = (await resp.json()) as VisemeBankManifest;
        await Promise.all(
          mf.visemes.map(
            (v) =>
              new Promise<void>((resolve) => {
                const img = new Image();
                img.crossOrigin = "anonymous";
                img.onload = () => {
                  this.sprites[v.id] = img;
                  resolve();
                };
                img.onerror = () => resolve();
                img.src = v.file;
              })
          )
        );
        this.manifest = mf;
        this.bankReady = Object.keys(this.sprites).length >= 5;
        return this.bankReady;
      } catch {
        return false;
      }
    })();
    return this.bankPromise;
  }

  setState(next: AvatarStateName, customVideoUrl?: string) {
    this.state = next;
    this.onStateChange?.(next);
    const src = customVideoUrl || STATE_TO_VIDEO[next] || STATE_TO_VIDEO.idle;
    this.crossfadeVideo(src);
  }

  private crossfadeVideo(src: string) {
    const cur = this.activeVideo;
    const nxt = this.standbyVideo;
    if (!cur || !nxt) return;
    if (cur.getAttribute("data-src-path") === src) {
      if (cur.paused) cur.play().catch(() => undefined);
      return;
    }
    nxt.pause();
    nxt.loop = true;
    nxt.muted = true; // Never emit residual audio from Flow background videos
    nxt.setAttribute("data-src-path", src);
    nxt.src = src;
    nxt.load();
    nxt.oncanplay = () => {
      nxt.oncanplay = null;
      nxt.currentTime = 0;
      nxt.play().catch(() => undefined);
      nxt.style.opacity = "1";
      cur.style.opacity = "0";
      this.activeLayer = this.activeLayer === "A" ? "B" : "A";
      setTimeout(() => {
        try {
          cur.pause();
        } catch {
          /* ignore */
        }
      }, 180);
    };
  }

  stop(nextState: AvatarStateName = "idle") {
    this.playToken += 1;
    const finish = this.finishPlayback;
    this.finishPlayback = null;
    this.isSpeaking = false;
    if (this.rafId !== null) {
      cancelAnimationFrame(this.rafId);
      this.rafId = null;
    }
    if (this.audioEl) {
      try {
        this.audioEl.pause();
        this.audioEl.src = "";
      } catch {
        /* ignore */
      }
      this.audioEl = null;
    }
    finish?.(false);
    this.onPrerenderedUrlChange?.(null);
    this.onSubtitleCue?.(null, 0);
    this.curViseme = 0;
    this.prevViseme = 0;
    this.clearCanvas();
    this.setState(nextState);
  }

  private clearCanvas() {
    if (!this.canvas) return;
    const ctx = this.canvas.getContext("2d");
    ctx?.clearRect(0, 0, this.canvas.width, this.canvas.height);
  }

  private lookupTargetViseme(sec: number): number {
    if (!this.isSpeaking || !this.audioEl || this.audioEl.paused || this.audioEl.ended || sec < 0 || sec > this.activeDuration + 0.03) {
      return 0;
    }
    const tl = this.activeTimeline;
    if (tl.length > 0) {
      let lo = 0;
      let hi = tl.length - 1;
      while (lo <= hi) {
        const mid = (lo + hi) >> 1;
        const seg = tl[mid];
        if (sec < seg.t) hi = mid - 1;
        else if (sec > seg.t + seg.d) lo = mid + 1;
        else return seg.v || 0;
      }
      return 0;
    }
    if (this.activeRms.length > 0) {
      const idx = Math.min(this.activeRms.length - 1, Math.floor(sec * 25));
      const e = this.activeRms[idx] || 0;
      if (e < 0.08) return 0;
      if (e < 0.24) return 2;
      if (e < 0.48) return 4;
      return 5;
    }
    return 0;
  }

  private lookupFrameMeta(mediaTime: number): FrameMeta | null {
    const frames = this.manifest?.frames;
    if (!frames || frames.length === 0 || !this.manifest) return null;
    const dur = this.manifest.duration || frames.length / (this.manifest.fps || 25);
    const t = dur > 0 ? ((mediaTime % dur) + dur) % dur : 0;
    let lo = 0;
    let hi = frames.length - 1;
    while (lo < hi) {
      const mid = (lo + hi + 1) >> 1;
      if (frames[mid].timestamp <= t) lo = mid;
      else hi = mid - 1;
    }
    return frames[lo];
  }

  private renderLoop(token: number) {
    if (token !== this.playToken || !this.isSpeaking) return;
    const audioSec = this.audioEl ? this.audioEl.currentTime || 0 : 0;
    if (this.activeCues.length > 0) {
      const cue = this.activeCues.find((c) => audioSec >= c.start_sec && audioSec <= c.end_sec) || null;
      this.onSubtitleCue?.(cue, audioSec);
    }

    if (this.bankReady && this.canvas && this.manifest && this.activeVideo && this.activeVideo.videoWidth > 0) {
      const rect = this.canvas.getBoundingClientRect();
      const cw = Math.max(1, Math.round(rect.width));
      const ch = Math.max(1, Math.round(rect.height));
      if (this.canvas.width !== cw || this.canvas.height !== ch) {
        this.canvas.width = cw;
        this.canvas.height = ch;
      }
      const ctx = this.canvas.getContext("2d");
      if (ctx) {
        const frame = this.lookupFrameMeta(this.activeVideo.currentTime || 0);
        if (frame) {
          const nextV = this.lookupTargetViseme(audioSec);
          const now = performance.now();
          if (nextV !== this.curViseme) {
            this.prevViseme = this.curViseme;
            this.curViseme = nextV;
            this.visemeSwitchTs = now;
          }
          const vw = this.activeVideo.videoWidth || this.manifest.width || 1280;
          const vh = this.activeVideo.videoHeight || this.manifest.height || 720;
          const scale = Math.max(cw / vw, ch / vh);
          const drawW = vw * scale;
          const drawH = vh * scale;
          const offX = (cw - drawW) * 0.5;
          const offY = (ch - drawH) * 0.2;

          ctx.clearRect(0, 0, cw, ch);
          const audioSilentNow = !this.audioEl || this.audioEl.paused || this.audioEl.ended;
          if (audioSilentNow && this.curViseme === 0) {
            this.prevViseme = 0;
          } else if (!(this.curViseme === 0 && now - this.visemeSwitchTs > 90)) {
            const cols = this.manifest.grid_cols || 10;
            const tw = this.manifest.tile_w || 128;
            const th = this.manifest.tile_h || 88;
            const ay = this.manifest.anchor_y || 36;
            const fid = frame.frame_id || 0;
            const sx = (fid % cols) * tw;
            const sy = Math.floor(fid / cols) * th;
            const rawT = Math.min(1, Math.max(0, (now - this.visemeSwitchTs) / 95));
            const blend = rawT * rawT * (3 - 2 * rawT);

            ctx.save();
            ctx.translate(offX + frame.cx * scale, offY + frame.cy * scale);
            ctx.rotate((frame.angle_deg * Math.PI) / 180);
            const fs = scale * (frame.scale || 1.0);
            ctx.scale(fs, fs);
            if (blend < 1 && this.prevViseme !== 0 && this.sprites[this.prevViseme]) {
              ctx.globalAlpha = 1 - blend;
              ctx.drawImage(this.sprites[this.prevViseme], sx, sy, tw, th, -tw / 2, -ay, tw, th);
            }
            const sp = this.sprites[this.curViseme];
            if (sp && (this.curViseme !== 0 || blend < 1)) {
              ctx.globalAlpha = blend;
              ctx.drawImage(sp, sx, sy, tw, th, -tw / 2, -ay, tw, th);
            }
            ctx.restore();
          }
        }
      }
    }
    this.rafId = requestAnimationFrame(() => this.renderLoop(token));
  }

  completePrerender(ok = true) {
    this.finishPlayback?.(ok);
    this.finishPlayback = null;
    this.stop(ok ? "idle" : "error");
  }

  async playPayload(
    payload: AvatarSpeakPayload,
    token?: string | null,
    speakingState: AvatarStateName = "speaking"
  ): Promise<boolean> {
    this.stop(speakingState);
    const myToken = (this.playToken += 1);
    this.activeCues = payload.chunks || [];
    this.activeDuration = payload.duration_sec || 1.0;
    this.activeTimeline = payload.viseme_timeline || [];
    this.activeRms = payload.rms_envelope || [];

    // Mode A: Single-container MuseTalk MP4 (exact H.264+AAC container sync)
    if (payload.mode === "prerender" && payload.video_url) {
      this.onPrerenderedUrlChange?.(withToken(payload.video_url, token));
      this.isSpeaking = true;
      return await new Promise<boolean>((resolve) => { this.finishPlayback = resolve; });
    }

    // Mode C: Offline Viseme Bank synchronized strictly to single Audio element clock
    this.onPrerenderedUrlChange?.(null);
    await this.preloadVisemeBank(payload.viseme_manifest_url || undefined);
    if (myToken !== this.playToken) return false;

    const audioSrc = withToken(payload.audio_url, token);
    if (!audioSrc) return false;

    return await new Promise<boolean>((resolve) => {
      const audio = new Audio(audioSrc);
      this.audioEl = audio;
      this.isSpeaking = true;
      let settled = false;
      const done = (ok: boolean) => {
        if (settled) return;
        settled = true;
        if (this.finishPlayback === done) this.finishPlayback = null;
        audio.onended = null;
        audio.onerror = null;
        if (this.audioEl === audio) this.audioEl = null;
        if (myToken === this.playToken) {
          this.isSpeaking = false;
          this.clearCanvas();
          this.onSubtitleCue?.(null, 0);
          this.setState("idle");
        }
        resolve(ok);
      };
      this.finishPlayback = done;
      audio.onended = () => done(true);
      audio.onerror = () => done(false);
      this.renderLoop(myToken);
      audio.play().catch(() => done(false));
    });
  }

  async playStream(segments: AvatarSpeakPayload[], token?: string | null): Promise<void> {
    for (const seg of segments) {
      const ok = await this.playPayload(seg, token, "speaking");
      if (!ok) break;
    }
  }
}
