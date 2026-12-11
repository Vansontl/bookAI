import React, { useMemo, useState } from "react";
import { Link } from "react-router-dom";
import {
  AlertTriangle,
  BookOpen,
  Boxes,
  CheckCircle2,
  Columns,
  ExternalLink,
  Layers,
  ListChecks,
  Youtube,
} from "lucide-react";
import type { SimulationItem } from "../../types";
import { Web3DViewer } from "../Web3DViewer";
import { EmptyState, LearningTimeline, MediaPlayer, SearchBox, SimulationCard, Tabs } from "../ui";

type SimCategory = "all" | "principle" | "procedure" | "equipment" | "incident" | "structure";
type DetailTabId = "view3d" | "blender" | "youtube" | "principle" | "steps" | "incidents" | "bookref";

function inferCategory(s: SimulationItem): SimCategory {
  const hay = `${s.slug} ${s.title} ${s.description || ""}`.toLowerCase();
  if (hay.includes("su-co") || hay.includes("incident") || hay.includes("khuyet-tat") || hay.includes("hazard") || (s as any).incident_scenarios?.length > 0 && hay.includes("bảng")) {
    return "incident";
  }
  if (hay.includes("may-") || hay.includes("thiet-bi") || hay.includes("rig") || hay.includes("equipment")) {
    return "equipment";
  }
  if (hay.includes("nguyen-ly") || hay.includes("3-pha") || hay.includes("phan-bo") || hay.includes("co-ket") || hay.includes("tham") && s.chapter_number === 1) {
    return "principle";
  }
  if (hay.includes("mong-") || hay.includes("cu-") || hay.includes("tuong-") || hay.includes("bim") || hay.includes("plaxis")) {
    return "structure";
  }
  return "procedure";
}

export interface VirtualLabSimsWorkspaceProps {
  sims: SimulationItem[];
  activeSlug: string;
  onSelectSlug: (slug: string) => void;
  compareSlug: string;
  onSelectCompareSlug: (slug: string) => void;
  compareMode: boolean;
  onToggleCompare: () => void;
  chapterFilter: string;
  onChangeChapterFilter: (ch: string) => void;
  simSearch: string;
  onChangeSimSearch: (q: string) => void;
}

