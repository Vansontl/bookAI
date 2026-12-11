import React, { useEffect, useMemo, useRef, useState } from "react";
import { Link, useSearchParams } from "react-router-dom";
import * as echarts from "echarts";
import {
  Activity,
  AlertTriangle,
  BookOpen,
  Boxes,
  Calculator,
  CheckCircle2,
  ClipboardCheck,
  Columns,
  ExternalLink,
  Film,
  Play,
  ShieldAlert,
  ShieldCheck,
  Youtube,
} from "lucide-react";
import { apiFetch } from "../lib/api";
import { useApp } from "../context/AppContext";
import type { SimulationItem } from "../types";
import { Web3DViewer } from "../components/Web3DViewer";
import { AuthGateCard } from "../components/AuthGateCard";

const EChartBox: React.FC<{ option: any; heightClass?: string }> = ({ option, heightClass = "h-64" }) => {
  const ref = useRef<HTMLDivElement | null>(null);
  useEffect(() => {
    if (!ref.current) return;
    const chart = echarts.init(ref.current);
    chart.setOption(option);
    const onResize = () => chart.resize();
    window.addEventListener("resize", onResize);
    return () => {
      window.removeEventListener("resize", onResize);
      chart.dispose();
    };
  }, [option]);
  return <div ref={ref} className={`w-full ${heightClass}`} />;
};

