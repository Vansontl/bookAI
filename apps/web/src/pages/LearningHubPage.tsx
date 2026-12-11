import React, { useEffect, useMemo, useRef, useState } from "react";
import { Link, useSearchParams } from "react-router-dom";
import {
  ArrowDown,
  ArrowUp,
  BookOpen,
  Bot,
  CheckCircle2,
  HelpCircle,
  Layers,
  Lightbulb,
  Network,
  PenTool,
  RotateCw,
  Send,
  ShieldAlert,
  Sparkles,
  XCircle,
} from "lucide-react";
import { apiFetch } from "../lib/api";
import { useApp } from "../context/AppContext";
import { AuthGateCard } from "../components/AuthGateCard";
import { MindMapStudio } from "../components/MindMapStudio";
import { AiExamCoachPanel } from "../components/AiExamCoachPanel";

type HubTab = "review" | "ai_exam" | "mindmap" | "practice" | "flashcards" | "progress";

function deterministicShuffle<T>(arr: T[], seedStr: string): T[] {
  const out = [...arr];
  let h = 2166136261;
  for (let i = 0; i < seedStr.length; i++) {
    h ^= seedStr.charCodeAt(i);
    h = Math.imul(h, 16777619);
  }
  for (let i = out.length - 1; i > 0; i--) {
    h ^= i + 97;
    h = Math.imul(h, 16777619);
    const j = Math.abs(h) % (i + 1);
    [out[i], out[j]] = [out[j], out[i]];
  }
  // Ensure shuffled sequence is not identical to canonical order when length > 1
  if (out.length > 1 && out.every((v, idx) => v === arr[idx])) {
    [out[0], out[1]] = [out[1], out[0]];
  }
  return out;
}

