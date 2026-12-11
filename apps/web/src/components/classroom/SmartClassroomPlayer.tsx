import React, { useEffect, useRef, useState } from "react";
import { Link } from "react-router-dom";
import { BookOpen, Box, CheckCircle2, Clock, Film, HelpCircle, Layers, Pause, Play, SkipForward } from "lucide-react";
import { apiFetch, withMediaToken } from "../../lib/api";
import { useApp } from "../../context/AppContext";
import type { SimulationItem } from "../../types";
import { Web3DViewer } from "../Web3DViewer";
import { AuthGateCard } from "../AuthGateCard";
import { AvatarPanel, LearningTimeline, MediaPlayer } from "../ui";
import { useAvatarTutor } from "../../hooks/useAvatarTutor";

export interface SmartClassroomPlayerProps {
  initialBookId?: string;
  initialChapter?: number;
}

export const SmartClassroomPlayer: React.FC<SmartClassroomPlayerProps> = ({
  initialBookId = "cong-nghe-xu-ly-nen-mong",
  initialChapter,
}) => {
  const { user, showToast } = useApp();
  const tutor = useAvatarTutor("sidebar");

  const [lessons, setLessons] = useState<any[]>([]);
  const [sims, setSims] = useState<SimulationItem[]>([]);
  const [activeLessonId, setActiveLessonId] = useState<string>("");
  const [activeLesson, setActiveLesson] = useState<any>(null);
  const [segIdx, setSegIdx] = useState<number>(0);
  const [isPlayingLesson, setIsPlayingLesson] = useState<boolean>(false);
  const [awaitingQuestionAnswer, setAwaitingQuestionAnswer] = useState<boolean>(false);
  const [studentCheckpointAns, setStudentCheckpointAns] = useState<string>("");
  const [modeFilter, setModeFilter] = useState<string>("all");
  const [stageMediaMode, setStageMediaMode] = useState<"3d" | "video">("3d");
  const [authBlocked, setAuthBlocked] = useState<boolean>(false);
  const [loadingLessons, setLoadingLessons] = useState<boolean>(true);
  const lessonRun = useRef(0);

  useEffect(() => {
    setLoadingLessons(true);
    setAuthBlocked(false);
    Promise.all([
      apiFetch<{ items: any[] }>(`/classroom/lessons?book_id=${encodeURIComponent(initialBookId)}`),
      apiFetch<{ items: SimulationItem[] }>("/lab/simulations"),
    ])
      .then(([lRes, sRes]) => {
        setLessons(lRes.items || []);
        setSims(sRes.items || []);
        const preferred =
          (lRes.items || []).find((l) => initialChapter && l.chapter_number === initialChapter) ||
          (lRes.items || []).find((l) => l.slug === "ch4-coc-khoan-nhoi-v3") ||
          lRes.items?.[0];
        if (preferred) setActiveLessonId(preferred.id);
      })
      .catch(() => {
        if (!user) setAuthBlocked(true);
      })
      .finally(() => setLoadingLessons(false));
  }, [initialBookId, initialChapter, user]);

  useEffect(() => {
    if (!activeLessonId) return;
    const run = ++lessonRun.current;
    void tutor.interrupt();
    setActiveLesson(null);
    setIsPlayingLesson(false);
    apiFetch(`/classroom/lessons/${activeLessonId}`)
      .then((res) => {
        if (run !== lessonRun.current) return;
        setActiveLesson(res);
        setSegIdx(0);
        setIsPlayingLesson(false);
        setAwaitingQuestionAnswer(false);
      })
      .catch(() => undefined);
  }, [activeLessonId]);

  const segments: any[] = activeLesson?.segments || [];
  const curSeg = segments[segIdx];
  const matchedSim = curSeg?.simulation_slug
    ? sims.find((s) => s.slug === curSeg.simulation_slug && s.book_id === activeLesson?.book_id)
    : undefined;

  const playSegment = async (idx: number) => {
    if (!activeLesson || !segments[idx]) return;
    const run = ++lessonRun.current;
    const seg = segments[idx];
    setSegIdx(idx);
    setAwaitingQuestionAnswer(false);
    setIsPlayingLesson(true);

    if (user) {
      apiFetch(`/classroom/sessions/${activeLesson.id}/progress`, {
        method: "POST",
        body: JSON.stringify({
          current_segment_index: idx,
          current_time_sec: seg.start_sec || 0,
          status: "in_progress",
        }),
      }).catch(() => undefined);
    }

    try {
      const played = await tutor.speakText(seg.narration_text, {
        mode: seg.avatar_video_url ? "prerender" : "viseme",
        bookId: activeLesson.book_id,
        speakingState: (seg.avatar_state as any) || "explaining",
      });
      if (run !== lessonRun.current) return;
      if (!played) { setIsPlayingLesson(false); return; }
    } catch {
      if (run === lessonRun.current) setIsPlayingLesson(false);
      return;
    }

    if (run !== lessonRun.current) return;
    if (seg.pause_for_question && seg.question_prompt) {
      setIsPlayingLesson(false);
      setAwaitingQuestionAnswer(true);
      tutor.setState("waiting");
      return;
    }

    if (user && idx === segments.length - 1) {
      apiFetch(`/classroom/sessions/${activeLesson.id}/progress`, {
        method: "POST", body: JSON.stringify({ current_segment_index: idx, current_time_sec: seg.end_sec || seg.start_sec || 0, status: "completed" }),
      }).catch(() => undefined);
    }
    setIsPlayingLesson(false);
  };

  const pauseLesson = async () => {
    lessonRun.current += 1;
    setIsPlayingLesson(false);
    await tutor.interrupt();
  };

  const filteredLessons = lessons.filter(
    (l) => modeFilter === "all" || l.lesson_mode === modeFilter
  );

  if (!loadingLessons && (authBlocked || (!user && lessons.length === 0))) {
    return (
      <AuthGateCard
        title="Đăng nhập để mở Lớp học Thông minh 3D"
        description="Các bài giảng tương tác đồng bộ trợ giảng AI Minh Anh, mô hình 3D và giáo trình gốc yêu cầu đăng nhập tài khoản TLU để bảo toàn bản quyền học liệu."
      />
    );
  }

  return (
    <div className="space-y-5">
      {/* Lesson Picker & Pedagogical Mode Filter */}
      <div className="rounded-2xl border border-[var(--tlu-border)] bg-[var(--tlu-surface)] p-4 shadow-sm flex flex-wrap items-center justify-between gap-3 text-xs">
        <div className="flex flex-wrap items-center gap-2 w-full min-w-0 lg:w-auto">
          <span className="font-extrabold text-[var(--tlu-text)]">Bài giảng Thông minh:</span>
          <select
            value={activeLessonId}
            onChange={(e) => setActiveLessonId(e.target.value)}
            className="w-full sm:w-auto max-w-full sm:max-w-md min-w-0 rounded-xl border border-[var(--tlu-border)] bg-[var(--tlu-surface)] px-3 py-1.5 font-bold text-[var(--tlu-primary)]"
          >
            {filteredLessons.map((l) => (
              <option key={l.id} value={l.id}>
                {l.title}
              </option>
            ))}
          </select>
        </div>

        <div className="flex flex-wrap gap-1.5">
          {[
            { id: "all", label: "Tất cả thời lượng" },
            { id: "quick_3_5m", label: "Học nhanh (3–5p)" },
            { id: "standard_10_20m", label: "Học đầy đủ (10–20p)" },
            { id: "deep_dive", label: "Chuyên sâu" },
          ].map((m) => (
            <button
              key={m.id}
              type="button"
              onClick={() => setModeFilter(m.id)}
              className={`rounded-full px-3 py-1 font-semibold transition ${
                modeFilter === m.id
                  ? "bg-[var(--tlu-primary)] text-white"
                  : "bg-[var(--tlu-surface-muted)] text-[var(--tlu-text-muted)]"
              }`}
            >
              {m.label}
            </button>
          ))}
        </div>
      </div>

      {activeLesson && (
        <div className="grid gap-5 lg:grid-cols-12 items-start">
          {/* Left/Center Synchronized 3D Simulation + Segment Script + Book Anchor */}
          <div className="lg:col-span-8 min-w-0 space-y-4">
            <div className="rounded-2xl border border-[var(--tlu-border)] bg-[var(--tlu-surface)] p-4 shadow-sm space-y-3 min-w-0">
              <div className="flex flex-wrap items-start justify-between gap-2">
                <div>
                  <div className="flex flex-wrap items-center gap-2 text-[11px]">
                    <span className="rounded-full bg-sky-50 px-2.5 py-0.5 font-bold text-[var(--tlu-primary)]">
                      Chương {activeLesson.chapter_number}
                    </span>
                    <span className="inline-flex items-center gap-1 text-[var(--tlu-text-muted)]">
                      <Clock className="h-3 w-3" /> ~{Math.round((activeLesson.estimated_duration_sec || 300) / 60)} phút
                    </span>
                    {curSeg?.page_number && (
                      <Link
                        to={`/books/${activeLesson.book_id}/read?page=${curSeg.page_number}`}
                        className="inline-flex items-center gap-1 rounded-full border border-sky-200 bg-sky-50 px-2.5 py-0.5 font-bold text-sky-900 hover:bg-sky-100"
                      >
                        <BookOpen className="h-3 w-3" /> Mở Trang PDF {curSeg.page_number}
                      </Link>
                    )}
                  </div>
                  <h2 className="text-base sm:text-lg font-extrabold text-[var(--tlu-text)] mt-1">
                    {activeLesson.title}
                  </h2>
                </div>

                <div className="flex items-center gap-1.5 text-xs">
                  {!isPlayingLesson ? (
                    <button
                      type="button"
                      onClick={() => playSegment(segIdx)}
                      className="inline-flex items-center gap-1.5 rounded-xl bg-[var(--tlu-primary)] px-4 py-2 font-bold text-white shadow hover:opacity-95"
                    >
                      <Play className="h-3.5 w-3.5" /> Giảng phân đoạn {segIdx + 1}
                    </button>
                  ) : (
                    <button
                      type="button"
                      onClick={pauseLesson}
                      className="inline-flex items-center gap-1.5 rounded-xl bg-red-600 px-4 py-2 font-bold text-white"
                    >
                      <Pause className="h-3.5 w-3.5" /> Tạm dừng
                    </button>
                  )}
                  <button
                    type="button"
                    onClick={() => {
                      const nxt = segIdx + 1 < segments.length ? segIdx + 1 : 0;
                      playSegment(nxt);
                    }}
                    className="inline-flex items-center gap-1 rounded-xl border border-[var(--tlu-border)] px-3 py-2 font-bold text-[var(--tlu-text)]"
                  >
                    <SkipForward className="h-3.5 w-3.5" /> Tiếp
                  </button>
                </div>
              </div>

              {/* Synchronized 3D Viewport / Blender Video Switcher */}
              {matchedSim && (
                <div className="space-y-2">
                  {matchedSim.video_url && (
                    <div className="flex flex-wrap items-center gap-1.5 text-[11px]">
                      <button
                        type="button"
                        onClick={() => setStageMediaMode("3d")}
                        className={`inline-flex items-center gap-1 rounded-lg px-2.5 py-1 font-bold transition ${
                          stageMediaMode === "3d"
                            ? "bg-[var(--tlu-primary)] text-white"
                            : "bg-[var(--tlu-surface-muted)] text-[var(--tlu-text-muted)]"
                        }`}
                      >
                        <Box className="h-3 w-3" /> Mô hình 3D theo giai đoạn
                      </button>
                      <button
                        type="button"
                        onClick={() => setStageMediaMode("video")}
                        className={`inline-flex items-center gap-1 rounded-lg px-2.5 py-1 font-bold transition ${
                          stageMediaMode === "video"
                            ? "bg-[var(--tlu-primary)] text-white"
                            : "bg-[var(--tlu-surface-muted)] text-[var(--tlu-text-muted)]"
                        }`}
                      >
                        <Film className="h-3 w-3" /> Video 3D Thuyết minh
                      </button>
                    </div>
                  )}
                  {stageMediaMode === "video" && matchedSim.video_url ? (
                    <MediaPlayer
                      src={matchedSim.video_url}
                      vttUrl={matchedSim.captions_vtt_url || undefined}
                      title={matchedSim.title}
                      loop
                    />
                  ) : (
                    <Web3DViewer
                      simulation={matchedSim}
                      externalStageIdx={curSeg?.simulation_stage || 1}
                      externalCameraPreset={curSeg?.camera_preset || "overview"}
                      compact
                    />
                  )}
                </div>
              )}

              {/* Segment Timeline Bar */}
              <LearningTimeline
                steps={segments.map((sg) => ({
                  step_index: sg.segment_index,
                  title: sg.title,
                  purpose: sg.narration_text,
                  tasks: [],
                  equipment_used: [],
                  qc_checks: [],
                  technical_notes: sg.question_prompt || "",
                  source_ref: sg.source_ref,
                }))}
                currentIndex={segIdx}
                onSelectStep={(idx) => playSegment(idx)}
              />

              {curSeg && (
                <div className="grid gap-3 md:grid-cols-12">
                  <div className={`${curSeg.linked_figure?.image_url ? "md:col-span-7" : "md:col-span-12"} rounded-xl border border-[var(--tlu-border)] bg-[var(--tlu-surface-muted)]/40 p-3.5 text-xs space-y-2`}>
                    <div className="flex flex-wrap items-center justify-between gap-2 font-bold text-[var(--tlu-primary)]">
                      <span className="inline-flex items-center gap-1.5">
                        <Layers className="h-3.5 w-3.5" /> {curSeg.segment_index}. {curSeg.title}
                      </span>
                      <span className="text-[11px] text-[var(--tlu-text-muted)]">{curSeg.source_ref}</span>
                    </div>
                    <p className="text-[var(--tlu-text)] leading-relaxed">{curSeg.narration_text}</p>
                    {curSeg.book_excerpt && (
                      <div
                        data-testid="classroom-synced-excerpt"
                        className="rounded-lg border border-amber-200 bg-amber-50/70 p-2.5 text-[11px] text-slate-800 space-y-1"
                      >
                        <div className="flex flex-wrap items-center justify-between gap-1 font-bold text-amber-900">
                          <span>Trích đoạn giáo trình gốc (Trang PDF {curSeg.page_number})</span>
                          {curSeg.highlight_target?.section && (
                            <span className="rounded bg-amber-100 px-1.5 py-0.5 text-[10px]">
                              Mục {curSeg.highlight_target.section}
                            </span>
                          )}
                        </div>
                        <p className="italic text-slate-700 leading-relaxed">“{curSeg.book_excerpt}”</p>
                        {curSeg.highlight_target?.keywords?.length > 0 && (
                          <div className="flex flex-wrap gap-1 pt-0.5">
                            {curSeg.highlight_target.keywords.map((kw: string) => (
                              <span key={kw} className="rounded-full bg-amber-200/70 px-2 py-0.5 text-[10px] font-semibold text-amber-950">
                                {kw}
                              </span>
                            ))}
                          </div>
                        )}
                      </div>
                    )}
                  </div>
                  {curSeg.linked_figure?.image_url && (
                    <div className="md:col-span-5 rounded-xl border border-[var(--tlu-border)] bg-white p-2.5 text-xs space-y-1.5">
                      <div className="font-bold text-emerald-800">{curSeg.linked_figure.figure_code}</div>
                      <img
                        src={withMediaToken(curSeg.linked_figure.image_url)}
                        alt={curSeg.linked_figure.caption || curSeg.linked_figure.figure_code}
                        className="w-full max-h-40 object-contain rounded border border-slate-100 bg-slate-50"
                      />
                      {curSeg.linked_figure.caption && (
                        <div className="text-[11px] text-slate-600 line-clamp-2">{curSeg.linked_figure.caption}</div>
                      )}
                    </div>
                  )}
                </div>
              )}

              {/* Interactive Checkpoint Question Prompt */}
              {awaitingQuestionAnswer && curSeg?.question_prompt && (
                <div className="rounded-xl border-2 border-amber-300 bg-amber-50 p-4 text-xs space-y-2.5">
                  <div className="flex items-center gap-1.5 font-extrabold text-amber-950">
                    <HelpCircle className="h-4 w-4 text-amber-600" />
                    Câu hỏi kiểm tra nhanh tại phân đoạn {curSeg.segment_index}
                  </div>
                  <p className="font-bold text-slate-900 text-sm">{curSeg.question_prompt}</p>
                  <textarea
                    rows={2}
                    value={studentCheckpointAns}
                    onChange={(e) => setStudentCheckpointAns(e.target.value)}
                    placeholder="Nhập ngắn gọn câu trả lời của bạn để tiếp tục bài giảng..."
                    className="w-full rounded-lg border border-amber-200 bg-white p-2 text-xs"
                  />
                  <button
                    type="button"
                    onClick={() => {
                      setAwaitingQuestionAnswer(false);
                      setStudentCheckpointAns("");
                      showToast("Đã ghi nhận câu trả lời! Tiếp tục bài giảng.");
                      if (segIdx + 1 < segments.length) playSegment(segIdx + 1);
                    }}
                    className="inline-flex items-center gap-1.5 rounded-lg bg-emerald-600 px-3.5 py-1.5 font-bold text-white"
                  >
                    <CheckCircle2 className="h-3.5 w-3.5" /> Xác nhận & Tiếp tục phân đoạn kế tiếp
                  </button>
                </div>
              )}
            </div>
          </div>

          {/* Right Stage: Synchronized TLU AI Tutor Avatar + Learning Objectives */}
          <div className="lg:col-span-4 space-y-4">
            {tutor.placement === "hidden" && (
              <button
                type="button"
                onClick={() => tutor.setPlacement("sidebar")}
                className="w-full rounded-xl border border-sky-200 bg-sky-50 px-3 py-2 text-xs font-bold text-[var(--tlu-primary)] hover:bg-sky-100"
              >
                Hiện lại Trợ giảng AI Minh Anh
              </button>
            )}
            <AvatarPanel
              avatarName="Minh Anh"
              state={tutor.state}
              placement={tutor.placement}
              onChangePlacement={tutor.setPlacement}
              audioOnly={tutor.placement === "audio_only"}
              subtitle={tutor.subtitle}
              onInterrupt={pauseLesson}
              videoARef={tutor.videoARef}
              videoBRef={tutor.videoBRef}
              canvasRef={tutor.canvasRef}
              prerenderedVideoUrl={tutor.prerenderedUrl}
              onPrerenderEnded={tutor.handlePrerenderEnded}
            />

            {activeLesson.learning_objectives?.length > 0 && (
              <div className="rounded-2xl border border-[var(--tlu-border)] bg-[var(--tlu-surface)] p-4 shadow-sm text-xs space-y-2">
                <div className="font-extrabold text-[var(--tlu-text)]">Mục tiêu kiến thức bài giảng</div>
                <ul className="space-y-1.5 text-[var(--tlu-text-muted)]">
                  {activeLesson.learning_objectives.map((obj: string, i: number) => (
                    <li key={i} className="flex items-start gap-1.5">
                      <CheckCircle2 className="h-3.5 w-3.5 text-emerald-600 shrink-0 mt-0.5" />
                      <span>{obj}</span>
                    </li>
                  ))}
                </ul>
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  );
};
