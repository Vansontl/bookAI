import React, { useEffect, useState } from "react";
import { Film, Plus, RefreshCw, Save, Sparkles } from "lucide-react";
import { apiFetch } from "../../lib/api";
import { useApp } from "../../context/AppContext";

export const LessonStudioBuilder: React.FC = () => {
  const { showToast } = useApp();
  const [lessons, setLessons] = useState<any[]>([]);
  const [selectedId, setSelectedId] = useState("");
  const [lessonDetail, setLessonDetail] = useState<any>(null);
  const [renderingSegId, setRenderingSegId] = useState<string | null>(null);

  // Create new Smart Lesson form
  const [title, setTitle] = useState("");
  const [chapterNum, setChapterNum] = useState(4);
  const [lessonMode, setLessonMode] = useState("standard_10_20m");
  const [segTitle, setSegTitle] = useState("Mở đầu & Nguyên lý cốt lõi");
  const [segPage, setSegPage] = useState(184);
  const [segSimSlug, setSegSimSlug] = useState("ch4-bored-pile-construction");
  const [segStage, setSegStage] = useState(1);
  const [segCam, setSegCam] = useState("overview");
  const [segNarration, setSegNarration] = useState(
    "Xin chào các bạn. Phân đoạn này trình bày nguyên lý cơ bản và các bước kiểm tra chất lượng theo giáo trình."
  );

  const loadLessons = async () => {
    try {
      const res = await apiFetch<{ items: any[] }>("/classroom/lessons?include_drafts=true");
      setLessons(res.items || []);
      if (!selectedId && res.items?.length) setSelectedId(res.items[0].id);
    } catch (err: any) {
      showToast(err.message || "Không tải được danh sách bài giảng thông minh");
    }
  };

  useEffect(() => {
    loadLessons();
  }, []);

  useEffect(() => {
    if (!selectedId) return;
    apiFetch(`/classroom/lessons/${selectedId}`)
      .then(setLessonDetail)
      .catch(() => undefined);
  }, [selectedId]);

  const handleCreateLesson = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!title.trim()) return;
    const slug = `${title.toLowerCase().replace(/[^a-z0-9]+/g, "-")}-${Date.now().toString().slice(-4)}`;
    try {
      const created = await apiFetch<any>("/classroom/lessons", {
        method: "POST",
        body: JSON.stringify({
          book_id: "cong-nghe-xu-ly-nen-mong",
          chapter_number: chapterNum,
          slug,
          title: title.trim(),
          lesson_mode: lessonMode,
          learning_objectives: [`Hiểu rõ nội dung ${title.trim()} theo giáo trình gốc.`],
          segments: [
            {
              segment_index: 1,
              title: segTitle,
              start_sec: 0,
              end_sec: 20,
              narration_text: segNarration,
              page_number: segPage,
              simulation_slug: segSimSlug,
              simulation_stage: segStage,
              camera_preset: segCam,
              avatar_state: "explaining",
              source_ref: `Chương ${chapterNum} (PDF tr. ${segPage})`,
            },
          ],
        }),
      });
      setTitle("");
      await loadLessons();
      setSelectedId(created.id);
      showToast("Đã tạo bài giảng LessonScript mới (trạng thái Nháp chờ duyệt).");
    } catch (err: any) {
      showToast(err.message || "Lỗi tạo bài giảng");
    }
  };

  const renderSegment = async (segId: string, mode: "viseme" | "prerender") => {
    if (!lessonDetail) return;
    setRenderingSegId(segId);
    try {
      const res = await apiFetch<any>(`/classroom/lessons/${lessonDetail.id}/render-segment`, {
        method: "POST",
        body: JSON.stringify({ segment_id: segId, mode }),
      });
      showToast(`Đã render lại phân đoạn (${res.mode}) thành công!`);
      const updated = await apiFetch(`/classroom/lessons/${lessonDetail.id}`);
      setLessonDetail(updated);
    } catch (err: any) {
      showToast(err.message || "Lỗi render lại phân đoạn");
    } finally {
      setRenderingSegId(null);
    }
  };

  return (
    <div className="grid gap-6 lg:grid-cols-12 text-xs">
      {/* Left: Create LessonScript Form */}
      <form
        onSubmit={handleCreateLesson}
        className="lg:col-span-5 rounded-2xl border border-slate-200 bg-white p-5 shadow-sm space-y-3"
      >
        <div className="flex items-center gap-2 text-sm font-extrabold text-slate-900">
          <Plus className="h-4 w-4 text-[#0B4F8A]" /> Soạn Bài giảng Thông minh Mới (LessonScript)
        </div>
        <input
          type="text"
          required
          value={title}
          onChange={(e) => setTitle(e.target.value)}
          placeholder="Tên bài giảng (vd: Kỹ thuật hạ ống vách cọc khoan nhồi)"
          className="w-full rounded-lg border border-slate-200 px-3 py-2"
        />
        <div className="grid grid-cols-2 gap-2">
          <select
            value={chapterNum}
            onChange={(e) => setChapterNum(parseInt(e.target.value, 10))}
            className="rounded-lg border border-slate-200 px-2.5 py-1.5 font-semibold"
          >
            {[1, 2, 3, 4, 5, 6].map((c) => (
              <option key={c} value={c}>Chương {c}</option>
            ))}
          </select>
          <select
            value={lessonMode}
            onChange={(e) => setLessonMode(e.target.value)}
            className="rounded-lg border border-slate-200 px-2.5 py-1.5 font-semibold"
          >
            <option value="quick_3_5m">Học nhanh (3–5 phút)</option>
            <option value="standard_10_20m">Học đầy đủ (10–20 phút)</option>
            <option value="deep_dive">Học chuyên sâu</option>
          </select>
        </div>

        <div className="border-t border-slate-100 pt-2.5 space-y-2">
          <div className="font-bold text-slate-700">Phân đoạn khởi tạo (#1)</div>
          <input
            type="text"
            value={segTitle}
            onChange={(e) => setSegTitle(e.target.value)}
            placeholder="Tiêu đề phân đoạn"
            className="w-full rounded-lg border border-slate-200 px-3 py-1.5"
          />
          <div className="grid grid-cols-3 gap-2">
            <input
              type="number"
              min={1}
              value={segPage}
              onChange={(e) => setSegPage(parseInt(e.target.value, 10) || 1)}
              title="Trang PDF neo"
              className="rounded-lg border border-slate-200 px-2 py-1.5"
            />
            <input
              type="number"
              min={1}
              value={segStage}
              onChange={(e) => setSegStage(parseInt(e.target.value, 10) || 1)}
              title="Bước mô hình 3D"
              className="rounded-lg border border-slate-200 px-2 py-1.5"
            />
            <select
              value={segCam}
              onChange={(e) => setSegCam(e.target.value)}
              className="rounded-lg border border-slate-200 px-2 py-1.5"
            >
              <option value="overview">Camera: Tổng thể</option>
              <option value="front">Camera: Chính diện</option>
              <option value="section">Camera: Mặt cắt</option>
              <option value="plan">Camera: Mặt bằng</option>
            </select>
          </div>
          <input
            type="text"
            value={segSimSlug}
            onChange={(e) => setSegSimSlug(e.target.value)}
            placeholder="Slug mô hình 3D đồng bộ"
            className="w-full rounded-lg border border-slate-200 px-3 py-1.5 font-mono text-[11px]"
          />
          <textarea
            rows={4}
            value={segNarration}
            onChange={(e) => setSegNarration(e.target.value)}
            placeholder="Lời giảng tiếng Việt chuẩn hóa của Trợ giảng Minh Anh..."
            className="w-full rounded-lg border border-slate-200 p-2"
          />
        </div>

        <button
          type="submit"
          className="inline-flex w-full items-center justify-center gap-1.5 rounded-xl bg-[#0B4F8A] py-2.5 font-bold text-white hover:bg-sky-800"
        >
          <Save className="h-3.5 w-3.5" /> Lưu LessonScript mới
        </button>
      </form>

      {/* Right: Timeline Segment Inspector + Single-Segment Re-render */}
      <div className="lg:col-span-7 rounded-2xl border border-slate-200 bg-white p-5 shadow-sm space-y-4">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <h2 className="text-sm font-extrabold text-slate-900 flex items-center gap-1.5">
            <Sparkles className="h-4 w-4 text-amber-500" />
            Quản lý Timeline & Render từng phân đoạn
          </h2>
          <div className="flex items-center gap-2">
            <select
              value={selectedId}
              onChange={(e) => setSelectedId(e.target.value)}
              className="rounded-lg border border-slate-200 px-2.5 py-1.5 font-semibold max-w-xs"
            >
              {lessons.map((l) => (
                <option key={l.id} value={l.id}>
                  {l.title} ({l.review_status})
                </option>
              ))}
            </select>
            <button type="button" onClick={loadLessons} className="rounded-lg border border-slate-200 p-1.5">
              <RefreshCw className="h-3.5 w-3.5" />
            </button>
          </div>
        </div>

        {lessonDetail && (
          <div className="space-y-3 max-h-[520px] overflow-y-auto pr-1">
            {(lessonDetail.segments || []).map((seg: any) => (
              <div key={seg.id} className="rounded-xl border border-slate-200 bg-slate-50/70 p-3.5 space-y-2">
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <div className="font-bold text-slate-900">
                    {seg.segment_index}. {seg.title}
                  </div>
                  <div className="flex items-center gap-1.5 text-[10px]">
                    <span className="rounded bg-sky-100 px-2 py-0.5 font-bold text-sky-900">
                      PDF tr. {seg.page_number || "—"}
                    </span>
                    <span className="rounded bg-indigo-100 px-2 py-0.5 font-bold text-indigo-900">
                      3D bước {seg.simulation_stage || 1} ({seg.camera_preset})
                    </span>
                  </div>
                </div>
                <p className="text-slate-600 leading-relaxed">{seg.narration_text}</p>
                <div className="flex flex-wrap items-center justify-between gap-2 pt-1">
                  <span className="text-[11px] font-semibold text-emerald-700">
                    {seg.avatar_video_url ? "✓ Đã có video MuseTalk Pre-render" : "Chế độ mặc định: Viseme Bank"}
                  </span>
                  <div className="flex items-center gap-1.5">
                    <button
                      type="button"
                      disabled={renderingSegId === seg.id}
                      onClick={() => renderSegment(seg.id, "viseme")}
                      className="inline-flex items-center gap-1 rounded-lg border border-slate-300 bg-white px-2.5 py-1 font-semibold text-slate-700 hover:bg-slate-100 disabled:opacity-50"
                    >
                      Chuẩn bị TTS/Viseme
                    </button>
                    <button
                      type="button"
                      disabled={renderingSegId === seg.id}
                      onClick={() => renderSegment(seg.id, "prerender")}
                      className="inline-flex items-center gap-1 rounded-lg bg-[#0B4F8A] px-2.5 py-1 font-bold text-white hover:bg-sky-800 disabled:opacity-50"
                    >
                      <Film className="h-3 w-3" />
                      {renderingSegId === seg.id ? "Đang render..." : "Render MuseTalk MP4"}
                    </button>
                  </div>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
};