export const VirtualLabPage: React.FC = () => {
  const [searchParams] = useSearchParams();
  const { user, showToast } = useApp();

  const [tab, setTab] = useState<"sims" | "calc" | "case5" | "iot6">(
    searchParams.get("calc") ? "calc" : searchParams.get("tab") === "case5" ? "case5" : "sims"
  );

  // Simulations state
  const [sims, setSims] = useState<SimulationItem[]>([]);
  const [chapterFilter, setChapterFilter] = useState<string>("all");
  const [simSearch, setSimSearch] = useState<string>("");
  const [activeSlug, setActiveSlug] = useState<string>(searchParams.get("sim") || "");
  const [compareMode, setCompareMode] = useState(false);
  const [compareSlug, setCompareSlug] = useState<string>("");
  const [videoSourceTab, setVideoSourceTab] = useState<"blender" | "youtube">("blender");
  const [activeYtIdx, setActiveYtIdx] = useState<number>(0);
  const [videoSpeed, setVideoSpeed] = useState<number>(1);
  const videoRef = useRef<HTMLVideoElement | null>(null);

  // Calculators state
  const [calcs, setCalcs] = useState<any[]>([]);
  const [activeCalcId, setActiveCalcId] = useState<string>(searchParams.get("calc") || "");
  const [calcInputs, setCalcInputs] = useState<Record<string, number>>({});
  const [calcOutput, setCalcOutput] = useState<any>(null);
  const [calcError, setCalcError] = useState<string | null>(null);
  const [verifyReport, setVerifyReport] = useState<any>(null);

  // Ch.5 Case Study state
  const [caseStudy, setCaseStudy] = useState<any>(null);
  const [checkedMissing, setCheckedMissing] = useState<Record<number, boolean>>({});
  const [selectedSupportIds, setSelectedSupportIds] = useState<string[]>([]);
  const [caseDraft, setCaseDraft] = useState("");
  const [caseFeedback, setCaseFeedback] = useState<any>(null);

  // Ch.6 BIM 4D / IoT Simulated Day Slider
  const [day4D, setDay4D] = useState<number>(45);

  useEffect(() => {
    const load = async () => {
      try {
        const [sRes, cRes, csRes] = await Promise.all([
          apiFetch<{ items: SimulationItem[] }>("/lab/simulations"),
          apiFetch<{ items: any[] }>("/lab/calculations"),
          apiFetch<{ items: any[] }>("/learning/books/cong-nghe-xu-ly-nen-mong/case-studies").catch(() => ({ items: [] })),
        ]);
        setSims(sRes.items);
        if (sRes.items.length > 0) {
          const wanted = searchParams.get("sim");
          setActiveSlug(wanted && sRes.items.some((x) => x.slug === wanted) ? wanted : sRes.items[0].slug);
          setCompareSlug(sRes.items[Math.min(1, sRes.items.length - 1)].slug);
        }
        setCalcs(cRes.items);
        if (cRes.items.length > 0) {
          const wantedCalc = searchParams.get("calc");
          const initialCalc = cRes.items.find((c) => c.module_id === wantedCalc) || cRes.items[0];
          setActiveCalcId(initialCalc.module_id);
          const initMap: Record<string, number> = {};
          for (const p of initialCalc.parameters) initMap[p.name] = p.default;
          setCalcInputs(initMap);
        }
        if (csRes.items.length > 0) setCaseStudy(csRes.items[0]);
      } catch (e) {
        console.error(e);
      }
    };
    load();
  }, [user]);

  const activeCalc = useMemo(() => calcs.find((c) => c.module_id === activeCalcId), [calcs, activeCalcId]);

  useEffect(() => {
    setActiveYtIdx(0);
    setVideoSourceTab("blender");
  }, [activeSlug]);

  useEffect(() => {
    if (videoRef.current) {
      videoRef.current.playbackRate = videoSpeed;
    }
  }, [videoSpeed, activeSlug, videoSourceTab]);

  useEffect(() => {
    if (!activeCalc) return;
    const initMap: Record<string, number> = {};
    for (const p of activeCalc.parameters) {
      initMap[p.name] = calcInputs[p.name] ?? p.default;
    }
    apiFetch(`/lab/calculations/${activeCalc.module_id}/run`, {
      method: "POST",
      body: JSON.stringify(initMap),
    })
      .then((res) => {
        setCalcOutput(res);
        setCalcError(null);
      })
      .catch((err) => setCalcError(err.message));
  }, [activeCalcId]);

  const handleCalcChange = async (name: string, val: number) => {
    const next = { ...calcInputs, [name]: val };
    setCalcInputs(next);
    if (!activeCalc) return;
    try {
      const res = await apiFetch(`/lab/calculations/${activeCalc.module_id}/run`, {
        method: "POST",
        body: JSON.stringify(next),
      });
      setCalcOutput(res);
      setCalcError(null);
    } catch (err: any) {
      setCalcError(err.message);
    }
  };

  const runVerifyAll = async () => {
    try {
      const res = await apiFetch("/lab/calculations/verify");
      setVerifyReport(res);
      showToast(res.all_passed ? "Tất cả bộ kiểm thử công thức đều PASS." : "Có phép thử chưa đạt.");
    } catch (err: any) {
      showToast(err.message);
    }
  };

  const saveCaseResponse = async (submit: boolean) => {
    if (!caseStudy) return;
    if (!user) {
      showToast("Đăng nhập tài khoản sinh viên để lưu bài làm tình huống lên hệ thống.");
      return;
    }
    try {
      const res = await apiFetch("/learning/responses", {
        method: "POST",
        body: JSON.stringify({
          target_type: "case_study",
          target_id: caseStudy.id,
          draft_text: caseDraft,
          selected_options: {
            missing_data_checked: Object.values(checkedMissing).filter(Boolean).length >= 2,
            missing_indices: checkedMissing,
            support_options: selectedSupportIds,
          },
          is_submitted: submit,
        }),
      });
      setCaseFeedback(res.feedback);
      showToast(submit ? "Đã nộp phân tích tình huống Chương 5." : "Đã lưu bản nháp tình huống.");
    } catch (err: any) {
      showToast(err.message);
    }
  };

  const filteredSims = useMemo(() => {
    const byCh = chapterFilter === "all" ? sims : sims.filter((s) => String(s.chapter_number) === chapterFilter);
    const q = simSearch.trim().toLowerCase();
    if (!q) return byCh;
    return byCh.filter(
      (s) =>
        s.title.toLowerCase().includes(q) ||
        (s.description || "").toLowerCase().includes(q) ||
        (s.source_ref || "").toLowerCase().includes(q)
    );
  }, [sims, chapterFilter, simSearch]);
  const activeSim = sims.find((s) => s.slug === activeSlug) || filteredSims[0];
  const secondSim = sims.find((s) => s.slug === compareSlug) || sims[1];

  // Dynamic chart option for active calculator or default PVD curve
  const calcChartOption = useMemo(() => {
    if (calcOutput?.series && Array.isArray(calcOutput.series) && calcOutput.series.length > 0) {
      return {
        tooltip: { trigger: "axis" },
        grid: { left: 48, right: 20, top: 28, bottom: 32 },
        xAxis: { type: "category", data: calcOutput.series.map((pt: any) => pt.x_label ?? pt.x) },
        yAxis: { type: "value", name: calcOutput.series_y_label || "Giá trị" },
        series: [
          {
            type: "line",
            smooth: true,
            data: calcOutput.series.map((pt: any) => pt.y),
            itemStyle: { color: "#0B4F8A" },
            areaStyle: { color: "rgba(11,79,138,0.12)" },
          },
        ],
      };
    }
    const keys = calcOutput?.outputs ? Object.keys(calcOutput.outputs) : [];
    return {
      tooltip: { trigger: "axis" },
      grid: { left: 50, right: 20, top: 24, bottom: 40 },
      xAxis: {
        type: "category",
        data: keys.map((k) => calcOutput.outputs[k].label_vi || k),
        axisLabel: { rotate: 12, fontSize: 10 },
      },
      yAxis: { type: "value" },
      series: [
        {
          type: "bar",
          data: keys.map((k) => calcOutput.outputs[k].value),
          itemStyle: { color: "#0B4F8A", borderRadius: [4, 4, 0, 0] },
        },
      ],
    };
  }, [calcOutput]);

  // Ch.6 IoT Telemetry simulated option (explicitly labeled as simulated educational model)
  const iotChartOption = useMemo(() => {
    const days = Array.from({ length: Math.max(5, Math.round(day4D / 5)) }, (_, i) => `Ngày ${(i + 1) * 5}`);
    const settlement = days.map((_, i) => Number((2.4 * Math.sqrt((i + 1) * 5) + i * 0.4).toFixed(2)));
    const porePressure = days.map((_, i) => Number((38 * (1 - Math.exp(-((i + 1) * 5) / 28))).toFixed(2)));
    return {
      tooltip: { trigger: "axis" },
      legend: { data: ["Độ lún tích lũy giả lập (mm)", "Áp lực nước lỗ rỗng giả lập (kPa)"], bottom: 0 },
      grid: { left: 45, right: 45, top: 24, bottom: 45 },
      xAxis: { type: "category", data: days },
      yAxis: [
        { type: "value", name: "Lún (mm)" },
        { type: "value", name: "kPa" },
      ],
      series: [
        { name: "Độ lún tích lũy giả lập (mm)", type: "line", smooth: true, data: settlement, itemStyle: { color: "#0B4F8A" } },
        { name: "Áp lực nước lỗ rỗng giả lập (kPa)", type: "line", smooth: true, yAxisIndex: 1, data: porePressure, itemStyle: { color: "#D97706" } },
      ],
    };
  }, [day4D]);

  return (
    <div className="min-h-screen bg-slate-50 py-6 px-4">
      <div className="mx-auto max-w-7xl space-y-6">
        {/* Header */}
        <div className="flex flex-wrap items-center justify-between gap-4 rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
          <div>
            <h1 className="text-xl font-extrabold text-slate-900">
              SmartBook Virtual Lab — Mô phỏng 3D & Thí nghiệm Tính toán Địa kỹ thuật
            </h1>
            <p className="text-xs text-slate-500 mt-0.5">
              45 mô hình quy trình theo sát giáo trình & 36 thiết bị 3D trực quan • Phân cấp minh bạch: Cấp 1 (Nguyên lý), Cấp 2 (Công thức kiểm chứng), Cấp 3 (Bộ giải chuyên sâu).
            </p>
          </div>

          <div className="flex flex-wrap gap-1.5 text-xs font-bold">
            <Link
              to="/equipment"
              className="inline-flex items-center gap-1.5 rounded-xl bg-amber-50 border border-amber-200 px-3.5 py-2 text-amber-900 hover:bg-amber-100 transition"
            >
              <Boxes className="h-3.5 w-3.5 text-amber-700" />
              Máy móc & Thiết bị 3D (36)
            </Link>
            {[
              { id: "sims", label: "Mô phỏng Thi công 3D", icon: Boxes },
              { id: "calc", label: "Công thức & Thí nghiệm ảo", icon: Calculator },
              { id: "case5", label: "Tình huống Hố móng C5", icon: ClipboardCheck },
              { id: "iot6", label: "BIM 4D & IoT C6", icon: Activity },
            ].map((t) => {
              const Icon = t.icon;
              return (
                <button
                  key={t.id}
                  type="button"
                  onClick={() => setTab(t.id as any)}
                  className={`inline-flex items-center gap-1.5 rounded-xl px-3.5 py-2 transition ${
                    tab === t.id ? "bg-[#0B4F8A] text-white shadow" : "bg-slate-100 text-slate-700 hover:bg-slate-200"
                  }`}
                >
                  <Icon className="h-3.5 w-3.5" />
                  {t.label}
                </button>
              );
            })}
          </div>
        </div>

        {/* TAB 1: 3D SIMULATIONS & INCIDENT WORKSPACE */}
        {tab === "sims" && (
          <div className="grid gap-6 lg:grid-cols-12">
            {/* Simulation Selector */}
            <aside className="lg:col-span-3 rounded-2xl border border-slate-200 bg-white p-4 shadow-sm space-y-3 h-fit">
              <div className="flex items-center justify-between">
                <h2 className="text-sm font-extrabold text-slate-900">Danh mục mô hình ({filteredSims.length})</h2>
                <button
                  type="button"
                  onClick={() => setCompareMode(!compareMode)}
                  className={`inline-flex items-center gap-1 rounded-lg px-2 py-1 text-[11px] font-bold ${
                    compareMode ? "bg-indigo-600 text-white" : "bg-slate-100 text-slate-700"
                  }`}
                >
                  <Columns className="h-3 w-3" /> So sánh 2 mô hình
                </button>
              </div>

              <select
                value={chapterFilter}
                onChange={(e) => setChapterFilter(e.target.value)}
                className="w-full rounded-lg border border-slate-200 px-2.5 py-1.5 text-xs font-semibold"
              >
                <option value="all">Tất cả 6 chương ({sims.length} quy trình)</option>
                <option value="1">Chương 1 – Khái niệm & Móng (3 mô hình)</option>
                <option value="2">Chương 2 – Xử lý nền yếu (15 mô hình)</option>
                <option value="3">Chương 3 – Xử lý nền thấm & Sự cố (6 mô hình)</option>
                <option value="4">Chương 4 – Thi công móng cọc & QC (10 mô hình)</option>
                <option value="5">Chương 5 – Bảo vệ hố móng & Top-Down (8 mô hình)</option>
                <option value="6">Chương 6 – BIM 4D, PLAXIS & IoT (3 mô hình)</option>
              </select>

              <input
                type="text"
                value={simSearch}
                onChange={(e) => setSimSearch(e.target.value)}
                placeholder="Tìm nhanh kỹ thuật (barrette, neo, bịt đáy, bấc thấm...)"
                className="w-full rounded-lg border border-slate-200 px-2.5 py-1.5 text-xs placeholder:text-slate-400 focus:border-sky-600 focus:outline-none"
              />

              <div className="space-y-1.5 max-h-[540px] overflow-y-auto pr-1">
                {filteredSims.map((s) => (
                  <button
                    key={s.id}
                    type="button"
                    onClick={() => setActiveSlug(s.slug)}
                    className={`w-full text-left rounded-xl border p-2.5 text-xs transition ${
                      activeSim?.slug === s.slug
                        ? "border-[#0B4F8A] bg-sky-50 text-[#0B4F8A] font-bold"
                        : "border-slate-200 hover:bg-slate-50 text-slate-700"
                    }`}
                  >
                    <div className="flex items-center justify-between text-[10px] text-slate-500 mb-0.5">
                      <span>Chương {s.chapter_number}</span>
                      <span className="rounded bg-indigo-50 px-1.5 py-0.5 text-indigo-700 font-semibold">
                        Cấp {s.simulation_level}
                      </span>
                    </div>
                    <div>{s.title}</div>
                  </button>
                ))}
              </div>
            </aside>

            {/* Active 3D Viewer(s) + Video + Incidents */}
            <div className="lg:col-span-9 space-y-5">
              {compareMode && activeSim && secondSim ? (
                <div className="space-y-3">
                  <div className="flex items-center gap-3 rounded-xl border border-indigo-200 bg-indigo-50 p-3 text-xs">
                    <span className="font-bold text-indigo-900">So sánh song song với:</span>
                    <select
                      value={compareSlug}
                      onChange={(e) => setCompareSlug(e.target.value)}
                      className="rounded-lg border border-indigo-200 bg-white px-2.5 py-1 font-semibold"
                    >
                      {sims.map((s) => (
                        <option key={s.slug} value={s.slug}>
                          Ch.{s.chapter_number} — {s.title}
                        </option>
                      ))}
                    </select>
                  </div>
                  <div className="grid md:grid-cols-2 gap-4">
                    <Web3DViewer simulation={activeSim} compact />
                    <Web3DViewer simulation={secondSim} compact />
                  </div>
                </div>
              ) : (
                activeSim && <Web3DViewer simulation={activeSim} />
              )}

              {/* Rendered Continuous Looping Blender 3D Video & Verified YouTube Construction Videos */}
              {(activeSim?.video_url || (activeSim?.youtube_refs && activeSim.youtube_refs.length > 0)) && (
                <div className="rounded-2xl border border-slate-200 bg-white p-4 shadow-sm space-y-3">
                  <div className="flex flex-wrap items-center justify-between gap-2">
                    <div className="flex flex-wrap items-center gap-2">
                      <button
                        type="button"
                        onClick={() => setVideoSourceTab("blender")}
                        className={`inline-flex items-center gap-1.5 rounded-lg px-3 py-1.5 text-xs font-extrabold transition ${
                          videoSourceTab === "blender"
                            ? "bg-purple-700 text-white shadow"
                            : "bg-slate-100 text-slate-700 hover:bg-slate-200"
                        }`}
                      >
                        <Film className="h-3.5 w-3.5" /> Video 3D Blender (Lặp liên tục)
                      </button>
                      {activeSim?.youtube_refs && activeSim.youtube_refs.length > 0 && (
                        <button
                          type="button"
                          onClick={() => setVideoSourceTab("youtube")}
                          className={`inline-flex items-center gap-1.5 rounded-lg px-3 py-1.5 text-xs font-extrabold transition ${
                            videoSourceTab === "youtube"
                              ? "bg-rose-600 text-white shadow"
                              : "bg-rose-50 text-rose-800 border border-rose-200 hover:bg-rose-100"
                          }`}
                        >
                          <Youtube className="h-3.5 w-3.5" /> Video Thực tế YouTube ({activeSim.youtube_refs.length})
                        </button>
                      )}
                    </div>

                    <div className="flex items-center gap-2 text-xs">
                      {videoSourceTab === "blender" && (
                        <div className="inline-flex items-center gap-1 rounded-lg bg-slate-100 px-2 py-1">
                          <span className="text-[11px] font-semibold text-slate-600">Tốc độ:</span>
                          {[0.5, 1, 1.5].map((sp) => (
                            <button
                              key={sp}
                              type="button"
                              onClick={() => setVideoSpeed(sp)}
                              className={`rounded px-1.5 py-0.5 text-[11px] font-bold ${
                                videoSpeed === sp ? "bg-purple-700 text-white" : "text-slate-600 hover:bg-slate-200"
                              }`}
                            >
                              {sp}x
                            </button>
                          ))}
                        </div>
                      )}
                      {activeSim.glb_url && (
                        <a
                          href={activeSim.glb_url}
                          download
                          className="font-semibold text-sky-700 hover:underline"
                        >
                          Tải mô hình .GLB
                        </a>
                      )}
                    </div>
                  </div>

                  {videoSourceTab === "blender" && activeSim.video_url && (
                    <video
                      ref={videoRef}
                      key={activeSim.video_url}
                      controls
                      autoPlay
                      loop
                      muted
                      playsInline
                      className="w-full max-h-[420px] rounded-xl bg-slate-950"
                    >
                      <source src={activeSim.video_url} type="video/mp4" />
                      {activeSim.captions_vtt_url && (
                        <track label="Tiếng Việt" kind="subtitles" srcLang="vi" src={activeSim.captions_vtt_url} default />
                      )}
                    </video>
                  )}

                  {videoSourceTab === "youtube" && activeSim.youtube_refs && activeSim.youtube_refs.length > 0 && (
                    <div className="space-y-2.5">
                      {activeSim.youtube_refs.length > 1 && (
                        <div className="flex flex-wrap gap-1.5">
                          {activeSim.youtube_refs.map((yt, idx) => (
                            <button
                              key={yt.video_id}
                              type="button"
                              onClick={() => setActiveYtIdx(idx)}
                              className={`rounded-lg px-2.5 py-1 text-xs font-semibold transition ${
                                activeYtIdx === idx
                                  ? "bg-rose-600 text-white"
                                  : "bg-slate-100 text-slate-700 hover:bg-slate-200"
                              }`}
                            >
                              Video {idx + 1}: {yt.channel}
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
                            <div className="flex flex-wrap items-center justify-between gap-2 rounded-lg bg-slate-50 px-3 py-2 text-xs text-slate-700 border border-slate-200">
                              <div>
                                <span className="font-bold text-slate-900">{curYt.title}</span>{" "}
                                <span className="text-slate-500">• Kênh: {curYt.channel}</span>
                                <div className="text-[11px] text-slate-600 mt-0.5">{curYt.note}</div>
                              </div>
                              <a
                                href={curYt.watch_url}
                                target="_blank"
                                rel="noreferrer"
                                className="inline-flex items-center gap-1 rounded-lg border border-rose-200 bg-rose-50 px-2.5 py-1 font-bold text-rose-700 hover:bg-rose-100"
                              >
                                <ExternalLink className="h-3.5 w-3.5" /> Mở YouTube
                              </a>
                            </div>
                          </div>
                        );
                      })()}
                    </div>
                  )}
                </div>
              )}

              {/* Incident Diagnostics Section */}
              {(activeSim as any)?.incident_scenarios?.length > 0 && (
                <div className="rounded-2xl border border-rose-200 bg-white p-5 shadow-sm space-y-3">
                  <div className="flex items-center gap-2 text-sm font-extrabold text-rose-900">
                    <AlertTriangle className="h-4 w-4 text-rose-600" />
                    Thư viện Nhận diện Sự cố & Biện pháp kiểm soát
                  </div>
                  <div className="grid md:grid-cols-2 gap-3">
                    {(activeSim as any).incident_scenarios.map((inc: any, i: number) => (
                      <div key={i} className="rounded-xl border border-rose-100 bg-rose-50/50 p-3.5 text-xs space-y-1.5">
                        <div className="font-bold text-rose-900 text-sm">{inc.title}</div>
                        <p><strong>Hiện tượng:</strong> {inc.phenomenon}</p>
                        <p><strong>Nguyên nhân kỹ thuật:</strong> {inc.causes}</p>
                        <p><strong>Cần kiểm tra:</strong> {inc.checks}</p>
                        <p><strong>Nguyên tắc xử lý:</strong> {inc.mitigation}</p>
                        {inc.safety_limit && (
                          <p className="text-[11px] font-semibold text-amber-900 bg-amber-100 px-2 py-1 rounded">
                            {inc.safety_limit}
                          </p>
                        )}
                      </div>
                    ))}
                  </div>
                </div>
              )}
            </div>
          </div>
        )}

        {/* TAB 2: CALCULATION PLUGIN API & FORMULA VERIFICATION */}
        {tab === "calc" && (
          <div className="grid gap-6 lg:grid-cols-12">
            <aside className="lg:col-span-4 rounded-2xl border border-slate-200 bg-white p-4 shadow-sm space-y-3 h-fit">
              <div className="flex items-center justify-between">
                <h2 className="text-sm font-extrabold text-slate-900">Công thức kiểm chứng ({calcs.length})</h2>
                <button
                  type="button"
                  onClick={runVerifyAll}
                  className="inline-flex items-center gap-1 rounded-lg bg-emerald-600 px-2.5 py-1 text-[11px] font-bold text-white hover:bg-emerald-700"
                >
                  <ShieldCheck className="h-3.5 w-3.5" /> Chạy 11 kiểm thử
                </button>
              </div>
              <div className="space-y-1.5 max-h-[540px] overflow-y-auto">
                {calcs.map((c) => (
                  <button
                    key={c.module_id}
                    type="button"
                    onClick={() => {
                      setActiveCalcId(c.module_id);
                      const initMap: Record<string, number> = {};
                      for (const p of c.parameters) initMap[p.name] = p.default;
                      setCalcInputs(initMap);
                    }}
                    className={`w-full text-left rounded-xl border p-2.5 text-xs ${
                      activeCalcId === c.module_id ? "border-[#0B4F8A] bg-sky-50 text-[#0B4F8A] font-bold" : "border-slate-200 hover:bg-slate-50"
                    }`}
                  >
                    <div className="text-[10px] text-slate-500">
                      Chương {c.chapter_number} • {c.equation_ref}
                    </div>
                    <div>{c.title_vi}</div>
                  </button>
                ))}
              </div>
            </aside>

            {activeCalc && (
              <div className="lg:col-span-8 space-y-5">
                <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm space-y-4">
                  <div className="flex flex-wrap items-center justify-between gap-2">
                    <div>
                      <span className="rounded-full bg-indigo-100 px-2.5 py-0.5 text-[11px] font-bold text-indigo-800">
                        Cấp {activeCalc.simulation_level} — Công thức tính kiểm chứng
                      </span>
                      <h2 className="text-lg font-extrabold text-slate-900 mt-1">{activeCalc.title_vi}</h2>
                    </div>
                    <span className="text-xs font-mono bg-slate-100 px-2.5 py-1 rounded">{activeCalc.equation_ref}</span>
                  </div>

                  {/* Original Formula & Technical Explanation */}
                  <div className="rounded-xl bg-slate-900 text-sky-100 p-3.5 font-mono text-sm overflow-x-auto">
                    {activeCalc.formula_latex}
                  </div>

                  <div className="grid md:grid-cols-2 gap-3 text-xs">
                    <div className="rounded-xl bg-slate-50 p-3 border border-slate-200">
                      <div className="font-bold text-slate-800 mb-1">Ý nghĩa kỹ thuật & Phạm vi áp dụng</div>
                      <p className="text-slate-600">{activeCalc.technical_meaning_vi}</p>
                      <p className="text-slate-600 mt-1"><strong>Áp dụng:</strong> {activeCalc.applicability_vi}</p>
                    </div>
                    <div className="rounded-xl bg-slate-50 p-3 border border-slate-200">
                      <div className="font-bold text-slate-800 mb-1">Các giả thiết bắt buộc</div>
                      <ul className="list-disc pl-4 space-y-0.5 text-slate-600">
                        {activeCalc.assumptions_vi.map((a: string, i: number) => (
                          <li key={i}>{a}</li>
                        ))}
                      </ul>
                    </div>
                  </div>

                  {/* Interactive Parameters */}
                  <div className="space-y-3 pt-2 border-t border-slate-200">
                    <h3 className="text-xs font-extrabold text-slate-800 uppercase">Thông số đầu vào (Kiểm tra đơn vị & miền hợp lệ)</h3>
                    <div className="grid sm:grid-cols-2 gap-3">
                      {activeCalc.parameters.map((pr: any) => (
                        <div key={pr.name} className="rounded-xl border border-slate-200 p-2.5 text-xs space-y-1">
                          <div className="flex justify-between font-semibold text-slate-800">
                            <span>{pr.symbol} — {pr.label_vi}</span>
                            <span className="text-sky-700 font-mono">{pr.unit}</span>
                          </div>
                          <input
                            type="number"
                            step="any"
                            min={pr.min_val}
                            max={pr.max_val}
                            value={calcInputs[pr.name] ?? pr.default}
                            onChange={(e) => handleCalcChange(pr.name, parseFloat(e.target.value))}
                            className="w-full rounded-lg border border-slate-200 px-2.5 py-1 font-mono text-sm"
                          />
                          <div className="text-[10px] text-slate-400">
                            Miền: [{pr.min_val}, {pr.max_val}] • {pr.description_vi}
                          </div>
                        </div>
                      ))}
                    </div>
                  </div>

                  {calcError && (
                    <div className="rounded-xl bg-rose-50 border border-rose-200 p-3 text-xs font-semibold text-rose-800">
                      {calcError}
                    </div>
                  )}

                  {/* Outputs & Warnings */}
                  {calcOutput?.outputs && (
                    <div className="space-y-3">
                      {calcOutput.warnings?.map((w: string, i: number) => (
                        <div key={i} className="rounded-xl bg-amber-50 border border-amber-200 p-2.5 text-xs text-amber-900">
                          {w}
                        </div>
                      ))}
                      <div className="grid sm:grid-cols-3 gap-2.5">
                        {Object.entries(calcOutput.outputs).map(([k, item]: [string, any]) => (
                          <div key={k} className="rounded-xl border border-sky-200 bg-sky-50/60 p-3">
                            <div className="text-[11px] text-slate-600">{item.label_vi || k}</div>
                            <div className="text-lg font-extrabold text-[#0B4F8A]">
                              {typeof item.value === "number" ? item.value.toLocaleString("vi-VN") : item.value}{" "}
                              <span className="text-xs font-normal text-slate-500">{item.unit}</span>
                            </div>
                          </div>
                        ))}
                      </div>
                      <div className="rounded-xl border border-slate-200 p-3 bg-white">
                        <EChartBox option={calcChartOption} />
                      </div>
                    </div>
                  )}
                </div>

                {verifyReport && (
                  <div className="rounded-2xl border border-emerald-200 bg-white p-4 shadow-sm text-xs space-y-2">
                    <div className="font-bold text-emerald-800 flex items-center gap-1.5">
                      <CheckCircle2 className="h-4 w-4" /> Kết quả kiểm thử độc lập các công thức ({verifyReport.results.length} bộ test)
                    </div>
                    <div className="grid sm:grid-cols-2 gap-2">
                      {verifyReport.results.map((r: any, idx: number) => (
                        <div key={idx} className="flex items-center justify-between rounded-lg bg-slate-50 px-3 py-1.5">
                          <span className="truncate font-medium">{r.test_name}</span>
                          <span className={`font-bold ${r.pass ? "text-emerald-700" : "text-rose-700"}`}>
                            {r.pass ? "PASS" : "FAIL"}
                          </span>
                        </div>
                      ))}
                    </div>
                  </div>
                )}
              </div>
            )}
          </div>
        )}

        {/* TAB 3: CHAPTER 5 URBAN EXCAVATION INTERACTIVE CASE STUDY */}
        {tab === "case5" && (
          <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm space-y-6">
            {caseStudy ? (
              <>
                <div className="flex flex-wrap items-start justify-between gap-4 border-b border-slate-200 pb-4">
                  <div>
                    <span className="rounded-full bg-amber-100 px-3 py-0.5 text-xs font-bold text-amber-900">
                      Bài tập tình huống gốc Chương 5 (Trang {caseStudy.pdf_page_index})
                    </span>
                    <h2 className="text-xl font-extrabold text-slate-900 mt-2">{caseStudy.title}</h2>
                  </div>
                  <Link
                    to={`/books/cong-nghe-xu-ly-nen-mong/read?page=${caseStudy.pdf_page_index}`}
                    className="inline-flex items-center gap-1.5 rounded-xl bg-sky-50 border border-sky-200 px-3 py-2 text-xs font-bold text-sky-800"
                  >
                    <BookOpen className="h-4 w-4" /> Mở trang đề bài gốc
                  </Link>
                </div>

                {/* Exact Verbatim Case Prompt */}
                <div className="rounded-xl bg-slate-50 border border-slate-200 p-4 text-xs leading-relaxed text-slate-800 whitespace-pre-line">
                  <div className="font-bold text-slate-900 mb-1">Dữ kiện đề bài nguyên bản từ giáo trình:</div>
                  {caseStudy.original_prompt}
                </div>

                {/* Safety Disclaimer Banner */}
                <div className="flex items-start gap-2.5 rounded-xl border border-rose-200 bg-rose-50 p-3.5 text-xs text-rose-900">
                  <ShieldAlert className="h-5 w-5 text-rose-600 shrink-0" />
                  <div>
                    <strong>Nguyên tắc an toàn kỹ thuật:</strong> {caseStudy.safety_disclaimer}
                  </div>
                </div>

                <div className="grid gap-6 lg:grid-cols-2">
                  {/* Step 1: Identify Missing Geological / Survey Conditions */}
                  <div className="space-y-3 rounded-xl border border-slate-200 p-4">
                    <h3 className="text-sm font-extrabold text-slate-900">
                      1. Xác định điều kiện bất lợi & dữ kiện khảo sát còn thiếu
                    </h3>
                    <p className="text-xs text-slate-500">
                      Sinh viên cần tự rà soát các thông tin còn thiếu trong đề bài trước khi đề xuất phương án thi công thực tế:
                    </p>
                    <div className="space-y-2 text-xs">
                      {(caseStudy.missing_survey_items || []).map((item: string, idx: number) => (
                        <label key={idx} className="flex items-start gap-2 rounded-lg bg-slate-50 p-2.5 cursor-pointer hover:bg-sky-50">
                          <input
                            type="checkbox"
                            checked={Boolean(checkedMissing[idx])}
                            onChange={(e) => setCheckedMissing({ ...checkedMissing, [idx]: e.target.checked })}
                            className="mt-0.5 accent-[#0B4F8A]"
                          />
                          <span>{item}</span>
                        </label>
                      ))}
                    </div>
                  </div>

                  {/* Step 2: Compare Retaining Wall Options */}
                  <div className="space-y-3 rounded-xl border border-slate-200 p-4">
                    <h3 className="text-sm font-extrabold text-slate-900">
                      2. So sánh các phương án tường chắn & chống đỡ hố móng
                    </h3>
                    <div className="space-y-2 text-xs max-h-80 overflow-y-auto">
                      {(caseStudy.options_catalog || []).map((opt: any) => {
                        const picked = selectedSupportIds.includes(opt.id);
                        return (
                          <div
                            key={opt.id}
                            onClick={() =>
                              setSelectedSupportIds((prev) =>
                                prev.includes(opt.id) ? prev.filter((x) => x !== opt.id) : [...prev, opt.id]
                              )
                            }
                            className={`cursor-pointer rounded-xl border p-3 transition ${
                              picked ? "border-[#0B4F8A] bg-sky-50" : "border-slate-200 hover:bg-slate-50"
                            }`}
                          >
                            <div className="flex items-center justify-between font-bold text-slate-900">
                              <span>{opt.name}</span>
                              {picked && <span className="text-sky-700 text-[11px]">✓ Đang so sánh</span>}
                            </div>
                            <p className="text-emerald-800 mt-1"><strong>Ưu điểm:</strong> {opt.pros}</p>
                            <p className="text-rose-800"><strong>Nhược điểm / Rủi ro:</strong> {opt.cons}</p>
                          </div>
                        );
                      })}
                    </div>
                  </div>
                </div>

                {/* Step 3: Student Engineering Argument & Evaluation */}
                <div className="rounded-xl border border-slate-200 p-4 space-y-3">
                  <h3 className="text-sm font-extrabold text-slate-900">
                    3. Trình bày lập luận lựa chọn biện pháp thi công & Kiểm soát an toàn hố móng
                  </h3>
                  <textarea
                    rows={5}
                    value={caseDraft}
                    onChange={(e) => setCaseDraft(e.target.value)}
                    placeholder="Phân tích điều kiện địa chất yếu (bùn sét, cát hạt nhỏ có mực nước ngầm -1m), nhà 3 tầng lân cận, đề xuất trình tự đào phân lớp kết hợp cừ Larsen / tường barrette / cọc xi măng đất, biện pháp hạ mực nước ngầm có kiểm soát và quan trắc lún nghiêng..."
                    className="w-full rounded-xl border border-slate-200 p-3 text-xs"
                  />
                  <div className="flex flex-wrap gap-2">
                    <button
                      type="button"
                      onClick={() => saveCaseResponse(false)}
                      className="rounded-xl border border-slate-300 px-4 py-2 text-xs font-bold text-slate-700 hover:bg-slate-50"
                    >
                      Lưu bản nháp & Nhận gợi ý cải thiện
                    </button>
                    <button
                      type="button"
                      onClick={() => saveCaseResponse(true)}
                      className="rounded-xl bg-[#0B4F8A] px-4 py-2 text-xs font-bold text-white hover:bg-sky-800"
                    >
                      Nộp bài lập luận
                    </button>
                  </div>

                  {caseFeedback && (
                    <div className="rounded-xl bg-sky-50 border border-sky-200 p-3.5 text-xs space-y-1.5">
                      <div className="font-bold text-sky-900">Đánh giá mức độ đầy đủ: {caseFeedback.completeness_label}</div>
                      {caseFeedback.strengths?.map((s: string, i: number) => (
                        <div key={i} className="text-emerald-800">✓ {s}</div>
                      ))}
                      {caseFeedback.gaps_to_improve?.map((g: string, i: number) => (
                        <div key={i} className="text-amber-900">→ Gợi ý bổ sung: {g}</div>
                      ))}
                    </div>
                  )}
                </div>
              </>
            ) : !user ? (
              <AuthGateCard
                title="Đăng nhập để thực hành Bài tập Tình huống Chương 5"
                description="Bài tập tình huống bảo vệ hố móng đô thị Chương 5 sử dụng dữ kiện nguyên bản từ giáo trình đã bảo mật bản quyền. Vui lòng đăng nhập tài khoản Sinh viên hoặc Giảng viên để mở đề bài và lưu phương án phân tích."
              />
            ) : (
              <div className="p-6 text-center text-xs text-slate-500">Không tìm thấy dữ liệu bài tập tình huống Chương 5.</div>
            )}
          </div>
        )}

        {/* TAB 4: CHAPTER 6 BIM 4D & SIMULATED IOT DASHBOARD */}
        {tab === "iot6" && (
          <div className="space-y-6">
            <div className="rounded-2xl border border-amber-300 bg-amber-50 p-4 text-xs text-amber-950 flex items-start gap-2.5">
              <AlertTriangle className="h-5 w-5 text-amber-700 shrink-0" />
              <div>
                <strong>NHÃN DỮ LIỆU MÔ PHỎNG GIÁO DỤC (SIMULATED TELEMETRY — CHƯƠNG 6):</strong> Biểu đồ quan trắc lún, chuyển vị nghiêng và áp lực nước lỗ rỗng dưới đây sử dụng dữ liệu giả lập theo tiến độ BIM 4D phục vụ minh họa nguyên lý chuyển đổi số, không phải số liệu cảm biến hiện trường hay kết quả phân tích phần tử hữu hạn PLAXIS thực tế.
              </div>
            </div>

            <div className="grid gap-6 lg:grid-cols-12">
              <div className="lg:col-span-5 rounded-2xl border border-slate-200 bg-white p-5 shadow-sm space-y-4">
                <h2 className="text-base font-extrabold text-slate-900">Điều khiển tiến độ BIM 4D công trường nền móng</h2>
                <div>
                  <div className="flex justify-between text-xs font-bold mb-1">
                    <span>Tiến độ giả lập: Ngày {day4D} / 90</span>
                    <span className="text-sky-700">
                      {day4D <= 25
                        ? "Giai đoạn 1: Thi công tường vây & hạ cọc"
                        : day4D <= 60
                        ? "Giai đoạn 2: Đào đất & lắp hệ giằng chống"
                        : "Giai đoạn 3: Đổ bản đáy & quan trắc nghiệm thu"}
                    </span>
                  </div>
                  <input
                    type="range"
                    min={10}
                    max={90}
                    step={5}
                    value={day4D}
                    onChange={(e) => setDay4D(parseInt(e.target.value, 10))}
                    className="w-full accent-[#0B4F8A]"
                  />
                </div>

                <div className="rounded-xl border border-slate-200 p-3.5 text-xs space-y-2 bg-slate-50">
                  <div className="font-bold text-slate-900">Liên kết Hệ thống Quản lý Tài liệu (DMS minh họa)</div>
                  <ul className="space-y-1 text-slate-600">
                    <li>• Hồ sơ khảo sát địa chất (KSDC-2026-Rev2.pdf)</li>
                    <li>• Bản vẽ thi công tường vây BIM-LOD350 (TV-401.ifc)</li>
                    <li>• Biên bản kiểm tra xung đột Clash Report (#CR-04)</li>
                    <li>• Nhật ký quan trắc Inclinometer giả lập (Ngày {day4D})</li>
                  </ul>
                </div>
              </div>

              <div className="lg:col-span-7 rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
                <h3 className="text-sm font-extrabold text-slate-900 mb-2">
                  Dashboard Giám sát IoT Giả lập (Theo dõi diễn biến theo tiến độ BIM 4D)
                </h3>
                <EChartBox option={iotChartOption} heightClass="h-72" />
              </div>
            </div>
          </div>
        )}
      </div>
    </div>
  );
};