export const LearningHubPage: React.FC = () => {
  const [searchParams, setSearchParams] = useSearchParams();
  const { user, authLoading, showToast } = useApp();

  const initialTab = (searchParams.get("tab") as HubTab) || "review";
  const initialChap = Math.max(1, parseInt(searchParams.get("chapter") || "1", 10) || 1);

  const [books, setBooks] = useState<any[]>([]);
  const [selectedBookId, setSelectedBookId] = useState<string>(searchParams.get("book") || "cong-nghe-xu-ly-nen-mong");
  const [tab, setTab] = useState<HubTab>(initialTab);

  // 44 Review Questions state
  const [reviewQuestions, setReviewQuestions] = useState<any[]>([]);
  const [chapterFilter, setChapterFilter] = useState<number>(initialChap);
  const [unlockedHintLevel, setUnlockedHintLevel] = useState<Record<string, number>>({});
  const [drafts, setDrafts] = useState<Record<string, string>>({});
  const [feedbackMap, setFeedbackMap] = useState<Record<string, any>>({});
  const [activeSketchQ, setActiveSketchQ] = useState<string | null>(null);
  const sketchCanvasRef = useRef<HTMLCanvasElement | null>(null);
  const drawingRef = useRef(false);
  const [sketchUrls, setSketchUrls] = useState<Record<string, string>>({});

  // Practice Quiz Bank state
  const [practiceQs, setPracticeQs] = useState<any[]>([]);
  const [practiceFilterType, setPracticeFilterType] = useState<string>("all");
  const [selectedAnswers, setSelectedAnswers] = useState<Record<string, any>>({});
  const [checkResults, setCheckResults] = useState<Record<string, any>>({});

  // Mind maps & Glossary Flashcards
  const [conceptMaps, setConceptMaps] = useState<any[]>([]);
  const [glossary, setGlossary] = useState<any[]>([]);
  const [cardIdx, setCardIdx] = useState<number>(0);
  const [cardFlipped, setCardFlipped] = useState<boolean>(false);
  const [knownTerms, setKnownTerms] = useState<Record<string, boolean>>({});

  // Analytics
  const [myAnalytics, setMyAnalytics] = useState<any>(null);

  useEffect(() => {
    const t = searchParams.get("tab") as HubTab | null;
    if (t && ["review", "ai_exam", "mindmap", "practice", "flashcards", "progress"].includes(t)) {
      setTab(t);
    }
    const ch = parseInt(searchParams.get("chapter") || "", 10);
    if (!isNaN(ch) && ch >= 1 && ch <= 6) {
      setChapterFilter(ch);
    }
  }, [searchParams]);

  useEffect(() => {
    apiFetch<{ items: any[] }>("/books")
      .then((res) => {
        setBooks(res.items);
        if (!searchParams.get("book") && res.items.length > 0) {
          setSelectedBookId(res.items[0].id);
        }
      })
      .catch(() => undefined);
  }, []);

  useEffect(() => {
    if (!selectedBookId || !user) return;
    Promise.all([
      apiFetch<{ items: any[] }>(`/learning/books/${selectedBookId}/review-questions`),
      apiFetch<{ items: any[] }>(`/learning/books/${selectedBookId}/practice-questions`),
      apiFetch<{ items: any[] }>(`/learning/books/${selectedBookId}/concept-maps`),
      apiFetch<{ items: any[] }>(`/learning/books/${selectedBookId}/glossary`),
    ])
      .then(([rq, pq, cm, gl]) => {
        setReviewQuestions(rq.items);
        setPracticeQs(pq.items);
        setConceptMaps(cm.items);
        setGlossary(gl.items);
        // Pre-seed shuffled sequence answers so students can reorder with Up/Down immediately
        const seqInit: Record<string, any> = {};
        for (const item of pq.items) {
          if (item.question_type === "sequence" && Array.isArray(item.options?.steps)) {
            seqInit[item.id] = deterministicShuffle(item.options.steps, item.id);
          }
        }
        setSelectedAnswers((prev) => ({ ...seqInit, ...prev }));
      })
      .catch(console.error);

    apiFetch("/learning/analytics/me").then(setMyAnalytics).catch(() => undefined);
  }, [selectedBookId, user]);

  const switchTab = (next: HubTab) => {
    setTab(next);
    setSearchParams({ book: selectedBookId, tab: next }, { replace: true });
  };

  const filteredRQs = useMemo(
    () => reviewQuestions.filter((q) => q.chapter_number === chapterFilter),
    [reviewQuestions, chapterFilter]
  );

  const filteredPractice = useMemo(
    () =>
      practiceFilterType === "all"
        ? practiceQs
        : practiceQs.filter((q) => q.question_type === practiceFilterType),
    [practiceQs, practiceFilterType]
  );

  const saveQuestionAnswer = async (qId: string, submit: boolean) => {
    try {
      const res = await apiFetch("/learning/responses", {
        method: "POST",
        body: JSON.stringify({
          target_type: "review_question",
          target_id: qId,
          draft_text: drafts[qId] || "",
          diagram_data_url: sketchUrls[qId] || undefined,
          is_submitted: submit,
        }),
      });
      setFeedbackMap({ ...feedbackMap, [qId]: { ...res.feedback, version_number: res.version_number } });
      showToast(submit ? `Đã nộp bài làm (Phiên bản v${res.version_number}).` : `Đã lưu bản nháp v${res.version_number}.`);
    } catch (err: any) {
      showToast(err.message);
    }
  };

  const checkPractice = async (pqId: string) => {
    try {
      const ans = selectedAnswers[pqId];
      if (ans === undefined || (typeof ans === "object" && !Array.isArray(ans) && Object.keys(ans).length === 0)) {
        showToast("Hãy chọn hoặc sắp xếp phương án trả lời trước khi kiểm tra.");
        return;
      }
      const res = await apiFetch(`/learning/practice-questions/${pqId}/check`, {
        method: "POST",
        body: JSON.stringify({ answer: ans }),
      });
      setCheckResults({ ...checkResults, [pqId]: res });
    } catch (err: any) {
      showToast(err.message);
    }
  };

  const moveSequenceStep = (pqId: string, idx: number, dir: -1 | 1) => {
    const cur: string[] = Array.isArray(selectedAnswers[pqId]) ? [...selectedAnswers[pqId]] : [];
    const targetIdx = idx + dir;
    if (targetIdx < 0 || targetIdx >= cur.length) return;
    [cur[idx], cur[targetIdx]] = [cur[targetIdx], cur[idx]];
    setSelectedAnswers({ ...selectedAnswers, [pqId]: cur });
  };

  if (authLoading) {
    return <div className="p-8 text-center text-sm text-slate-500">Đang tải không gian học tập & ôn thi...</div>;
  }

  if (!user) {
    return (
      <AuthGateCard
        title="Đăng nhập để mở Trung tâm Ôn thi AI & Sơ đồ Tư duy"
        description="Vui lòng đăng nhập tài khoản sinh viên hoặc giảng viên để luyện 44 câu hỏi gốc (gợi ý 3 cấp), hỏi đáp & thi thử cùng Trợ lý AI chuyên ngành, tạo sơ đồ tư duy cá nhân và lưu tiến độ."
      />
    );
  }

  const currentCard = glossary[cardIdx];

  return (
    <div className="min-h-screen bg-slate-50 py-6 px-4">
      <div className="mx-auto max-w-7xl space-y-5">
        {/* Header Bar */}
        <div className="flex flex-wrap items-center justify-between gap-4 rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
          <div>
            <h1 className="text-xl font-extrabold text-slate-900">
              Trung tâm Học tập, Trợ lý AI Ôn thi & Xưởng Sơ đồ Tư duy
            </h1>
            <p className="text-xs text-slate-500 mt-0.5">
              Kết hợp gợi ý Socratic 3 cấp độ cho câu hỏi gốc, Trợ lý AI hỏi đáp / vấn đáp / thi thử bấm giờ, tạo sơ đồ tư duy trực quan và thẻ ghi nhớ thuật ngữ.
            </p>
          </div>
          <select
            value={selectedBookId}
            onChange={(e) => setSelectedBookId(e.target.value)}
            className="rounded-xl border border-slate-200 bg-slate-50 px-3 py-2 text-xs font-bold text-slate-800"
          >
            {books.map((b) => (
              <option key={b.id} value={b.id}>
                {b.title}
              </option>
            ))}
          </select>
        </div>

        {/* Navigation Tabs */}
        <div className="flex flex-wrap gap-2 text-xs font-bold">
          {[
            { id: "review", label: `Câu hỏi cuối chương gốc (${reviewQuestions.length})`, icon: HelpCircle },
            { id: "ai_exam", label: "Trợ lý AI Hỏi đáp & Ôn thi", icon: Bot },
            { id: "mindmap", label: `Xưởng Sơ đồ tư duy (${conceptMaps.length} chương)`, icon: Network },
            { id: "practice", label: `Tự kiểm tra tương tác (${practiceQs.length})`, icon: Sparkles },
            { id: "flashcards", label: `Thẻ Thuật ngữ (${glossary.length})`, icon: Layers },
            { id: "progress", label: "Tiến độ cá nhân", icon: CheckCircle2 },
          ].map((t) => {
            const Icon = t.icon;
            return (
              <button
                key={t.id}
                type="button"
                onClick={() => switchTab(t.id as HubTab)}
                className={`inline-flex items-center gap-1.5 rounded-xl px-3.5 py-2.5 transition ${
                  tab === t.id ? "bg-[#0B4F8A] text-white shadow" : "bg-white border border-slate-200 text-slate-700 hover:bg-slate-50"
                }`}
              >
                <Icon className="h-4 w-4" />
                {t.label}
              </button>
            );
          })}
        </div>

        {/* TAB: AI EXAM-PREP COACH */}
        {tab === "ai_exam" && <AiExamCoachPanel bookId={selectedBookId} initialChapter={chapterFilter} />}

        {/* TAB: INTERACTIVE MIND MAP STUDIO */}
        {tab === "mindmap" && (
          <MindMapStudio bookId={selectedBookId} initialChapter={chapterFilter} systemMaps={conceptMaps} />
        )}

        {/* TAB: 44 VERBATIM REVIEW QUESTIONS WITH 3-LEVEL HINTS & SKETCH */}
        {tab === "review" && (
          <div className="space-y-4">
            <div className="flex flex-wrap items-center justify-between gap-2 rounded-xl border border-slate-200 bg-white p-3">
              <div className="flex flex-wrap gap-1.5 text-xs">
                {[1, 2, 3, 4, 5, 6].map((ch) => (
                  <button
                    key={ch}
                    type="button"
                    onClick={() => setChapterFilter(ch)}
                    className={`rounded-lg px-3 py-1.5 font-bold ${
                      chapterFilter === ch ? "bg-[#0B4F8A] text-white" : "bg-slate-100 text-slate-700 hover:bg-slate-200"
                    }`}
                  >
                    Chương {ch} ({reviewQuestions.filter((q) => q.chapter_number === ch).length})
                  </button>
                ))}
              </div>
              <div className="inline-flex items-center gap-1.5 text-[11px] font-semibold text-amber-800 bg-amber-50 border border-amber-200 px-3 py-1 rounded-full">
                <ShieldAlert className="h-3.5 w-3.5" /> Không cung cấp đáp án hoàn chỉnh
              </div>
            </div>

            <div className="space-y-4">
              {filteredRQs.map((q) => {
                const lvl = unlockedHintLevel[q.id] || 0;
                const fb = feedbackMap[q.id];
                return (
                  <div key={q.id} className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm space-y-4">
                    <div className="flex flex-wrap items-start justify-between gap-2">
                      <div>
                        <span className="text-[11px] font-bold text-sky-800 bg-sky-50 px-2.5 py-0.5 rounded-full">
                          Câu {q.order_in_chapter} • Chương {q.chapter_number} (Trang PDF {q.pdf_page_index})
                        </span>
                        <h3 className="text-sm font-bold text-slate-900 mt-2 leading-relaxed">{q.question_text}</h3>
                      </div>
                      <Link
                        to={`/books/${selectedBookId}/read?page=${q.pdf_page_index}`}
                        className="inline-flex items-center gap-1 rounded-lg border border-slate-200 px-2.5 py-1.5 text-xs font-semibold text-sky-700 hover:bg-sky-50 shrink-0"
                      >
                        <BookOpen className="h-3.5 w-3.5" /> Mở trang {q.pdf_page_index}
                      </Link>
                    </div>

                    <div className="space-y-2 rounded-xl bg-slate-50 p-3.5 border border-slate-200">
                      <div className="flex flex-wrap items-center gap-2 text-xs">
                        <span className="font-bold text-slate-700 flex items-center gap-1">
                          <Lightbulb className="h-3.5 w-3.5 text-amber-600" /> Gợi ý tư duy 3 cấp:
                        </span>
                        {[1, 2, 3].map((step) => (
                          <button
                            key={step}
                            type="button"
                            onClick={() => setUnlockedHintLevel({ ...unlockedHintLevel, [q.id]: step })}
                            className={`rounded-lg px-2.5 py-1 font-bold ${
                              lvl >= step ? "bg-amber-600 text-white" : "bg-white border border-slate-300 text-slate-700"
                            }`}
                          >
                            Cấp {step}
                          </button>
                        ))}
                      </div>
                      {lvl >= 1 && (
                        <div className="rounded-lg bg-white p-2.5 text-xs border border-amber-200">
                          <strong className="text-amber-800">Cấp 1 (Chỉ dẫn tài liệu):</strong> {q.hints.level_1}
                        </div>
                      )}
                      {lvl >= 2 && (
                        <div className="rounded-lg bg-white p-2.5 text-xs border border-amber-200">
                          <strong className="text-amber-800">Cấp 2 (Định hướng khía cạnh):</strong> {q.hints.level_2}
                        </div>
                      )}
                      {lvl >= 3 && (
                        <div className="rounded-lg bg-white p-2.5 text-xs border border-amber-200">
                          <strong className="text-amber-800">Cấp 3 (Khung lập luận / Trình tự):</strong> {q.hints.level_3}
                        </div>
                      )}
                    </div>

                    <div className="space-y-2.5">
                      <textarea
                        rows={3}
                        value={drafts[q.id] || ""}
                        onChange={(e) => setDrafts({ ...drafts, [q.id]: e.target.value })}
                        placeholder="Nhập bài trả lời tự luận của sinh viên (lưu từng phiên bản, nhận xét theo tiêu chí)..."
                        className="w-full rounded-xl border border-slate-200 p-2.5 text-xs focus:border-sky-500 focus:outline-none"
                      />
                      <div className="flex flex-wrap items-center gap-2">
                        <button
                          type="button"
                          onClick={() => setActiveSketchQ(q.id)}
                          className="inline-flex items-center gap-1 rounded-lg border border-slate-200 px-3 py-1.5 text-xs font-semibold text-slate-700 hover:bg-slate-50"
                        >
                          <PenTool className="h-3.5 w-3.5" /> Đính kèm sơ đồ tự vẽ
                        </button>
                        <button
                          type="button"
                          onClick={() => saveQuestionAnswer(q.id, false)}
                          className="rounded-lg border border-slate-300 px-3 py-1.5 text-xs font-bold text-slate-700 hover:bg-slate-50"
                        >
                          Lưu bản nháp
                        </button>
                        <button
                          type="button"
                          onClick={() => saveQuestionAnswer(q.id, true)}
                          className="inline-flex items-center gap-1 rounded-lg bg-[#0B4F8A] px-3 py-1.5 text-xs font-bold text-white hover:bg-sky-800"
                        >
                          <Send className="h-3.5 w-3.5" /> Nộp kiểm tra tiêu chí
                        </button>
                      </div>
                      {sketchUrls[q.id] && (
                        <img src={sketchUrls[q.id]} alt="Sơ đồ sinh viên" className="h-28 rounded border border-slate-200" />
                      )}
                      {fb && (
                        <div className="rounded-xl bg-sky-50 border border-sky-200 p-3 text-xs space-y-1">
                          <div className="font-bold text-sky-900">
                            Phiên bản v{fb.version_number} — {fb.completeness_label} ({fb.word_count} từ)
                          </div>
                          {fb.strengths?.map((s: string, i: number) => (
                            <div key={i} className="text-emerald-800">✓ {s}</div>
                          ))}
                          {fb.gaps_to_improve?.map((g: string, i: number) => (
                            <div key={i} className="text-amber-900">→ {g}</div>
                          ))}
                        </div>
                      )}
                    </div>
                  </div>
                );
              })}
            </div>
          </div>
        )}

        {/* TAB: SUPPLEMENTAL INTERACTIVE PRACTICE QUIZ BANK */}
        {tab === "practice" && (
          <div className="space-y-4">
            <div className="flex flex-wrap items-center justify-between gap-2 rounded-xl border border-slate-200 bg-white p-3 text-xs">
              <div className="flex flex-wrap gap-1.5">
                {[
                  ["all", "Tất cả dạng bài"],
                  ["mcq", "Trắc nghiệm"],
                  ["true_false", "Đúng / Sai"],
                  ["sequence", "Sắp xếp trình tự"],
                  ["matching", "Ghép cặp công nghệ"],
                  ["incident", "Xử lý sự cố"],
                ].map(([id, lbl]) => (
                  <button
                    key={id}
                    type="button"
                    onClick={() => setPracticeFilterType(id)}
                    className={`rounded-lg px-3 py-1.5 font-bold ${
                      practiceFilterType === id ? "bg-[#0B4F8A] text-white" : "bg-slate-100 text-slate-700"
                    }`}
                  >
                    {lbl}
                  </button>
                ))}
              </div>
              <span className="rounded bg-amber-100 px-2.5 py-1 font-bold text-amber-900">
                Ngân hàng bổ sung — Độc lập với câu hỏi giáo trình gốc
              </span>
            </div>

            <div className="space-y-4">
              {filteredPractice.map((pq, idx) => {
                const res = checkResults[pq.id];
                const cur = selectedAnswers[pq.id];
                const choices: string[] = Array.isArray(pq.options)
                  ? pq.options
                  : Array.isArray(pq.options?.choices)
                  ? pq.options.choices
                  : pq.question_type === "true_false"
                  ? ["Đúng", "Sai"]
                  : [];

                return (
                  <div key={pq.id} className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm space-y-3">
                    <div className="flex items-center justify-between text-[11px]">
                      <span className="rounded-full bg-sky-100 px-2.5 py-0.5 font-bold text-sky-800">
                        Bài {idx + 1} • Chương {pq.chapter_number} • {pq.question_type}
                      </span>
                      {pq.is_ai_generated && (
                        <span className="rounded bg-amber-100 px-2 py-0.5 font-bold text-amber-900">
                          AI hỗ trợ biên soạn ({pq.status})
                        </span>
                      )}
                    </div>
                    <h3 className="text-sm font-bold text-slate-900">{pq.prompt}</h3>

                    {/* MCQ / Incident / True-False Cards */}
                    {choices.length > 0 && (
                      <div className="grid sm:grid-cols-2 gap-2 text-xs">
                        {choices.map((opt: string) => (
                          <button
                            key={opt}
                            type="button"
                            onClick={() => setSelectedAnswers({ ...selectedAnswers, [pq.id]: opt })}
                            className={`text-left rounded-xl border p-3 transition ${
                              cur === opt
                                ? "border-[#0B4F8A] bg-sky-50 font-bold text-[#0B4F8A] ring-1 ring-sky-200"
                                : "border-slate-200 hover:bg-slate-50 text-slate-700"
                            }`}
                          >
                            {opt}
                          </button>
                        ))}
                      </div>
                    )}

                    {/* Interactive Step Sequence Ordering Widget */}
                    {pq.question_type === "sequence" && Array.isArray(cur) && (
                      <div className="space-y-1.5 text-xs">
                        <div className="text-[11px] font-semibold text-slate-500">
                          Dùng nút Lên (↑) / Xuống (↓) để sắp xếp các bước thi công theo đúng trình tự kỹ thuật:
                        </div>
                        {cur.map((stepText: string, sIdx: number) => (
                          <div
                            key={stepText}
                            className="flex items-center justify-between gap-2 rounded-xl border border-slate-200 bg-slate-50 px-3 py-2"
                          >
                            <span className="font-medium text-slate-800">
                              <strong className="text-sky-800 mr-1.5">Bước {sIdx + 1}:</strong>
                              {stepText}
                            </span>
                            <div className="flex items-center gap-1 shrink-0">
                              <button
                                type="button"
                                disabled={sIdx === 0}
                                onClick={() => moveSequenceStep(pq.id, sIdx, -1)}
                                className="rounded border border-slate-300 bg-white p-1 hover:bg-sky-50 disabled:opacity-30"
                                aria-label="Đưa bước lên"
                              >
                                <ArrowUp className="h-3.5 w-3.5" />
                              </button>
                              <button
                                type="button"
                                disabled={sIdx === cur.length - 1}
                                onClick={() => moveSequenceStep(pq.id, sIdx, 1)}
                                className="rounded border border-slate-300 bg-white p-1 hover:bg-sky-50 disabled:opacity-30"
                                aria-label="Đưa bước xuống"
                              >
                                <ArrowDown className="h-3.5 w-3.5" />
                              </button>
                            </div>
                          </div>
                        ))}
                      </div>
                    )}

                    {/* Interactive Pair Matching Dropdown Widget */}
                    {pq.question_type === "matching" && Array.isArray(pq.options?.pairs) && (
                      <div className="space-y-2 text-xs">
                        {(() => {
                          const rightOptions: string[] = deterministicShuffle(
                            pq.options.pairs.map((p: any) => String(p.right)),
                            pq.id
                          );
                          const currentMap: Record<string, string> = cur && typeof cur === "object" ? cur : {};
                          return pq.options.pairs.map((pair: any) => (
                            <div
                              key={pair.left}
                              className="grid sm:grid-cols-12 items-center gap-2 rounded-xl border border-slate-200 bg-slate-50 p-2.5"
                            >
                              <div className="sm:col-span-5 font-bold text-slate-800">{pair.left}</div>
                              <div className="sm:col-span-7">
                                <select
                                  value={currentMap[pair.left] || ""}
                                  onChange={(e) =>
                                    setSelectedAnswers({
                                      ...selectedAnswers,
                                      [pq.id]: { ...currentMap, [pair.left]: e.target.value },
                                    })
                                  }
                                  className="w-full rounded-lg border border-slate-300 bg-white px-2.5 py-1.5 font-medium"
                                >
                                  <option value="">-- Chọn đặc điểm / công dụng tương ứng --</option>
                                  {rightOptions.map((ro: string) => (
                                    <option key={ro} value={ro}>
                                      {ro}
                                    </option>
                                  ))}
                                </select>
                              </div>
                            </div>
                          ));
                        })()}
                      </div>
                    )}

                    <div className="flex items-center justify-between pt-1">
                      <span className="text-[11px] text-slate-500">Nguồn: {pq.source_ref}</span>
                      <button
                        type="button"
                        onClick={() => checkPractice(pq.id)}
                        className="rounded-xl bg-[#0B4F8A] px-4 py-1.5 text-xs font-bold text-white hover:bg-sky-800"
                      >
                        Kiểm tra đáp án
                      </button>
                    </div>

                    {res && (
                      <div
                        className={`rounded-xl border p-3 text-xs flex items-start gap-2 ${
                          res.correct
                            ? "bg-emerald-50 border-emerald-200 text-emerald-900"
                            : "bg-rose-50 border-rose-200 text-rose-900"
                        }`}
                      >
                        {res.correct ? (
                          <CheckCircle2 className="h-4 w-4 shrink-0 mt-0.5" />
                        ) : (
                          <XCircle className="h-4 w-4 shrink-0 mt-0.5" />
                        )}
                        <div>
                          <div className="font-bold">{res.correct ? "Chính xác!" : "Chưa đúng — hãy đối chiếu lại:"}</div>
                          <div>{res.explanation}</div>
                        </div>
                      </div>
                    )}
                  </div>
                );
              })}
            </div>
          </div>
        )}

        {/* TAB: BILINGUAL GLOSSARY FLASHCARDS */}
        {tab === "flashcards" && (
          <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm space-y-5">
            <div className="flex flex-wrap items-center justify-between gap-2">
              <div>
                <h2 className="text-base font-extrabold text-slate-900">
                  Thẻ Ghi nhớ Thuật ngữ Chuyên ngành ({glossary.length} thẻ)
                </h2>
                <p className="text-xs text-slate-500">
                  Kích vào thẻ để lật xem định nghĩa chuẩn theo giáo trình và giải thích dễ nhớ. Đã thuộc:{" "}
                  <strong>{Object.values(knownTerms).filter(Boolean).length}</strong> / {glossary.length}
                </p>
              </div>
              <div className="text-xs font-mono text-slate-500">
                Thẻ {cardIdx + 1} / {Math.max(1, glossary.length)}
              </div>
            </div>

            {currentCard ? (
              <div className="mx-auto max-w-2xl space-y-4">
                <div
                  onClick={() => setCardFlipped(!cardFlipped)}
                  className="cursor-pointer rounded-2xl border-2 border-sky-200 bg-gradient-to-br from-white to-sky-50 p-8 min-h-[230px] shadow-md hover:shadow-lg transition flex flex-col items-center justify-center text-center space-y-3"
                >
                  {!cardFlipped ? (
                    <>
                      <span className="rounded-full bg-sky-100 px-3 py-0.5 text-[11px] font-bold text-sky-800">
                        Thuật ngữ Địa kỹ thuật – Nền móng
                      </span>
                      <div className="text-2xl font-extrabold text-slate-900">{currentCard.term_vi}</div>
                      {currentCard.term_en && (
                        <div className="text-sm font-semibold text-sky-700">{currentCard.term_en}</div>
                      )}
                      <div className="pt-2 inline-flex items-center gap-1 text-xs text-slate-400">
                        <RotateCw className="h-3.5 w-3.5" /> Kích để lật xem định nghĩa
                      </div>
                    </>
                  ) : (
                    <>
                      <span className="rounded-full bg-emerald-100 px-3 py-0.5 text-[11px] font-bold text-emerald-800">
                        Định nghĩa & Bản chất
                      </span>
                      <p className="text-sm font-semibold text-slate-800 leading-relaxed">{currentCard.definition_vi}</p>
                      {currentCard.simple_explanation && (
                        <p className="text-xs text-sky-800 bg-white/80 rounded-xl p-2.5 border border-sky-100">
                          <strong>Hiểu nhanh:</strong> {currentCard.simple_explanation}
                        </p>
                      )}
                      {currentCard.pdf_page_index && (
                        <Link
                          to={`/books/${selectedBookId}/read?page=${currentCard.pdf_page_index}`}
                          onClick={(e) => e.stopPropagation()}
                          className="text-xs font-bold text-sky-700 hover:underline"
                        >
                          Mở trang PDF {currentCard.pdf_page_index} trong sách →
                        </Link>
                      )}
                    </>
                  )}
                </div>

                <div className="flex flex-wrap items-center justify-between gap-2 text-xs">
                  <button
                    type="button"
                    onClick={() => {
                      setCardFlipped(false);
                      setCardIdx((i) => (i <= 0 ? glossary.length - 1 : i - 1));
                    }}
                    className="rounded-xl border border-slate-200 px-4 py-2 font-bold text-slate-700 hover:bg-slate-50"
                  >
                    ← Thẻ trước
                  </button>
                  <button
                    type="button"
                    onClick={() =>
                      setKnownTerms({ ...knownTerms, [currentCard.id]: !knownTerms[currentCard.id] })
                    }
                    className={`rounded-xl px-4 py-2 font-bold ${
                      knownTerms[currentCard.id]
                        ? "bg-emerald-600 text-white"
                        : "border border-emerald-300 bg-emerald-50 text-emerald-800"
                    }`}
                  >
                    {knownTerms[currentCard.id] ? "✓ Đã thuộc thuật ngữ này" : "Đánh dấu Đã thuộc"}
                  </button>
                  <button
                    type="button"
                    onClick={() => {
                      setCardFlipped(false);
                      setCardIdx((i) => (i + 1) % glossary.length);
                    }}
                    className="rounded-xl bg-[#0B4F8A] px-4 py-2 font-bold text-white hover:bg-sky-800"
                  >
                    Thẻ tiếp theo →
                  </button>
                </div>
              </div>
            ) : (
              <p className="text-xs text-slate-500">Chưa có thuật ngữ cho giáo trình này.</p>
            )}
          </div>
        )}

        {/* TAB: PERSONAL PROGRESS & ANALYTICS */}
        {tab === "progress" && (
          <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm space-y-4">
            <h2 className="text-base font-extrabold text-slate-900">Tiến độ học tập cá nhân thực tế</h2>
            {myAnalytics ? (
              <div className="grid sm:grid-cols-5 gap-4 text-xs">
                <div className="rounded-xl border border-sky-200 bg-sky-50 p-4">
                  <div className="text-slate-600">Tiến độ đọc giáo trình</div>
                  <div className="text-2xl font-extrabold text-[#0B4F8A] mt-1">
                    {myAnalytics.reading_progress?.[0]?.completion_pct ?? 0}%
                  </div>
                </div>
                <div className="rounded-xl border border-slate-200 bg-slate-50 p-4">
                  <div className="text-slate-600">Số trang đánh dấu</div>
                  <div className="text-2xl font-extrabold text-slate-900 mt-1">{myAnalytics.bookmarks_count}</div>
                </div>
                <div className="rounded-xl border border-slate-200 bg-slate-50 p-4">
                  <div className="text-slate-600">Số ghi chú học tập</div>
                  <div className="text-2xl font-extrabold text-slate-900 mt-1">{myAnalytics.annotations_count}</div>
                </div>
                <div className="rounded-xl border border-slate-200 bg-slate-50 p-4">
                  <div className="text-slate-600">Câu hỏi đã luyện</div>
                  <div className="text-2xl font-extrabold text-emerald-700 mt-1">{myAnalytics.questions_answered_count}</div>
                </div>
                <div className="rounded-xl border border-indigo-200 bg-indigo-50 p-4">
                  <div className="text-slate-600">Sơ đồ tư duy đã lưu</div>
                  <div className="text-2xl font-extrabold text-indigo-800 mt-1">{myAnalytics.mindmaps_created_count ?? 0}</div>
                </div>
              </div>
            ) : (
              <div className="text-xs text-slate-500">Đang tải số liệu tiến độ...</div>
            )}
          </div>
        )}
      </div>

      {/* Student Diagram Sketch Pad Modal */}
      {activeSketchQ && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-slate-900/60 p-4">
          <div className="w-full max-w-lg rounded-2xl bg-white p-5 space-y-3 shadow-2xl">
            <h3 className="text-sm font-bold text-slate-900">Vẽ sơ đồ nguyên lý đính kèm bài làm</h3>
            <canvas
              ref={sketchCanvasRef}
              width={460}
              height={260}
              onMouseDown={(e) => {
                drawingRef.current = true;
                const ctx = sketchCanvasRef.current?.getContext("2d");
                const rect = e.currentTarget.getBoundingClientRect();
                if (ctx) {
                  ctx.strokeStyle = "#0B4F8A";
                  ctx.lineWidth = 2.5;
                  ctx.beginPath();
                  ctx.moveTo(e.clientX - rect.left, e.clientY - rect.top);
                }
              }}
              onMouseMove={(e) => {
                if (!drawingRef.current) return;
                const ctx = sketchCanvasRef.current?.getContext("2d");
                const rect = e.currentTarget.getBoundingClientRect();
                if (ctx) {
                  ctx.lineTo(e.clientX - rect.left, e.clientY - rect.top);
                  ctx.stroke();
                }
              }}
              onMouseUp={() => {
                drawingRef.current = false;
              }}
              className="w-full rounded-xl border border-slate-300 bg-slate-50 cursor-crosshair"
            />
            <div className="flex justify-end gap-2 text-xs">
              <button
                type="button"
                onClick={() => setActiveSketchQ(null)}
                className="rounded-lg border border-slate-200 px-3 py-1.5 font-semibold"
              >
                Hủy
              </button>
              <button
                type="button"
                onClick={() => {
                  if (sketchCanvasRef.current && activeSketchQ) {
                    setSketchUrls({ ...sketchUrls, [activeSketchQ]: sketchCanvasRef.current.toDataURL("image/png") });
                  }
                  setActiveSketchQ(null);
                }}
                className="rounded-lg bg-[#0B4F8A] px-3 py-1.5 font-bold text-white"
              >
                Đính kèm sơ đồ
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};
