import React, { useState } from "react";
import { EyeOff, Maximize2, Minimize2, Sparkles, Volume2, VolumeX, X } from "lucide-react";
import type { AvatarPlacement, AvatarStateName } from "../../types";

const STATE_LABELS: Record<AvatarStateName, string> = {
  idle: "Sẵn sàng hỗ trợ",
  greeting: "Chào mừng",
  listening: "Đang lắng nghe...",
  thinking: "Đang tra cứu giáo trình...",
  preparing: "Đang chuẩn bị giọng giảng...",
  speaking: "Đang thuyết minh",
  explaining: "Đang giảng bài",
  presenting: "Đang trình chiếu bài giảng",
  questioning: "Đang đặt câu hỏi gợi mở",
  waiting: "Chờ câu trả lời của bạn",
  clarifying: "Đang giải thích lại",
  paused: "Tạm dừng",
  interrupted: "Đã dừng để nghe bạn hỏi",
  error: "Đang chuyển dự phòng âm thanh",
};

export type AvatarSizePreset = "sm" | "md" | "lg";

export interface AvatarPanelProps {
  avatarName?: string;
  portraitUrl?: string;
  state: AvatarStateName;
  placement: AvatarPlacement;
  onChangePlacement?: (p: AvatarPlacement) => void;
  size?: AvatarSizePreset;
  onChangeSize?: (s: AvatarSizePreset) => void;
  subtitle?: string;
  audioOnly?: boolean;
  onInterrupt?: () => void;
  videoARef?: React.RefObject<HTMLVideoElement>;
  videoBRef?: React.RefObject<HTMLVideoElement>;
  canvasRef?: React.RefObject<HTMLCanvasElement>;
  prerenderedVideoUrl?: string | null;
  onPrerenderEnded?: (ok?: boolean) => void;
  onPrerenderTimeUpdate?: (sec: number) => void;
  children?: React.ReactNode;
}

