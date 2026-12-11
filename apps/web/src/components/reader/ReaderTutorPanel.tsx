import React, { useEffect, useRef, useState } from "react";
import { Link } from "react-router-dom";
import {
  BookOpen,
  Box,
  HelpCircle,
  Mic,
  MicOff,
  Pause,
  Play,
  Send,
  SkipForward,
  Sparkles,
  Square,
  Volume2,
} from "lucide-react";
import { apiFetch } from "../../lib/api";
import { AvatarPanel } from "../ui";
import { useAvatarTutor } from "../../hooks/useAvatarTutor";
import type { AvatarPlacement } from "../../types";

export interface ReaderTutorPanelProps {
  mode: "listen" | "tutor";
  bookId: string;
  bookVersionId: string;
  currentPage: number;
  printedPageNumber?: number | null;
  chapterNumber?: number;
  totalPages: number;
  pageTextSnippet?: string;
  aiModeLabel: string;
  aiMessages: any[];
  aiLoading: boolean;
  onSendQuery: (customPrompt?: string, selectedSnippet?: string) => Promise<any>;
  onJumpToPage: (page: number) => void;
  onTriggerPage3D?: () => void;
  pendingSnippetToRead?: { id: number; text: string; pageNum?: number } | null;
  onClearPendingSnippet?: () => void;
}

