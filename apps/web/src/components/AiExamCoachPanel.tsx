import React, { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import {
  Award,
  BookOpen,
  Bot,
  Boxes,
  CheckCircle2,
  Clock,
  MessageSquare,
  Mic,
  RefreshCw,
  Send,
  ShieldAlert,
  Sparkles,
  Volume2,
  XCircle,
} from "lucide-react";
import { apiFetch } from "../lib/api";
import { useApp } from "../context/AppContext";
import { AvatarPanel } from "./ui";
import { useAvatarTutor } from "../hooks/useAvatarTutor";

interface AiExamCoachPanelProps {
  bookId: string;
  initialChapter?: number;
}

const CHAPTER_EXAM_PROMPTS: Record<number, string[]> = {
  0: [
    "So sánh phạm vi áp dụng của móng nông và móng cọc sâu",
    "Phân biệt cố kết bấc thấm gia tải trước và cố kết chân không",
    "Trình tự 5 bước thi công cọc khoan nhồi và lưu ý ống Tremie",
    "Nguyên lý màn chống thấm khoan phụt dưới đập thủy lợi",
    "Các nguy cơ mất ổn định hố móng đào sâu trong đô thị",
  ],
  1: [
    "Cấu tạo 3 pha của đất ảnh hưởng thế nào đến sức chịu tải?",
    "Phân biệt nền đất yếu và nền thấm trong xây dựng công trình",
    "Khi nào lựa chọn móng đơn, móng băng, móng bè hay móng cọc?",
  ],
  2: [
    "Nguyên lý làm việc của bấc thấm PVD kết hợp đắp gia tải trước",
    "So sánh cọc xi măng đất khoan trộn sâu (DSM) và phụt vữa cao áp (Jet Grouting)",
    "Điều kiện áp dụng đầm nện sâu, cọc cát và cọc tre/cọc tràm",
  ],
  3: [
    "Cấu tạo ống măng séc và tampon kép trong khoan phụt nền cát sỏi",
    "Phân biệt phụt vữa từ trên xuống và từ dưới lên trong nền đá nứt nẻ",
    "Quy trình thi công tường hào bentonite chống thấm",
  ],
  4: [
    "So sánh hạ cọc BTCT đúc sẵn bằng phương pháp đóng búa và ép tĩnh",
    "Nguyên nhân sự cố sập thành, thắt cổ cọc khoan nhồi và cách phòng ngừa",
    "Các phương pháp kiểm tra chất lượng cọc khoan nhồi sau thi công",
  ],
  5: [
    "So sánh tường cừ thép Larsen, tường barrette và hệ giằng chống / neo đất",
    "Các biện pháp hạ mực nước ngầm và chống bùng đáy hố móng",
  ],
  6: [
    "Vai trò của BIM 4D và hệ thống cảm biến IoT quan trắc lún nghiêng hố móng",
    "Liên kết giữa phân tích số địa kỹ thuật và Digital Twin công trường",
  ],
};

export const AiExamCoachPanel: React.FC<AiExamCoachPanelProps> = ({ bookId, initialChapter }) => {
  const { branding, showToast } = useApp();
  const tutor = useAvatarTutor("sidebar");
  const [subMode, setSubMode] = useState<"qa" | "oral" | "mock">("qa");

  // 1. Q&A Tutor State
  const [qaChapter, setQaChapter] = useState<number>(initialChapter || 0);
  const [qaStyle, setQaStyle] = useState<string>("exam_prep");
  const [qaInput, setQaInput] = useState<string>("");
  const [qaLoading, setQaLoading] = useState<boolean>(false);
  const [qaHistory, setQaHistory] = useState<any[]>([]);

  // 2. Interactive Oral Exam (Viva) State
  const [oralChapter, setOralChapter] = useState<number>(initialChapter || 1);
  const [oralPrompt, setOralPrompt] = useState<any>(null);
  const [oralAnswer, setOralAnswer] = useState<string>("");
  const [oralEval, setOralEval] = useState<any>(null);
  const [oralLoading, setOralLoading] = useState<boolean>(false);

  // 3. Timed Mock Exam State
  const [mockChapter, setMockChapter] = useState<number>(0); // 0 = all chapters
  const [mockCount, setMockCount] = useState<number>(10);
  const [mockMinutes, setMockMinutes] = useState<number>(10);
  const [mockItems, setMockItems] = useState<any[]>([]);
  const [mockAnswers, setMockAnswers] = useState<Record<string, number>>({});
  const [mockSubmitted, setMockSubmitted] = useState<boolean>(false);
  const [secondsLeft, setSecondsLeft] = useState<number>(0);
  const [mockLoading, setMockLoading] = useState<boolean>(false);

  // Countdown timer for active mock exam
  useEffect(() => {
    if (mockItems.length === 0 || mockSubmitted || secondsLeft <= 0) return;
    const t = setInterval(() => {
      setSecondsLeft((s) => {
        if (s <= 1) {
          setMockSubmitted(true);
          return 0;
        }
        return s - 1;
      });
    }, 1000);
    return () => clearInterval(t);
  }, [mockItems.length, mockSubmitted, secondsLeft]);

  const askExamTutor = async (customText?: string) => {
    const q = (customText ?? qaInput).trim();
    if (!q || !bookId) return;
    setQaLoading(true);
    setQaHistory((prev) => [...prev, { role: "user", text: q }]);
    if (!customText) setQaInput("");
    try {
      const resp = await apiFetch<any>("/learning/assistant/query", {
        method: "POST",
        body: JSON.stringify({
          book_id: bookId,
          query: q,
          chapter_number: qaChapter > 0 ? qaChapter : undefined,
          learning_mode: qaStyle,
        }),
      });
      setQaHistory((prev) => [...prev, { role: "assistant", data: resp }]);
    } catch (err: any) {
      setQaHistory((prev) => [...prev, { role: "error", text: err.message }]);
    } finally {
      setQaLoading(false);
    }
  };

  const fetchNewOralPrompt = async () => {
    setOralLoading(true);
    setOralEval(null);
    setOralAnswer("");
    try {
      const res = await apiFetch<any>(`/learning/books/${bookId}/exam-coach/oral-prompt`, {
        method: "POST",
        body: JSON.stringify({ chapter_number: oralChapter > 0 ? oralChapter : null }),
      });
      setOralPrompt(res);
      if (res?.oral_question) {
        tutor.speakText(String(res.oral_question), { mode: "viseme", bookId, speakingState: "questioning" }).catch(() => undefined);
      }
    } catch (err: any) {
      showToast(err.message);
    } finally {
      setOralLoading(false);
    }
  };

  const submitOralAnswer = async () => {
    if (!oralPrompt || !oralAnswer.trim()) {
      showToast("Hãy nhập phần trình bày vấn đáp của bạn trước khi chấm.");
      return;
    }
    setOralLoading(true);
    try {
      const res = await apiFetch<any>(`/learning/books/${bookId}/exam-coach/oral-evaluate`, {
        method: "POST",
        body: JSON.stringify({
          topic_title: oralPrompt.topic_title,
          chapter_number: oralPrompt.chapter_number,
          source_page: oralPrompt.source_page,
          key_terms: oralPrompt.key_terms || [],
          student_answer: oralAnswer,
        }),
      });
      setOralEval(res);
      if (res?.verdict_label) {
        const spokenSummary = `Kết quả luyện vấn đáp đạt ${res.score_10} trên 10 điểm. ${res.verdict_label}. ${
          res.missing_dimensions?.length ? "Bạn cần bổ sung thêm: " + res.missing_dimensions.slice(0, 2).join(", ") : "Bạn đã bao quát tốt các luận điểm chính."
        }`;
        tutor.speakText(spokenSummary, { mode: "viseme", bookId, speakingState: "explaining" }).catch(() => undefined);
      }
    } catch (err: any) {
      showToast(err.message);
    } finally {
      setOralLoading(false);
    }
  };

  const startMockExam = async () => {
    setMockLoading(true);
    try {
      const res = await apiFetch<any>(`/learning/books/${bookId}/exam-coach/generate-quiz`, {
        method: "POST",
        body: JSON.stringify({
          chapter_number: mockChapter > 0 ? mockChapter : null,
          count: mockCount,
        }),
      });
      setMockItems(res.items || []);
      setMockAnswers({});
      setMockSubmitted(false);
      setSecondsLeft(mockMinutes * 60);
    } catch (err: any) {
      showToast(err.message);
    } finally {
      setMockLoading(false);
    }
  };

  const mockCorrectCount = mockItems.reduce(
    (acc, it) => acc + (mockAnswers[it.id] === it.answer_index ? 1 : 0),
    0
  );

  const quickPrompts = CHAPTER_EXAM_PROMPTS[qaChapter] || CHAPTER_EXAM_PROMPTS[0];

  return (
    <div className="space-y-4">
      {/* Mode Switcher Header */}
      <div className="rounded-2xl border border-slate-200 bg-white p-4 shadow-sm flex flex-wrap items-center justify-between gap-3">
        <div>
          <div className="inline-flex items-center gap-1.5 rounded-full bg-sky-50 border border-sky-200 px-2.5 py-0.5 text-[11px] font-bold text-sky-800">
            <Bot className="h-3.5 w-3.5" /> Trợ lý AI Ôn thi Chuyên ngành ({branding.ai_mode})
          </div>
          <h2 className="text-base font-extrabold text-slate-900 mt-1">
            Hỏi đáp Kiến thức, Luyện Vấn đáp & Thi thử Bấm giờ bám sát Giáo trình
          </h2>
        </div>

        <div className="flex flex-wrap gap-1.5 text-xs font-bold">
          {[
            { id: "qa", label: "Hỏi đáp Ôn thi", icon: MessageSquare },
            { id: "oral", label: "Luyện Vấn đáp (Viva)", icon: Mic },
            { id: "mock", label: "Đề Thi thử Bấm giờ", icon: Clock },
          ].map((m) => {
            const Icon = m.icon;
            return (
              <button
                key={m.id}
                type="button"
                onClick={() => {
                  setSubMode(m.id as any);
                  if (m.id === "oral" && !oralPrompt) fetchNewOralPrompt();
                }}
                className={`inline-flex items-center gap-1.5 rounded-xl px-3.5 py-2 transition ${
                  subMode === m.id ? "bg-[#0B4F8A] text-white shadow" : "bg-slate-100 text-slate-700 hover:bg-slate-200"
                }`}
              >
                <Icon className="h-3.5 w-3.5" />
                {m.label}
              </button>
            );
          })}
        </div>
      </div>

      {/* SUB-MODE 1: AI EXAM Q&A TUTOR */}
      {subMode === "qa" && (
        <div className="grid gap-4 lg:grid-cols-12">
          <aside className="lg:col-span-4 rounded-2xl border border-slate-200 bg-white p-4 shadow-sm space-y-3.5 h-fit text-xs">
            <h3 className="text-sm font-extrabold text-slate-900">Cấu hình Phiên Hỏi đáp Ôn thi</h3>
            <div>
              <label className="block font-bold text-slate-700 mb-1">Phạm vi chương cần ôn</label>
              <select
                value={qaChapter}
                onChange={(e) => setQaChapter(parseInt(e.target.value, 10))}
                className="w-full rounded-xl border border-slate-200 px-3 py-2 font-semibold"
              >
                <option value={0}>Toàn bộ giáo trình (6 chương)</option>
                <option value={1}>Chương 1 – Những vấn đề chung</option>
                <option value={2}>Chương 2 – Xử lý nền đất yếu</option>
                <option value={3}>Chương 3 – Xử lý nền thấm</option>
                <option value={4}>Chương 4 – Thi công móng cọc</option>
                <option value={5}>Chương 5 – Bảo vệ hố móng</option>
                <option value={6}>Chương 6 – BIM 4D & IoT</option>
              </select>
            </div>
            <div>
              <label className="block font-bold text-slate-700 mb-1">Phương pháp giải thích</label>
              <select
                value={qaStyle}
                onChange={(e) => setQaStyle(e.target.value)}
                className="w-full rounded-xl border border-slate-200 px-3 py-2 font-semibold"
              >
                <option value="exam_prep">Ôn tập trọng tâm trước kỳ thi (Kèm câu tự kiểm tra)</option>
                <option value="quick">Tóm tắt nhanh dễ nhớ</option>
                <option value="deep">Phân tích chuyên sâu nguyên lý & điều kiện</option>
                <option value="case_study">Liên hệ sự cố & thực tế công trường</option>
              </select>
            </div>

            <div className="space-y-1.5 pt-1 border-t border-slate-100">
              <div className="font-bold text-slate-700 flex items-center gap-1">
                <Sparkles className="h-3.5 w-3.5 text-amber-500" /> Chủ đề ôn thi trọng tâm (kích để hỏi ngay):
              </div>
              <div className="space-y-1.5">
                {quickPrompts.map((p) => (
                  <button
                    key={p}
                    type="button"
                    onClick={() => askExamTutor(p)}
                    className="w-full text-left rounded-xl border border-slate-200 bg-slate-50 px-3 py-2 font-medium text-slate-700 hover:bg-sky-50 hover:border-sky-300 transition"
                  >
                    {p}
                  </button>
                ))}
              </div>
            </div>

            <div className="rounded-xl bg-amber-50 border border-amber-200 p-3 text-[11px] text-amber-900 flex items-start gap-2">
              <ShieldAlert className="h-4 w-4 text-amber-600 shrink-0 mt-0.5" />
              <span>
                Mọi câu trả lời đều dẫn nguồn số trang PDF thực tế. Đối với 44 câu hỏi cuối chương gốc, Trợ lý sẽ hướng dẫn gợi ý 3 cấp độ chứ không chép sẵn bài giải.
              </span>
            </div>
          </aside>

          <div className="lg:col-span-8 rounded-2xl border border-slate-200 bg-white p-4 shadow-sm flex flex-col min-h-[520px]">
            <div className="flex-1 overflow-y-auto space-y-3 pr-1 max-h-[460px]">
              {qaHistory.length === 0 ? (
                <div className="h-full flex flex-col items-center justify-center text-center p-8 text-xs text-slate-500 space-y-2">
                  <Bot className="h-10 w-10 text-sky-700 opacity-80" />
                  <div className="text-sm font-bold text-slate-800">
                    Đặt câu hỏi bất kỳ để ôn tập môn Công nghệ xử lý nền móng
                  </div>
                  <p className="max-w-md">
                    Ví dụ: hỏi định nghĩa thuật ngữ, so sánh hai công nghệ xử lý nền, trình tự thi công, cách kiểm tra nghiệm thu hoặc phân tích nguyên nhân sự cố công trường.
                  </p>
                </div>
              ) : (
                qaHistory.map((m, idx) => (
                  <div
                    key={idx}
                    className={`rounded-2xl p-3.5 text-xs ${
                      m.role === "user"
                        ? "bg-[#0B4F8A] text-white ml-12"
                        : m.role === "error"
                        ? "bg-rose-50 text-rose-800 border border-rose-200"
                        : "bg-slate-50 border border-slate-200 text-slate-800 mr-4"
                    }`}
                  >
                    {m.role === "user" && <div className="font-semibold">{m.text}</div>}
                    {m.role === "error" && <div>{m.text}</div>}
                    {m.role === "assistant" && m.data && (
                      <div className="space-y-2.5">
                        {m.data.ai_label && (
                          <div className="text-[10px] font-bold uppercase tracking-wider text-sky-700">
                            {m.data.ai_label}
                          </div>
                        )}
                        <div className="whitespace-pre-line leading-relaxed text-[13px]">{m.data.answer}</div>

                        {m.data.citations?.length > 0 && (
                          <div className="flex flex-wrap items-center gap-1.5 pt-1">
                            <span className="text-[11px] font-bold text-slate-500">Nguồn đối chiếu:</span>
                            {m.data.citations.map((c: any, ci: number) => (
                              <Link
                                key={ci}
                                to={`/books/${bookId}/read?page=${c.pdf_page_index}`}
                                className="inline-flex items-center gap-1 rounded-lg bg-white border border-sky-200 px-2.5 py-1 text-[11px] font-bold text-sky-800 hover:bg-sky-100"
                              >
                                <BookOpen className="h-3 w-3" /> {c.label || `Trang PDF ${c.pdf_page_index}`}
                              </Link>
                            ))}
                          </div>
                        )}

                        {m.data.related_simulations?.length > 0 && (
                          <div className="flex flex-wrap items-center gap-1.5">
                            <span className="text-[11px] font-bold text-slate-500">Quan sát trực quan:</span>
                            {m.data.related_simulations.map((s: any) => (
                              <Link
                                key={s.slug}
                                to={`/lab?sim=${s.slug}`}
                                className="inline-flex items-center gap-1 rounded-lg bg-indigo-50 border border-indigo-200 px-2.5 py-1 text-[11px] font-bold text-indigo-800 hover:bg-indigo-100"
                              >
                                <Boxes className="h-3 w-3" /> {s.title}
                              </Link>
                            ))}
                          </div>
                        )}

                        {m.data.suggestions?.length > 0 && (
                          <div className="flex flex-wrap gap-1.5 pt-2 border-t border-slate-200">
                            {m.data.suggestions.map((sg: string, si: number) => (
                              <button
                                key={si}
                                type="button"
                                onClick={() => askExamTutor(sg)}
                                className="rounded-full bg-white border border-slate-200 px-2.5 py-1 text-[11px] font-semibold text-slate-700 hover:bg-sky-50"
                              >
                                → {sg}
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

            <form
              onSubmit={(e) => {
                e.preventDefault();
                askExamTutor();
              }}
              className="mt-3 flex gap-2 border-t border-slate-200 pt-3"
            >
              <input
                type="text"
                value={qaInput}
                onChange={(e) => setQaInput(e.target.value)}
                placeholder="Nhập câu hỏi ôn thi (VD: So sánh cọc ép và cọc đóng, nguyên lý bấc thấm, kiểm tra cọc khoan nhồi...)"
                className="flex-1 rounded-xl border border-slate-300 px-3.5 py-2.5 text-xs sm:text-sm focus:border-sky-600 focus:outline-none"
              />
              <button
                type="submit"
                disabled={qaLoading}
                className="inline-flex items-center gap-1.5 rounded-xl bg-[#0B4F8A] px-4 py-2.5 text-xs font-bold text-white shadow hover:bg-sky-800 disabled:opacity-50"
              >
                <Send className="h-3.5 w-3.5" />
                {qaLoading ? "Đang tra..." : "Hỏi AI"}
              </button>
            </form>
          </div>
        </div>
      )}

      {/* SUB-MODE 2: INTERACTIVE VIVA / ORAL EXAM COACH */}
      {subMode === "oral" && (
        <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm space-y-4 text-xs">
          <div className="flex flex-wrap items-center justify-between gap-2 border-b border-slate-100 pb-3">
            <div className="flex items-center gap-2">
              <span className="font-bold text-slate-700">Chọn chương luyện vấn đáp:</span>
              <select
                value={oralChapter}
                onChange={(e) => setOralChapter(parseInt(e.target.value, 10))}
                className="rounded-lg border border-slate-200 px-2.5 py-1.5 font-bold"
              >
                {[1, 2, 3, 4, 5, 6].map((c) => (
                  <option key={c} value={c}>
                    Chương {c}
                  </option>
                ))}
              </select>
            </div>
            <button
              type="button"
              disabled={oralLoading}
              onClick={fetchNewOralPrompt}
              className="inline-flex items-center gap-1.5 rounded-xl bg-[#0B4F8A] px-4 py-2 font-bold text-white hover:bg-sky-800 disabled:opacity-50"
            >
              <RefreshCw className="h-3.5 w-3.5" /> Đổi câu hỏi vấn đáp khác
            </button>
          </div>

          {oralPrompt && (
            <div className="space-y-4">
              <div className="grid gap-4 lg:grid-cols-12 items-start">
                <div className="lg:col-span-5">
                  <AvatarPanel
                    avatarName="Minh Anh"
                    state={tutor.state}
                    placement={tutor.placement}
                    onChangePlacement={tutor.setPlacement}
                    subtitle={tutor.subtitle}
                    onInterrupt={tutor.interrupt}
                    videoARef={tutor.videoARef}
                    videoBRef={tutor.videoBRef}
                    canvasRef={tutor.canvasRef}
                    prerenderedVideoUrl={tutor.prerenderedUrl}
                    onPrerenderEnded={tutor.handlePrerenderEnded}
                  />
                </div>
                <div className="lg:col-span-7 space-y-3">
                  <div className="rounded-xl bg-sky-50 border border-sky-200 p-4 space-y-2">
                    <div className="flex flex-wrap items-center justify-between gap-2">
                      <span className="rounded-full bg-[#0B4F8A] px-2.5 py-0.5 text-[10px] font-bold text-white">
                        Chủ đề: {oralPrompt.topic_title}
                      </span>
                      <div className="flex items-center gap-2">
                        <button
                          type="button"
                          onClick={() =>
                            tutor.speakText(String(oralPrompt.oral_question || ""), {
                              mode: "viseme",
                              bookId,
                              speakingState: "questioning",
                            })
                          }
                          className="inline-flex items-center gap-1 rounded-lg border border-sky-300 bg-white px-2 py-0.5 font-bold text-sky-900 hover:bg-sky-100"
                        >
                          <Volume2 className="h-3 w-3" /> Nghe hỏi lại
                        </button>
                        <Link
                          to={`/books/${bookId}/read?page=${oralPrompt.source_page}`}
                          className="font-bold text-sky-800 hover:underline flex items-center gap-1"
                        >
                          <BookOpen className="h-3.5 w-3.5" /> Tài liệu trang {oralPrompt.source_page}
                        </Link>
                      </div>
                    </div>
                    <p className="text-sm font-bold text-slate-900 leading-relaxed">{oralPrompt.oral_question}</p>
                    <div className="flex flex-wrap gap-1.5 pt-1">
                      {(oralPrompt.expected_dimensions || []).map((d: string, i: number) => (
                        <span key={i} className="rounded-md bg-white border border-sky-200 px-2 py-0.5 text-[11px] text-slate-700">
                          ✓ {d}
                        </span>
                      ))}
                    </div>
                  </div>

                  <textarea
                    rows={5}
                    value={oralAnswer}
                    onChange={(e) => setOralAnswer(e.target.value)}
                    placeholder="Trình bày câu trả lời vấn đáp bằng lời hiểu của bạn (nêu nguyên lý, phạm vi địa chất áp dụng, quy trình/thiết bị và chỉ tiêu nghiệm thu)..."
                    className="w-full rounded-xl border border-slate-300 p-3 text-xs sm:text-sm focus:border-sky-600 focus:outline-none"
                  />

                  <button
                    type="button"
                    disabled={oralLoading}
                    onClick={submitOralAnswer}
                    className="inline-flex items-center gap-1.5 rounded-xl bg-emerald-600 px-5 py-2.5 font-bold text-white shadow hover:bg-emerald-700 disabled:opacity-50"
                  >
                    <Award className="h-4 w-4" /> Chấm & Nhận Phản biện Vấn đáp
                  </button>
                </div>
              </div>

              {oralEval && (
                <div className="rounded-2xl border border-emerald-200 bg-emerald-50/50 p-4 space-y-3">
                  <div className="flex flex-wrap items-center justify-between gap-2">
                    <div>
                      <div className="text-sm font-extrabold text-slate-900">
                        Kết quả tự luyện: <span className="text-emerald-700">{oralEval.score_10} / 10</span> — {oralEval.verdict_label}
                      </div>
                      <div className="text-[11px] text-slate-500">{oralEval.score_disclaimer}</div>
                    </div>
                    <span className="rounded-lg bg-white border px-2.5 py-1 font-mono">{oralEval.word_count} từ</span>
                  </div>

                  <div className="grid md:grid-cols-2 gap-3">
                    <div className="rounded-xl bg-white p-3 border border-emerald-200 space-y-1">
                      <div className="font-bold text-emerald-800">Các khía cạnh đã trình bày tốt:</div>
                      {oralEval.matched_dimensions?.length ? (
                        oralEval.matched_dimensions.map((d: string) => <div key={d}>✓ {d}</div>)
                      ) : (
                        <div className="text-slate-500">Chưa nhận diện rõ luận điểm kỹ thuật.</div>
                      )}
                    </div>
                    <div className="rounded-xl bg-white p-3 border border-amber-200 space-y-1">
                      <div className="font-bold text-amber-800">Khía cạnh cần bổ sung khi đi thi:</div>
                      {oralEval.missing_dimensions?.length ? (
                        oralEval.missing_dimensions.map((d: string) => <div key={d}>→ {d}</div>)
                      ) : (
                        <div className="text-emerald-700">Đã bao quát đủ 4 nhóm tiêu chí!</div>
                      )}
                    </div>
                  </div>

                  <div className="rounded-xl bg-amber-50 border border-amber-200 p-3 text-amber-950">
                    <strong>Câu hỏi hỏi xoáy tiếp theo của Giảng viên AI:</strong> {oralEval.follow_up_question}
                  </div>
                </div>
              )}
            </div>
          )}
        </div>
      )}

      {/* SUB-MODE 3: TIMED MOCK EXAM */}
      {subMode === "mock" && (
        <div className="space-y-4 text-xs">
          <div className="rounded-2xl border border-slate-200 bg-white p-4 shadow-sm flex flex-wrap items-end gap-3">
            <div>
              <label className="block font-bold text-slate-700 mb-1">Phạm vi đề thi thử</label>
              <select
                value={mockChapter}
                onChange={(e) => setMockChapter(parseInt(e.target.value, 10))}
                className="rounded-lg border border-slate-200 px-3 py-1.5 font-semibold"
              >
                <option value={0}>Tổng hợp toàn bộ giáo trình</option>
                {[1, 2, 3, 4, 5, 6].map((c) => (
                  <option key={c} value={c}>
                    Ôn riêng Chương {c}
                  </option>
                ))}
              </select>
            </div>
            <div>
              <label className="block font-bold text-slate-700 mb-1">Số câu hỏi</label>
              <select
                value={mockCount}
                onChange={(e) => setMockCount(parseInt(e.target.value, 10))}
                className="rounded-lg border border-slate-200 px-3 py-1.5 font-semibold"
              >
                <option value={6}>6 câu (Nhanh)</option>
                <option value={10}>10 câu (Tiêu chuẩn)</option>
                <option value={15}>15 câu (Tổng hợp)</option>
              </select>
            </div>
            <div>
              <label className="block font-bold text-slate-700 mb-1">Thời gian</label>
              <select
                value={mockMinutes}
                onChange={(e) => setMockMinutes(parseInt(e.target.value, 10))}
                className="rounded-lg border border-slate-200 px-3 py-1.5 font-semibold"
              >
                <option value={5}>5 phút</option>
                <option value={10}>10 phút</option>
                <option value={15}>15 phút</option>
              </select>
            </div>
            <button
              type="button"
              disabled={mockLoading}
              onClick={startMockExam}
              className="rounded-xl bg-[#0B4F8A] px-4 py-2 font-bold text-white shadow hover:bg-sky-800 disabled:opacity-50"
            >
              {mockLoading ? "Đang sinh đề..." : mockItems.length > 0 ? "Tạo đề thi thử mới" : "Bắt đầu làm đề thi thử"}
            </button>

            {mockItems.length > 0 && (
              <div className="ml-auto flex items-center gap-3">
                <span className="rounded-xl bg-slate-900 px-3 py-1.5 font-mono text-sm font-bold text-amber-300">
                  ⏱ {Math.floor(secondsLeft / 60)}:{String(secondsLeft % 60).padStart(2, "0")}
                </span>
                {!mockSubmitted && (
                  <button
                    type="button"
                    onClick={() => setMockSubmitted(true)}
                    className="rounded-xl bg-emerald-600 px-4 py-2 font-bold text-white hover:bg-emerald-700"
                  >
                    Nộp bài ({Object.keys(mockAnswers).length}/{mockItems.length})
                  </button>
                )}
              </div>
            )}
          </div>

          {mockSubmitted && mockItems.length > 0 && (
            <div className="rounded-2xl border border-emerald-300 bg-emerald-50 p-4 flex flex-wrap items-center justify-between gap-2">
              <div className="text-sm font-extrabold text-emerald-950">
                Kết quả Đề thi thử: Đúng {mockCorrectCount} / {mockItems.length} câu ({Math.round((mockCorrectCount / mockItems.length) * 100)}%)
              </div>
              <span className="text-xs text-emerald-800">
                Xem giải thích và mở trang sách gốc ở từng câu bên dưới để củng cố kiến thức.
              </span>
            </div>
          )}

          <div className="space-y-3">
            {mockItems.map((it, idx) => {
              const picked = mockAnswers[it.id];
              const isCorrect = picked === it.answer_index;
              return (
                <div key={it.id} className="rounded-2xl border border-slate-200 bg-white p-4 shadow-sm space-y-2.5">
                  <div className="flex items-center justify-between text-[11px] text-slate-500">
                    <span className="font-bold text-sky-800">
                      Câu {idx + 1} • {it.kind === "true_false" ? "Đúng / Sai" : it.kind === "cloze" ? "Điền khuyết nguyên văn" : "Trắc nghiệm thuật ngữ"}
                    </span>
                    {it.source?.pdf_page_index && (
                      <Link
                        to={`/books/${bookId}/read?page=${it.source.pdf_page_index}`}
                        className="text-sky-700 font-semibold hover:underline"
                      >
                        Nguồn: Trang PDF {it.source.pdf_page_index}
                      </Link>
                    )}
                  </div>
                  <div className="text-sm font-bold text-slate-900">{it.prompt}</div>
                  <div className="grid sm:grid-cols-2 gap-2">
                    {(it.options || []).map((opt: string, oi: number) => {
                      const active = picked === oi;
                      const showRight = mockSubmitted && oi === it.answer_index;
                      const showWrong = mockSubmitted && active && oi !== it.answer_index;
                      return (
                        <button
                          key={oi}
                          type="button"
                          disabled={mockSubmitted}
                          onClick={() => setMockAnswers({ ...mockAnswers, [it.id]: oi })}
                          className={`text-left rounded-xl border p-2.5 transition ${
                            showRight
                              ? "border-emerald-500 bg-emerald-50 font-bold text-emerald-900"
                              : showWrong
                              ? "border-rose-400 bg-rose-50 text-rose-900"
                              : active
                              ? "border-[#0B4F8A] bg-sky-50 font-bold text-[#0B4F8A]"
                              : "border-slate-200 hover:bg-slate-50"
                          }`}
                        >
                          {opt}
                        </button>
                      );
                    })}
                  </div>
                  {mockSubmitted && (
                    <div
                      className={`rounded-xl p-2.5 flex items-start gap-2 ${
                        isCorrect ? "bg-emerald-50 text-emerald-900" : "bg-amber-50 text-amber-950"
                      }`}
                    >
                      {isCorrect ? <CheckCircle2 className="h-4 w-4 shrink-0 mt-0.5" /> : <XCircle className="h-4 w-4 shrink-0 mt-0.5 text-rose-600" />}
                      <div>{it.explanation}</div>
                    </div>
                  )}
                </div>
              );
            })}
          </div>
        </div>
      )}
    </div>
  );
};