export const AvatarPanel: React.FC<AvatarPanelProps> = ({
  avatarName = "Minh Anh",
  portraitUrl = "/storage/avatars/tlu_nu_sinh_v1/avatar_portrait.png",
  state,
  placement,
  onChangePlacement,
  size: controlledSize,
  onChangeSize,
  subtitle,
  audioOnly = false,
  onInterrupt,
  videoARef,
  videoBRef,
  canvasRef,
  prerenderedVideoUrl,
  onPrerenderEnded,
  onPrerenderTimeUpdate,
  children,
}) => {
  const [internalSize, setInternalSize] = useState<AvatarSizePreset>("md");
  const activeSize = controlledSize || internalSize;
  const setSize = (next: AvatarSizePreset) => {
    setInternalSize(next);
    onChangeSize?.(next);
  };

  if (placement === "hidden") {
    return null;
  }

  if (placement === "collapsed") {
    return (
      <button
        type="button"
        onClick={() => onChangePlacement?.("sidebar")}
        className="fixed bottom-16 md:bottom-5 right-4 z-40 flex items-center gap-2.5 rounded-full border border-sky-200 bg-[var(--tlu-surface)] pl-1.5 pr-4 py-1.5 shadow-lg hover:shadow-xl transition"
      >
        <img
          src={portraitUrl}
          alt="Trợ giảng AI TLU"
          className="h-9 w-9 rounded-full object-cover border border-sky-300"
        />
        <div className="text-left">
          <div className="text-xs font-bold text-[var(--tlu-primary)]">{avatarName} · Trợ giảng AI</div>
          <div className="text-[10px] text-[var(--tlu-text-muted)]">{STATE_LABELS[state]}</div>
        </div>
      </button>
    );
  }

  const pipWidthCls =
    activeSize === "sm" ? "w-56" : activeSize === "lg" ? "w-80 sm:w-96" : "w-68 sm:w-80";

  const wrapperCls =
    placement === "fullscreen"
      ? "fixed inset-0 z-50 bg-slate-950/95 p-4 md:p-6 flex flex-col justify-between"
      : placement === "floating_pip"
      ? `fixed bottom-16 md:bottom-5 right-4 z-40 ${pipWidthCls} rounded-2xl border border-[var(--tlu-border)] bg-[var(--tlu-surface)] shadow-2xl overflow-hidden`
      : "rounded-2xl border border-[var(--tlu-border)] bg-[var(--tlu-surface)] shadow-sm overflow-hidden";

  const stageSizeCls =
    placement === "fullscreen"
      ? "flex-1 max-h-[70vh] mx-auto max-w-5xl rounded-2xl mt-2"
      : activeSize === "sm"
      ? "h-36 sm:h-40"
      : activeSize === "lg"
      ? "aspect-video min-h-[250px]"
      : "aspect-video";

  return (
    <div className={wrapperCls} data-testid="tlu-avatar-panel" data-avatar-size={activeSize}>
      {/* Header Badge — explicitly identifies Digital AI Tutor */}
      <div className="flex items-center justify-between gap-1.5 border-b border-[var(--tlu-border)] bg-[var(--tlu-surface-muted)]/60 px-3 py-2">
        <div className="flex items-center gap-2 min-w-0">
          <span className="inline-flex items-center gap-1 rounded-full bg-[var(--tlu-primary)] px-2 py-0.5 text-[10px] font-bold text-white">
            <Sparkles className="h-2.5 w-2.5" />
            Trợ giảng AI
          </span>
          <span className="truncate text-xs font-bold text-[var(--tlu-text)]">{avatarName}</span>
          <span className="hidden sm:inline text-[10px] text-[var(--tlu-text-muted)]">· {STATE_LABELS[state]}</span>
        </div>
        {onChangePlacement && (
          <div className="flex items-center gap-1 shrink-0">
            {placement !== "fullscreen" && (
              <div className="hidden sm:inline-flex items-center rounded border border-[var(--tlu-border)] bg-[var(--tlu-surface)] p-0.5 text-[9px] font-bold">
                {(["sm", "md", "lg"] as const).map((sz) => (
                  <button
                    key={sz}
                    type="button"
                    title={sz === "sm" ? "Khung nhỏ" : sz === "md" ? "Khung vừa" : "Khung lớn"}
                    onClick={() => setSize(sz)}
                    className={`rounded px-1 py-0.5 uppercase transition ${
                      activeSize === sz ? "bg-[var(--tlu-primary)] text-white" : "text-slate-500 hover:bg-slate-100"
                    }`}
                  >
                    {sz === "sm" ? "S" : sz === "md" ? "M" : "L"}
                  </button>
                ))}
              </div>
            )}
            <button
              type="button"
              title={audioOnly ? "Hiện hình ảnh trợ giảng" : "Chỉ nghe âm thanh"}
              onClick={() => onChangePlacement(audioOnly ? "sidebar" : "audio_only")}
              className="rounded p-1 text-slate-500 hover:bg-slate-200"
            >
              {audioOnly ? <Volume2 className="h-3.5 w-3.5" /> : <VolumeX className="h-3.5 w-3.5" />}
            </button>
            <button
              type="button"
              title={placement === "fullscreen" ? "Thu nhỏ khung" : "Mở toàn màn hình"}
              onClick={() => onChangePlacement(placement === "fullscreen" ? "sidebar" : "fullscreen")}
              className="rounded p-1 text-slate-500 hover:bg-slate-200"
            >
              {placement === "fullscreen" ? <Minimize2 className="h-3.5 w-3.5" /> : <Maximize2 className="h-3.5 w-3.5" />}
            </button>
            <button
              type="button"
              title="Thu gọn trợ giảng"
              onClick={() => onChangePlacement("collapsed")}
              className="rounded p-1 text-slate-500 hover:bg-slate-200"
            >
              <X className="h-3.5 w-3.5" />
            </button>
            <button
              type="button"
              title="Ẩn nhân vật trợ giảng"
              onClick={() => onChangePlacement("hidden")}
              className="rounded p-1 text-slate-500 hover:bg-slate-200"
            >
              <EyeOff className="h-3.5 w-3.5" />
            </button>
          </div>
        )}
      </div>

      {/* Video Stage */}
      {!audioOnly && placement !== "audio_only" ? (
        <div className={`relative w-full bg-slate-900 overflow-hidden ${stageSizeCls}`}>
          {prerenderedVideoUrl ? (
            <video
              key={prerenderedVideoUrl}
              src={prerenderedVideoUrl}
              autoPlay
              controls
              playsInline
              onEnded={() => onPrerenderEnded?.(true)}
              onError={() => onPrerenderEnded?.(false)}
              onTimeUpdate={(e) => onPrerenderTimeUpdate?.(e.currentTarget.currentTime)}
              className="h-full w-full object-cover object-[center_20%]"
            />
          ) : (
            <>
              <video
                ref={videoARef}
                muted
                loop
                playsInline
                autoPlay
                poster={portraitUrl}
                style={{ opacity: 1 }}
                className="absolute inset-0 h-full w-full object-cover object-[center_20%] transition-opacity duration-200"
              />
              <video
                ref={videoBRef}
                muted
                loop
                playsInline
                style={{ opacity: 0 }}
                className="absolute inset-0 h-full w-full object-cover object-[center_20%] transition-opacity duration-200"
              />
              <canvas
                ref={canvasRef}
                className="pointer-events-none absolute inset-0 h-full w-full"
              />
            </>
          )}
          {onInterrupt && (state === "speaking" || state === "explaining" || state === "presenting") && (
            <button
              type="button"
              onClick={onInterrupt}
              className="absolute bottom-2 right-2 rounded-lg bg-red-600/90 px-2.5 py-1 text-[10px] font-bold text-white shadow hover:bg-red-700"
            >
              Dừng nói
            </button>
          )}
        </div>
      ) : (
        <div className="p-3 flex items-center gap-3 bg-sky-50/50">
          <img src={portraitUrl} alt={avatarName} className="h-11 w-11 rounded-full object-cover border border-sky-300" />
          <div className="text-xs text-[var(--tlu-text-muted)]">
            Chế độ chỉ nghe âm thanh · <strong>{STATE_LABELS[state]}</strong>
          </div>
        </div>
      )}

      {subtitle && (
        <div className="border-t border-[var(--tlu-border)] bg-[var(--tlu-surface-muted)]/40 px-3 py-2 text-xs text-[var(--tlu-text)] leading-relaxed">
          {subtitle}
        </div>
      )}
      {children}
    </div>
  );
};