export const ReaderTutorPanel: React.FC<ReaderTutorPanelProps> = ({
  mode,
  bookId,
  currentPage,
  printedPageNumber,
  chapterNumber,
  totalPages,
  pageTextSnippet,
  aiModeLabel,
  aiMessages,
  aiLoading,
  onSendQuery,
  onJumpToPage,
  onTriggerPage3D,
  pendingSnippetToRead,
  onClearPendingSnippet,
}) => {
  const tutor = useAvatarTutor("sidebar");
  const [rate, setRate] = useState<number>(1.0);
  const [autoTurnPage, setAutoTurnPage] = useState<boolean>(true);
  const [listenChunks, setListenChunks] = useState<{ index: number; text: string; start_sec: number; end_sec: number }[]>([]);
  const [activeChunkIdx, setActiveChunkIdx] = useState<number>(-1);
  const [listenOriginal, setListenOriginal] = useState<string>("");
  const [isReadingPage, setIsReadingPage] = useState<boolean>(false);

  const [qaInput, setQaInput] = useState("");
  const [voiceActive, setVoiceActive] = useState(false);
  const [speakReplies, setSpeakReplies] = useState(true);
  const recognitionRef = useRef<any>(null);

  const [placementBar, setPlacementBar] = useState<AvatarPlacement>("sidebar");

  useEffect(() => {
    tutor.setPlacement(placementBar);
  }, [placementBar]);

  // Listen Mode: update active highlighted sentence cue from tutor subtitle clock
  useEffect(() => {
    if (!listenChunks.length || !tutor.subtitle) return;
    const idx = listenChunks.findIndex((c) => c.text === tutor.subtitle);
    if (idx >= 0) setActiveChunkIdx(idx);
  }, [tutor.subtitle, listenChunks]);

  const readingRun = useRef(0);
  useEffect(() => {
    readingRun.current += 1;
    void tutor.interrupt();
    setIsReadingPage(false);
    setListenChunks([]);
    setActiveChunkIdx(-1);
  }, [bookId, currentPage]);

  const readVerbatimPageOrSnippet = async (customText?: string) => {
    const run = ++readingRun.current;
    setIsReadingPage(true);
    try {
      let textToRead = customText;
      if (!textToRead) {
        // Fetch clean page text from backend bundle without adding AI commentary
        const bundle = await apiFetch<any>(`/books/${bookId}/pages/${currentPage}`);
        textToRead = bundle?.page?.text_content || pageTextSnippet || "";
      }
      if (!textToRead || !textToRead.trim()) {
        setIsReadingPage(false);
        return;
      }
      if (run !== readingRun.current) return;
      setListenOriginal(textToRead);
      setListenChunks([]);
      setActiveChunkIdx(-1);
      const res = await tutor.speakText(textToRead, {
        mode: "viseme",
        bookId,
        rate,
        speakingState: "speaking",
        onReady: (payload) => { if (run === readingRun.current) setListenChunks(payload.chunks || []); },
      });
      if (res && run === readingRun.current && !customText && autoTurnPage && currentPage < totalPages) {
        onJumpToPage(currentPage + 1);
      }
    } catch {
      // Handled by tutor error state
    } finally {
      if (run === readingRun.current) setIsReadingPage(false);
    }
  };

  // Trigger verbatim snippet read if user selected text and picked "Đọc đoạn"
  useEffect(() => {
    if (pendingSnippetToRead?.text) {
      readVerbatimPageOrSnippet(pendingSnippetToRead.text);
      onClearPendingSnippet?.();
    }
  }, [pendingSnippetToRead?.id]);

  const handleStopReading = async () => {
    readingRun.current += 1;
    setIsReadingPage(false);
    setActiveChunkIdx(-1);
    await tutor.interrupt();
  };

  const handleExplainCurrentSection = async () => {
    tutor.setState("thinking");
    const prompt = chapterNumber
      ? `Giảng dễ hiểu nội dung chính đang trình bày tại trang PDF ${currentPage} (Chương ${chapterNumber}). Hãy phân biệt rõ phần giảng giải của trợ giảng với trích dẫn nguyên bản.`
      : `Giảng dễ hiểu nội dung đang đọc tại trang PDF ${currentPage}.`;
    const resp = await onSendQuery(prompt);
    // Automatically surface 3D visual if page contains a figure/model
    if (resp?.related_simulations?.length > 0 && onTriggerPage3D) {
      onTriggerPage3D();
    }
    if (speakReplies && resp?.answer) {
      const concise = String(resp.answer).replace(/\*\*|\*/g, "").slice(0, 420);
      await tutor.speakText(concise, { mode: "viseme", bookId, rate, speakingState: "explaining" }).catch(() => undefined);
    } else {
      tutor.setState("idle");
    }
  };

  const handleAskLive = async (textQuery?: string) => {
    const q = (textQuery ?? qaInput).trim();
    if (!q) return;
    if (!textQuery) setQaInput("");
    tutor.setState("thinking");
    const resp = await onSendQuery(q);
    if (speakReplies && resp?.answer) {
      const nextState = resp.is_review_question_guardrail ? "questioning" : "speaking";
      const cleanAnswer = String(resp.answer).replace(/\*\*|\*/g, "").slice(0, 420);
      await tutor.speakText(cleanAnswer, { mode: "viseme", bookId, rate, speakingState: nextState }).catch(() => undefined);
    } else {
      tutor.setState(resp?.is_review_question_guardrail ? "questioning" : "idle");
    }
  };

  const toggleVoiceInput = () => {
    if (voiceActive && recognitionRef.current) {
      recognitionRef.current.stop();
      setVoiceActive(false);
      return;
    }
    const SpeechRec = (window as any).SpeechRecognition || (window as any).webkitSpeechRecognition;
    if (!SpeechRec) {
      tutor.setSubtitle("Trình duyệt hiện tại chưa hỗ trợ nhận diện giọng nói Web Speech API (khuyến nghị Chrome/Edge). Bạn có thể nhập câu hỏi trực tiếp.");
      return;
    }
    try {
      const rec = new SpeechRec();
      rec.lang = "vi-VN";
      rec.interimResults = false;
      rec.maxAlternatives = 1;
      recognitionRef.current = rec;
      tutor.setState("listening");
      setVoiceActive(true);
      rec.onresult = (ev: any) => {
        const transcript = ev?.results?.[0]?.[0]?.transcript || "";
        setVoiceActive(false);
        if (transcript.trim()) {
          setQaInput(transcript);
          handleAskLive(transcript);
        }
      };
      rec.onerror = () => {
        setVoiceActive(false);
        tutor.setState("idle");
      };
      rec.onend = () => {
        setVoiceActive(false);
      };
      rec.start();
    } catch {
      setVoiceActive(false);
    }
  };

  return (
    <div className="flex flex-col h-full space-y-3 text-xs">
      {/* Placement Mode Switcher (6 modes supported per Spec VI.5) */}
      <div className="flex flex-wrap items-center justify-between gap-1.5 rounded-xl border border-[var(--tlu-border)] bg-[var(--tlu-surface-muted)]/50 px-2.5 py-1.5">
        <span className="text-[11px] font-bold text-[var(--tlu-text-muted)]">Hiển thị trợ giảng:</span>
        <select
          aria-label="Vị trí hiển thị Trợ giảng AI"
          value={tutor.placement}
          onChange={(e) => setPlacementBar(e.target.value as AvatarPlacement)}
          className="rounded-lg border border-[var(--tlu-border)] bg-[var(--tlu-surface)] px-2 py-0.5 text-[11px] font-semibold"
        >
          <option value="sidebar">Khung bên phải</option>
          <option value="floating_pip">Cửa sổ nổi (PiP)</option>
          <option value="collapsed">Thu gọn góc</option>
          <option value="fullscreen">Toàn màn hình</option>
          <option value="audio_only">Chỉ nghe âm thanh</option>
          <option value="hidden">Ẩn nhân vật</option>
        </select>
      </div>

      {/* Unified Authentic TLU Avatar Stage */}
      <AvatarPanel
        avatarName="Minh Anh"
        state={tutor.state}
        placement={tutor.placement}
        onChangePlacement={(p) => {
          setPlacementBar(p);
          tutor.setPlacement(p);
        }}
        subtitle={tutor.subtitle}
        audioOnly={tutor.placement === "audio_only"}
        onInterrupt={handleStopReading}
        videoARef={tutor.videoARef}
        videoBRef={tutor.videoBRef}
        canvasRef={tutor.canvasRef}
        prerenderedVideoUrl={tutor.prerenderedUrl}
        onPrerenderEnded={tutor.handlePrerenderEnded}
      />

      {/* MODE 3: VERBATIM READING WORKFLOW */}
      {mode === "listen" && (
        <div className="rounded-xl border border-sky-200 bg-sky-50/60 p-3 space-y-2.5">
          <div className="flex items-center justify-between">
            <span className="font-extrabold text-[var(--tlu-primary)] flex items-center gap-1.5">
              <Volume2 className="h-4 w-4" /> Đọc nguyên văn Trang PDF {currentPage}
              {printedPageNumber ? ` (Tr. in ${printedPageNumber})` : ""}
            </span>
          </div>

          <div className="flex flex-wrap items-center gap-1.5">
            {!isReadingPage ? (
              <button
                type="button"
                onClick={() => readVerbatimPageOrSnippet()}
                className="inline-flex items-center gap-1 rounded-lg bg-[var(--tlu-primary)] px-3 py-1.5 font-bold text-white hover:opacity-95"
              >
                <Play className="h-3.5 w-3.5" /> Đọc trang này
              </button>
            ) : (
              <button
                type="button"
                onClick={handleStopReading}
                className="inline-flex items-center gap-1 rounded-lg bg-red-600 px-3 py-1.5 font-bold text-white"
              >
                <Square className="h-3.5 w-3.5" /> Dừng đọc
              </button>
            )}
            <button
              type="button"
              onClick={() => {
                handleStopReading();
                if (currentPage < totalPages) onJumpToPage(currentPage + 1);
              }}
              className="inline-flex items-center gap-1 rounded-lg border border-slate-200 bg-white px-2.5 py-1.5 font-semibold text-slate-700"
            >
              <SkipForward className="h-3.5 w-3.5" /> Trang sau
            </button>
            <select
              aria-label="Tốc độ đọc"
              value={rate}
              onChange={(e) => setRate(parseFloat(e.target.value))}
              className="ml-auto rounded-lg border border-slate-200 bg-white px-2 py-1 font-semibold"
            >
              <option value={0.85}>0.85x</option>
              <option value={1.0}>1.0x</option>
              <option value={1.15}>1.15x</option>
              <option value={1.25}>1.25x</option>
            </select>
          </div>

          <label className="flex items-center gap-2 text-[11px] text-slate-700 cursor-pointer">
            <input
              type="checkbox"
              checked={autoTurnPage}
              onChange={(e) => setAutoTurnPage(e.target.checked)}
              className="accent-[var(--tlu-primary)]"
            />
            Tự động chuyển sang trang kế tiếp khi đọc xong
          </label>

          {/* Highlighted Active Sentence Transcript */}
          {listenChunks.length > 0 ? (
            <div className="max-h-48 overflow-y-auto rounded-lg border border-slate-200 bg-white p-2.5 space-y-1">
              {listenChunks.map((ch, i) => (
                <p
                  key={ch.index}
                  className={`rounded px-1.5 py-0.5 leading-relaxed transition ${
                    i === activeChunkIdx ? "bg-amber-100 font-semibold text-slate-900" : "text-slate-600"
                  }`}
                >
                  {ch.text}
                </p>
              ))}
            </div>
          ) : (
            listenOriginal && (
              <div className="max-h-40 overflow-y-auto rounded-lg border border-slate-200 bg-white p-2.5 text-[11px] text-slate-600">
                {listenOriginal.slice(0, 600)}
              </div>
            )
          )}
        </div>
      )}

      {/* MODE 4: TUTOR EXPLAIN, 3D TRIGGER & LIVE VOICE/TEXT Q&A */}
      {mode === "tutor" && (
        <div className="flex-1 flex flex-col min-h-0 space-y-2.5">
          <div className="rounded-xl border border-sky-200 bg-sky-50/70 p-2.5 space-y-2">
            <div className="flex flex-wrap items-center justify-between gap-1 text-[11px]">
              <span className="font-bold text-sky-900">Chế độ: {aiModeLabel}</span>
              <label className="inline-flex items-center gap-1 cursor-pointer text-slate-600">
                <input
                  type="checkbox"
                  checked={speakReplies}
                  onChange={(e) => setSpeakReplies(e.target.checked)}
                  className="accent-[var(--tlu-primary)]"
                />
                Đọc câu trả lời
              </label>
            </div>
            <div className="flex flex-wrap gap-1.5">
              <button
                type="button"
                onClick={handleExplainCurrentSection}
                disabled={aiLoading}
                className="inline-flex items-center gap-1 rounded-lg bg-[var(--tlu-primary)] px-2.5 py-1.5 text-[11px] font-bold text-white hover:opacity-95 disabled:opacity-50"
              >
                <Sparkles className="h-3.5 w-3.5" /> Giảng dễ hiểu mục này
              </button>
              {onTriggerPage3D && (
                <button
                  type="button"
                  onClick={onTriggerPage3D}
                  className="inline-flex items-center gap-1 rounded-lg border border-emerald-300 bg-emerald-50 px-2.5 py-1.5 text-[11px] font-bold text-emerald-800 hover:bg-emerald-100"
                >
                  <Box className="h-3.5 w-3.5" /> Mở mô hình 3D trang
                </button>
              )}
              <Link
                to={`/classroom?book=${bookId}&chapter=${chapterNumber || 1}`}
                className="inline-flex items-center gap-1 rounded-lg border border-indigo-200 bg-indigo-50 px-2.5 py-1.5 text-[11px] font-bold text-indigo-800"
              >
                <BookOpen className="h-3.5 w-3.5" /> Lớp học thông minh
              </Link>
            </div>
          </div>

          {/* Dialogue History */}
          <div className="flex-1 min-h-[150px] overflow-y-auto space-y-2 pr-1">
            {aiMessages.length === 0 ? (
              <div className="rounded-xl border border-slate-200 bg-slate-50 p-3 text-slate-600 space-y-2">
                <p>
                  Đặt câu hỏi trực tiếp bằng chữ hoặc giọng nói về nội dung Trang PDF {currentPage}. Trợ giảng sẽ trích dẫn đúng nguồn trang sách và gợi ý 3 cấp cho câu hỏi ôn tập (không giải hộ).
                </p>
                <div className="flex flex-wrap gap-1">
                  {[
                    "Nguyên lý làm việc chính?",
                    "Điều kiện áp dụng & lưu ý QC?",
                    "Gợi ý câu hỏi ôn tập chương",
                  ].map((sg) => (
                    <button
                      key={sg}
                      type="button"
                      onClick={() => handleAskLive(sg)}
                      className="rounded-full border border-slate-200 bg-white px-2.5 py-0.5 text-[11px] font-semibold text-slate-700 hover:bg-sky-50"
                    >
                      {sg}
                    </button>
                  ))}
                </div>
              </div>
            ) : (
              aiMessages.map((msg, idx) => (
                <div key={idx} className="space-y-1">
                  {msg.role === "user" ? (
                    <div className="ml-6 rounded-xl bg-[var(--tlu-primary)] px-3 py-2 text-white">
                      {msg.text}
                    </div>
                  ) : msg.role === "error" ? (
                    <div className="rounded-xl border border-rose-200 bg-rose-50 px-3 py-2 text-rose-800">
                      {msg.text}
                    </div>
                  ) : (
                    <div className="mr-2 rounded-xl border border-slate-200 bg-white p-3 space-y-2">
                      {msg.data?.ai_label && (
                        <div className="flex items-center justify-between text-[10px] font-bold text-sky-800">
                          <span className="inline-flex items-center gap-1">
                            {msg.data.is_review_question_guardrail && <HelpCircle className="h-3 w-3 text-amber-600" />}
                            {msg.data.ai_label}
                          </span>
                          <button
                            type="button"
                            onClick={() =>
                              tutor.speakText(String(msg.data.answer || "").replace(/\*\*|\*/g, "").slice(0, 400), {
                                mode: "viseme",
                                bookId,
                                rate,
                              })
                            }
                            className="text-sky-700 hover:underline"
                          >
                            Nghe lại
                          </button>
                        </div>
                      )}
                      <div className="whitespace-pre-line text-slate-800 leading-relaxed">{msg.data?.answer}</div>
                      {msg.data?.citations?.length > 0 && (
                        <div className="flex flex-wrap gap-1 pt-1">
                          {msg.data.citations.map((c: any, ci: number) => (
                            <button
                              key={ci}
                              type="button"
                              onClick={() => onJumpToPage(c.pdf_page_index)}
                              className="rounded-md border border-sky-200 bg-sky-50 px-2 py-0.5 text-[10px] font-bold text-sky-900 hover:bg-sky-100"
                            >
                              {c.label}
                            </button>
                          ))}
                        </div>
                      )}
                    </div>
                  )}
                </div>
              ))
            )}
          </div>

          {/* Live Text + Voice Q&A Input Bar */}
          <form
            onSubmit={(e) => {
              e.preventDefault();
              handleAskLive();
            }}
            className="flex items-center gap-1.5 pt-2 border-t border-[var(--tlu-border)]"
          >
            <button
              type="button"
              onClick={toggleVoiceInput}
              title={voiceActive ? "Dừng micro" : "Hỏi bằng giọng nói tiếng Việt"}
              className={`rounded-lg border p-2 transition ${
                voiceActive
                  ? "border-red-400 bg-red-50 text-red-700 animate-pulse"
                  : "border-[var(--tlu-border)] text-slate-600 hover:bg-slate-50"
              }`}
            >
              {voiceActive ? <MicOff className="h-3.5 w-3.5" /> : <Mic className="h-3.5 w-3.5" />}
            </button>
            <input
              type="text"
              value={qaInput}
              onChange={(e) => setQaInput(e.target.value)}
              placeholder="Hỏi Minh Anh về trang này..."
              className="flex-1 rounded-lg border border-[var(--tlu-border)] bg-[var(--tlu-surface)] px-2.5 py-1.5 text-xs focus:border-[var(--tlu-primary)] focus:outline-none"
            />
            {(tutor.state === "speaking" || tutor.state === "explaining" || tutor.state === "preparing") && (
              <button
                type="button"
                onClick={handleStopReading}
                title="Dừng trợ giảng ngay"
                className="rounded-lg bg-red-600 p-2 text-white"
              >
                <Pause className="h-3.5 w-3.5" />
              </button>
            )}
            <button
              type="submit"
              disabled={aiLoading || !qaInput.trim()}
              className="rounded-lg bg-[var(--tlu-primary)] px-3 py-1.5 text-white hover:opacity-95 disabled:opacity-50"
            >
              <Send className="h-3.5 w-3.5" />
            </button>
          </form>
        </div>
      )}
    </div>
  );
};