export const VirtualLabSimsWorkspace: React.FC<VirtualLabSimsWorkspaceProps> = ({
  sims,
  activeSlug,
  onSelectSlug,
  compareSlug,
  onSelectCompareSlug,
  compareMode,
  onToggleCompare,
  chapterFilter,
  onChangeChapterFilter,
  simSearch,
  onChangeSimSearch,
}) => {
  const [category, setCategory] = useState<SimCategory>("all");
  const [detailTab, setDetailTab] = useState<DetailTabId>("view3d");
  const [timelineIdx, setTimelineIdx] = useState(0);
  const [activeYtIdx, setActiveYtIdx] = useState(0);
  const [ch4LectureMode, setCh4LectureMode] = useState(true);

  const filteredSims = useMemo(() => {
    return sims.filter((s) => {
      if (chapterFilter !== "all" && String(s.chapter_number) !== chapterFilter) return false;
      if (category !== "all" && inferCategory(s) !== category) return false;
      const q = simSearch.trim().toLowerCase();
      if (!q) return true;
      return `${s.title} ${s.description || ""} ${s.source_ref || ""} ${s.slug}`.toLowerCase().includes(q);
    });
  }, [sims, chapterFilter, category, simSearch]);

  const activeSim = sims.find((s) => s.slug === activeSlug) || filteredSims[0] || sims[0];
  const secondSim = sims.find((s) => s.slug === compareSlug) || sims.find((s) => s.slug !== activeSim?.slug) || sims[0];

  const availableTabs = useMemo(() => {
    if (!activeSim) return [];
    const list: { id: DetailTabId; label: string; badge?: number }[] = [];
    list.push({ id: "view3d", label: "3D Tương tác" });
    if (activeSim.video_url) list.push({ id: "blender", label: "Video 3D Blender" });
    if (activeSim.youtube_refs && activeSim.youtube_refs.length > 0) {
      list.push({ id: "youtube", label: "Video Thực tế", badge: activeSim.youtube_refs.length });
    }
    if (activeSim.description || activeSim.parameters?.length) {
      list.push({ id: "principle", label: "Nguyên lý & Thông số" });
    }
    if (activeSim.steps && activeSim.steps.length > 0) {
      list.push({ id: "steps", label: "Trình tự & QC", badge: activeSim.steps.length });
    }
    if ((activeSim as any).incident_scenarios?.length > 0) {
      list.push({ id: "incidents", label: "Sự cố công trường", badge: (activeSim as any).incident_scenarios.length });
    }
    if (activeSim.source_ref || activeSim.chapter_number) {
      list.push({ id: "bookref", label: "Giáo trình gốc" });
    }
    return list;
  }, [activeSim]);

  const safeDetailTab: DetailTabId = availableTabs.some((t) => t.id === detailTab)
    ? detailTab
    : availableTabs[0]?.id || "view3d";

  return (
    <div className="space-y-5">
      {/* Unified Filter Bar + Category Filter + Compare Toggle */}
      <div className="rounded-2xl border border-[var(--tlu-border)] bg-[var(--tlu-surface)] p-4 shadow-sm space-y-3">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div className="flex flex-wrap items-center gap-2 flex-1 min-w-0 w-full">
            <SearchBox
              value={simSearch}
              onChange={onChangeSimSearch}
              placeholder="Tìm mô hình (cọc khoan nhồi, bấc thấm, tường barrette, neo đất...)"
              className="w-full sm:w-80 min-w-0"
            />
            <select
              value={chapterFilter}
              onChange={(e) => onChangeChapterFilter(e.target.value)}
              className="w-full sm:w-auto max-w-full min-w-0 rounded-xl border border-[var(--tlu-border)] bg-[var(--tlu-surface)] px-3 py-2 text-xs font-semibold text-[var(--tlu-text)]"
            >
              <option value="all">Tất cả 6 chương ({sims.length})</option>
              <option value="1">Chương 1 – Khái niệm & Móng</option>
              <option value="2">Chương 2 – Xử lý nền yếu</option>
              <option value="3">Chương 3 – Xử lý nền thấm</option>
              <option value="4">Chương 4 – Thi công móng cọc</option>
              <option value="5">Chương 5 – Bảo vệ hố móng</option>
              <option value="6">Chương 6 – BIM 4D & IoT</option>
            </select>
          </div>

          <button
            type="button"
            onClick={onToggleCompare}
            className={`inline-flex items-center gap-1.5 rounded-xl px-3.5 py-2 text-xs font-bold transition ${
              compareMode
                ? "bg-indigo-600 text-white shadow"
                : "border border-[var(--tlu-border)] bg-[var(--tlu-surface)] text-[var(--tlu-text)] hover:bg-slate-50"
            }`}
          >
            <Columns className="h-3.5 w-3.5" />
            {compareMode ? "Đang bật So sánh Công nghệ" : "So sánh Công nghệ"}
          </button>
        </div>

        {/* Thematic Category Filter Pills */}
        <div className="flex flex-wrap gap-1.5 text-xs">
          {[
            { id: "all", label: "Tất cả chủ đề" },
            { id: "principle", label: "Nguyên lý" },
            { id: "procedure", label: "Quy trình thi công" },
            { id: "structure", label: "Kết cấu & Công trình" },
            { id: "equipment", label: "Thiết bị" },
            { id: "incident", label: "Sự cố & QC" },
          ].map((cat) => (
            <button
              key={cat.id}
              type="button"
              onClick={() => setCategory(cat.id as SimCategory)}
              className={`rounded-full px-3 py-1 font-semibold transition ${
                category === cat.id
                  ? "bg-[var(--tlu-primary)] text-white"
                  : "bg-[var(--tlu-surface-muted)] text-[var(--tlu-text-muted)] hover:text-[var(--tlu-text)]"
              }`}
            >
              {cat.label}
            </button>
          ))}
        </div>
      </div>

      {/* Simulation Card Grid Explorer */}
      {filteredSims.length === 0 ? (
        <EmptyState
          title="Không tìm thấy mô hình phù hợp"
          description="Hãy xóa từ khóa hoặc chuyển sang chương khác để xem toàn bộ thư viện mô phỏng."
        />
      ) : (
        <div className="grid gap-3.5 sm:grid-cols-2 lg:grid-cols-4">
          {filteredSims.slice(0, 12).map((s) => (
            <SimulationCard
              key={s.id}
              simulation={s}
              active={activeSim?.slug === s.slug}
              onSelect={() => {
                onSelectSlug(s.slug);
                setTimelineIdx(0);
                setActiveYtIdx(0);
              }}
            />
          ))}
        </div>
      )}

      {filteredSims.length > 12 && (
        <div className="rounded-xl border border-[var(--tlu-border)] bg-[var(--tlu-surface)] px-4 py-2.5 flex flex-wrap items-center justify-between gap-2 text-xs">
          <span className="text-[var(--tlu-text-muted)]">
            Hiển thị 12/{filteredSims.length} mô hình nổi bật. Chọn nhanh toàn danh sách tại đây:
          </span>
          <select
            value={activeSim?.slug || ""}
            onChange={(e) => {
              onSelectSlug(e.target.value);
              setTimelineIdx(0);
            }}
            className="w-full max-w-full sm:max-w-sm min-w-0 rounded-lg border border-[var(--tlu-border)] px-2.5 py-1 font-semibold text-[var(--tlu-text)]"
          >
            {filteredSims.map((s) => (
              <option key={s.slug} value={s.slug}>
                Ch.{s.chapter_number} — {s.title}
              </option>
            ))}
          </select>
        </div>
      )}

      {/* Focused Workspace: Side-by-Side Comparison OR Dynamic Tabbed Single Procedure View */}
      {activeSim && (
        <div className="space-y-4">
          {compareMode && secondSim ? (
            <div className="rounded-2xl border border-indigo-200 bg-white p-4 shadow-sm space-y-4">
              <div className="flex flex-wrap items-center justify-between gap-3 border-b border-slate-200 pb-3 text-xs">
                <div className="flex items-center gap-2 font-extrabold text-indigo-950">
                  <Columns className="h-4 w-4 text-indigo-600" />
                  So sánh hai công nghệ xử lý nền / thi công móng
                </div>
                <div className="flex flex-wrap items-center gap-2">
                  <span className="text-slate-500 font-semibold">Đối chiếu với:</span>
                  <select
                    value={secondSim.slug}
                    onChange={(e) => onSelectCompareSlug(e.target.value)}
                    className="rounded-lg border border-indigo-200 bg-indigo-50 px-2.5 py-1.5 font-semibold text-indigo-950"
                  >
                    {sims.map((s) => (
                      <option key={s.slug} value={s.slug}>
                        Ch.{s.chapter_number} — {s.title}
                      </option>
                    ))}
                  </select>
                </div>
              </div>

              <div className="grid md:grid-cols-2 gap-4">
                <Web3DViewer simulation={activeSim} compact />
                <Web3DViewer simulation={secondSim} compact />
              </div>

              {/* Clean Side-by-Side Comparison Summary Table */}
              <div className="overflow-x-auto">
                <table className="w-full text-left text-xs border-collapse">
                  <thead>
                    <tr className="border-b border-slate-200 bg-slate-50 text-slate-600">
                      <th className="p-2.5">Tiêu chí đối chiếu</th>
                      <th className="p-2.5 text-[var(--tlu-primary)]">{activeSim.title}</th>
                      <th className="p-2.5 text-indigo-800">{secondSim.title}</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-slate-100">
                    <tr>
                      <td className="p-2.5 font-semibold text-slate-600">Chương & Tham chiếu</td>
                      <td className="p-2.5">Ch.{activeSim.chapter_number} • {activeSim.source_ref || "Giáo trình gốc"}</td>
                      <td className="p-2.5">Ch.{secondSim.chapter_number} • {secondSim.source_ref || "Giáo trình gốc"}</td>
                    </tr>
                    <tr>
                      <td className="p-2.5 font-semibold text-slate-600">Số giai đoạn thi công</td>
                      <td className="p-2.5">{activeSim.steps?.length || 0} bước</td>
                      <td className="p-2.5">{secondSim.steps?.length || 0} bước</td>
                    </tr>
                    <tr>
                      <td className="p-2.5 font-semibold text-slate-600">Kiểm soát QC chính</td>
                      <td className="p-2.5">{activeSim.steps?.[0]?.qc_checks?.join(" • ") || "Theo quy trình nghiệm thu chương"}</td>
                      <td className="p-2.5">{secondSim.steps?.[0]?.qc_checks?.join(" • ") || "Theo quy trình nghiệm thu chương"}</td>
                    </tr>
                  </tbody>
                </table>
              </div>
            </div>
          ) : (
            <div className="overflow-hidden rounded-2xl border border-[var(--tlu-border)] bg-[var(--tlu-surface)] p-4 sm:p-5 shadow-sm space-y-4">
              {/* Simulation Title & Verification Status */}
              <div className="flex flex-wrap items-start justify-between gap-3 border-b border-[var(--tlu-border)] pb-3">
                <div>
                  <div className="flex flex-wrap items-center gap-2 text-[11px]">
                    <span className="rounded-md bg-sky-50 px-2 py-0.5 font-bold text-[var(--tlu-primary)]">
                      Chương {activeSim.chapter_number}
                    </span>
                    <span className="rounded-md bg-indigo-50 px-2 py-0.5 font-semibold text-indigo-800">
                      {activeSim.level_badge}
                    </span>
                    {activeSim.expert_verified === false && (
                      <span className="rounded-md bg-amber-50 border border-amber-200 px-2 py-0.5 font-semibold text-amber-900">
                        Chờ thẩm định chuyên môn
                      </span>
                    )}
                  </div>
                  <h2 className="mt-1.5 text-lg font-extrabold text-[var(--tlu-text)]">{activeSim.title}</h2>
                </div>
                {activeSim.glb_url && (
                  <a
                    href={activeSim.glb_url}
                    download
                    className="inline-flex items-center gap-1 rounded-xl border border-[var(--tlu-border)] px-3 py-1.5 text-xs font-bold text-[var(--tlu-primary)] hover:bg-sky-50"
                  >
                    <Boxes className="h-3.5 w-3.5" /> Tải mô hình .GLB
                  </a>
                )}
              </div>

              {/* Dynamic Tabs — Empty Tabs Are Never Rendered */}
              <Tabs items={availableTabs} value={safeDetailTab} onChange={(id) => setDetailTab(id as DetailTabId)} />

              {safeDetailTab === "view3d" && (
                <div className="space-y-4">
                  <Web3DViewer simulation={activeSim} />
                  {activeSim.steps && activeSim.steps.length > 0 && (
                    <div className="rounded-xl border border-[var(--tlu-border)] bg-[var(--tlu-surface-muted)]/40 p-4 space-y-3">
                      <LearningTimeline
                        steps={activeSim.steps}
                        currentIndex={timelineIdx}
                        onSelectStep={setTimelineIdx}
                      />
                      {activeSim.steps[timelineIdx] && (
                        <div className="rounded-xl bg-[var(--tlu-surface)] border border-[var(--tlu-border)] p-3 text-xs space-y-1">
                          <div className="font-extrabold text-[var(--tlu-primary)]">
                            Bước {activeSim.steps[timelineIdx].step_index}: {activeSim.steps[timelineIdx].title}
                          </div>
                          <p className="text-[var(--tlu-text)]">{activeSim.steps[timelineIdx].purpose}</p>
                          {activeSim.steps[timelineIdx].qc_checks?.length > 0 && (
                            <p className="text-emerald-700 font-medium">
                              QC: {activeSim.steps[timelineIdx].qc_checks.join(" • ")}
                            </p>
                          )}
                        </div>
                      )}
                    </div>
                  )}
                </div>
              )}

              {safeDetailTab === "blender" && activeSim.video_url && (
                <div className="space-y-3">
                  {activeSim.slug === "ch4-bored-pile-construction" && (
                    <div className="flex flex-wrap items-center gap-2 text-xs">
                      <button
                        type="button"
                        onClick={() => setCh4LectureMode(true)}
                        className={`rounded-xl px-3 py-1.5 font-bold transition ${
                          ch4LectureMode
                            ? "bg-[var(--tlu-primary)] text-white"
                            : "bg-[var(--tlu-surface-muted)] text-[var(--tlu-text-muted)]"
                        }`}
                      >
                        Video Bài giảng Giảng viên AI PiP (Full HD 1080p)
                      </button>
                      <button
                        type="button"
                        onClick={() => setCh4LectureMode(false)}
                        className={`rounded-xl px-3 py-1.5 font-bold transition ${
                          !ch4LectureMode
                            ? "bg-[var(--tlu-primary)] text-white"
                            : "bg-[var(--tlu-surface-muted)] text-[var(--tlu-text-muted)]"
                        }`}
                      >
                        Video 3D PBR + Thuyết minh (Full HD 1080p)
                      </button>
                    </div>
                  )}
                  <MediaPlayer
                    src={
                      activeSim.slug === "ch4-bored-pile-construction" && ch4LectureMode
                        ? "/storage/videos/ch4_coc_khoan_nhoi_lecture.mp4"
                        : activeSim.video_url
                    }
                    vttUrl={activeSim.captions_vtt_url}
                    title={
                      activeSim.slug === "ch4-bored-pile-construction" && ch4LectureMode
                        ? "Bài giảng 3D Cọc khoan nhồi kết hợp Giảng viên AI Minh Anh (Full HD + Phụ đề)"
                        : "Video mô phỏng 3D kết xuất từ Blender (Có phụ đề Tiếng Việt)"
                    }
                    loop
                  />
                </div>
              )}

              {safeDetailTab === "youtube" && activeSim.youtube_refs && activeSim.youtube_refs.length > 0 && (
                <div className="space-y-3">
                  {activeSim.youtube_refs.length > 1 && (
                    <div className="flex flex-wrap gap-1.5">
                      {activeSim.youtube_refs.map((yt, idx) => (
                        <button
                          key={yt.video_id}
                          type="button"
                          onClick={() => setActiveYtIdx(idx)}
                          className={`inline-flex items-center gap-1 rounded-lg px-3 py-1.5 text-xs font-semibold ${
                            activeYtIdx === idx ? "bg-rose-600 text-white" : "bg-slate-100 text-slate-700"
                          }`}
                        >
                          <Youtube className="h-3.5 w-3.5" /> Video {idx + 1}: {yt.channel}
                        </button>
                      ))}
                    </div>
                  )}
                  {(() => {
                    const curYt = activeSim.youtube_refs[activeYtIdx] || activeSim.youtube_refs[0];
                    return (
                      <div className="space-y-2">
                        <div className="relative w-full aspect-video max-h-[440px] overflow-hidden rounded-xl border border-slate-200 bg-black">
                          <iframe
                            src={curYt.embed_url}
                            title={curYt.title}
                            allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture"
                            allowFullScreen
                            className="h-full w-full"
                          />
                        </div>
                        <div className="flex flex-wrap items-center justify-between gap-2 rounded-xl bg-slate-50 px-3 py-2 text-xs border border-slate-200">
                          <div>
                            <span className="font-bold text-slate-900">{curYt.title}</span>{" "}
                            <span className="text-slate-500">• Kênh: {curYt.channel}</span>
                            <div className="text-[11px] text-slate-600 mt-0.5">{curYt.note}</div>
                          </div>
                          <a
                            href={curYt.watch_url}
                            target="_blank"
                            rel="noreferrer"
                            className="inline-flex items-center gap-1 rounded-lg border border-rose-200 bg-rose-50 px-2.5 py-1 font-bold text-rose-700"
                          >
                            <ExternalLink className="h-3.5 w-3.5" /> Mở YouTube
                          </a>
                        </div>
                      </div>
                    );
                  })()}
                </div>
              )}

              {safeDetailTab === "principle" && (
                <div className="space-y-3 text-xs">
                  {activeSim.description && (
                    <div className="rounded-xl border border-[var(--tlu-border)] bg-[var(--tlu-surface-muted)]/40 p-4 leading-relaxed text-[var(--tlu-text)]">
                      {activeSim.description}
                    </div>
                  )}
                  {activeSim.parameters && activeSim.parameters.length > 0 && (
                    <div className="grid sm:grid-cols-2 lg:grid-cols-3 gap-2.5">
                      {activeSim.parameters.map((p) => (
                        <div key={p.name} className="rounded-xl border border-[var(--tlu-border)] p-3">
                          <div className="font-bold text-[var(--tlu-text)]">{p.label}</div>
                          <div className="text-[11px] text-[var(--tlu-text-muted)] mt-0.5">
                            Dải giá trị giáo dục: {p.min} – {p.max} {p.unit} (Mặc định: {p.default} {p.unit})
                          </div>
                        </div>
                      ))}
                    </div>
                  )}
                </div>
              )}

              {safeDetailTab === "steps" && activeSim.steps && (
                <div className="space-y-2.5 text-xs">
                  {activeSim.steps.map((st) => (
                    <div key={st.step_index} className="rounded-xl border border-[var(--tlu-border)] p-3.5 space-y-1">
                      <div className="flex items-center gap-2 font-extrabold text-[var(--tlu-primary)]">
                        <ListChecks className="h-4 w-4" /> Bước {st.step_index}: {st.title}
                      </div>
                      <p className="text-[var(--tlu-text)]">
                        <strong>Mục đích:</strong> {st.purpose}
                      </p>
                      {st.tasks?.length > 0 && (
                        <p className="text-[var(--tlu-text-muted)]">
                          <strong>Công việc:</strong> {st.tasks.join(" • ")}
                        </p>
                      )}
                      {st.qc_checks?.length > 0 && (
                        <p className="text-emerald-700 inline-flex items-center gap-1">
                          <CheckCircle2 className="h-3.5 w-3.5 shrink-0" />
                          <span>
                            <strong>Kiểm soát QC:</strong> {st.qc_checks.join(" • ")}
                          </span>
                        </p>
                      )}
                    </div>
                  ))}
                </div>
              )}

              {safeDetailTab === "incidents" && (activeSim as any).incident_scenarios && (
                <div className="grid md:grid-cols-2 gap-3 text-xs">
                  {(activeSim as any).incident_scenarios.map((inc: any, idx: number) => (
                    <div key={idx} className="rounded-xl border border-rose-200 bg-rose-50/50 p-3.5 space-y-1.5">
                      <div className="flex items-center gap-1.5 font-extrabold text-rose-900">
                        <AlertTriangle className="h-4 w-4 text-rose-600" /> {inc.title}
                      </div>
                      <p><strong>Hiện tượng:</strong> {inc.phenomenon}</p>
                      <p><strong>Nguyên nhân kỹ thuật:</strong> {inc.causes}</p>
                      <p><strong>Cần kiểm tra:</strong> {inc.checks}</p>
                      <p><strong>Nguyên tắc xử lý:</strong> {inc.mitigation}</p>
                    </div>
                  ))}
                </div>
              )}

              {safeDetailTab === "bookref" && (
                <div className="rounded-xl border border-[var(--tlu-border)] bg-[var(--tlu-surface-muted)]/40 p-4 flex flex-wrap items-center justify-between gap-3 text-xs">
                  <div className="space-y-1">
                    <div className="font-bold text-[var(--tlu-text)] flex items-center gap-1.5">
                      <Layers className="h-4 w-4 text-[var(--tlu-primary)]" />
                      Liên kết Giáo trình Nguyên bản
                    </div>
                    <p className="text-[var(--tlu-text-muted)]">
                      Chương {activeSim.chapter_number} • Tham chiếu: {activeSim.source_ref || "Giáo trình Công nghệ xử lý nền móng"}
                    </p>
                  </div>
                  <Link
                    to="/books/cong-nghe-xu-ly-nen-mong/read"
                    className="inline-flex items-center gap-1.5 rounded-xl bg-[var(--tlu-primary)] px-3.5 py-2 font-bold text-white"
                  >
                    <BookOpen className="h-3.5 w-3.5" /> Mở đúng trang trong Sách 3D
                  </Link>
                </div>
              )}
            </div>
          )}
        </div>
      )}
    </div>
  );
};
