import React, { useEffect, useState } from "react";
import {
  Activity,
  Box,
  Cpu,
  FileCode2,
  Film,
  Layers,
  Play,
  RefreshCw,
  RotateCcw,
  StopCircle,
  Terminal,
} from "lucide-react";
import { apiFetch, withMediaToken } from "../lib/api";
import { useApp } from "../context/AppContext";

export const Factory3DPage: React.FC = () => {
  const { user, showToast } = useApp();
  const [doctor, setDoctor] = useState<any>(null);
  const [assets, setAssets] = useState<any[]>([]);
  const [scenes, setScenes] = useState<any[]>([]);
  const [jobs, setJobs] = useState<any[]>([]);
  const [selectedSceneId, setSelectedSceneId] = useState<string>("");
  const [profileName, setProfileName] = useState<string>("draft");
  const [activeLog, setActiveLog] = useState<string>("");
  const [activeJobId, setActiveJobId] = useState<string>("");
  const [assetCat, setAssetCat] = useState<string>("all");

  const loadData = async () => {
    try {
      const [aRes, sRes, jRes] = await Promise.all([
        apiFetch<{ items: any[] }>("/factory/assets"),
        apiFetch<{ items: any[] }>("/factory/scenes"),
        apiFetch<{ items: any[] }>("/factory/jobs"),
      ]);
      setAssets(aRes.items);
      setScenes(sRes.items);
      setJobs(jRes.items);
      if (sRes.items.length > 0 && !selectedSceneId) {
        setSelectedSceneId(sRes.items[0].scene_id);
      }
    } catch (e) {
      console.error(e);
    }
  };

  useEffect(() => {
    loadData();
    const timer = setInterval(() => {
      apiFetch<{ items: any[] }>("/factory/jobs").then((r) => setJobs(r.items)).catch(() => undefined);
    }, 3500);
    return () => clearInterval(timer);
  }, []);

  const runDoctor = async () => {
    try {
      const res = await apiFetch("/system/doctor");
      setDoctor(res);
      showToast("Đã kiểm tra môi trường Blender / FFmpeg / GPU.");
    } catch (err: any) {
      showToast(err.message || "Cần quyền Giảng viên / Producer / Admin để chạy Doctor.");
    }
  };

  const launchRenderJob = async () => {
    if (!user) {
      showToast("Đăng nhập tài khoản giảng viên hoặc quản trị viên để khởi chạy Render Job Blender.");
      return;
    }
    try {
      const res = await apiFetch<any>("/factory/jobs", {
        method: "POST",
        body: JSON.stringify({ scene_id: selectedSceneId, profile_name: profileName }),
      });
      showToast(`Đã xếp hàng Render Job ${res.id} (${profileName}).`);
      await loadData();
    } catch (err: any) {
      showToast(err.message);
    }
  };

  const viewLog = async (jobId: string) => {
    setActiveJobId(jobId);
    const res = await apiFetch<{ log: string }>(`/factory/jobs/${jobId}/log`);
    setActiveLog(res.log);
  };

  const activeScene = scenes.find((s) => s.scene_id === selectedSceneId);
  const filteredAssets = assetCat === "all" ? assets : assets.filter((a) => a.category === assetCat);

  return (
    <div className="min-h-screen bg-slate-50 py-6 px-4">
      <div className="mx-auto max-w-7xl space-y-6">
        {/* Header & Environment Doctor */}
        <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm flex flex-wrap items-center justify-between gap-4">
          <div>
            <h1 className="text-xl font-extrabold text-slate-900">
              SmartBook 3D Factory — Xưởng Sản xuất Mô hình & Video Blender Automation
            </h1>
            <p className="text-xs text-slate-500 mt-0.5">
              Sử dụng Blender Python API (bpy) + JSON SceneSpec Schema + FFmpeg để kết xuất .blend, .glb, PNG sequence, .mp4 và phụ đề .vtt/.srt thực tế.
            </p>
          </div>
          <button
            type="button"
            onClick={runDoctor}
            className="inline-flex items-center gap-1.5 rounded-xl bg-slate-900 px-4 py-2 text-xs font-bold text-white hover:bg-slate-800"
          >
            <Activity className="h-4 w-4 text-emerald-400" /> Chạy Kiểm tra Môi trường (Doctor)
          </button>
        </div>

        {doctor && (
          <div className="rounded-2xl border border-emerald-200 bg-emerald-50/70 p-4 text-xs grid sm:grid-cols-4 gap-3">
            <div><strong>Blender:</strong> {doctor.blender_version || doctor.blender_ok ? "Sẵn sàng (4.5 LTS)" : "Kiểm tra lại"}</div>
            <div><strong>EEVEE / Cycles:</strong> {doctor.blender_engines?.join(", ") || "BLENDER_EEVEE_NEXT"}</div>
            <div><strong>FFmpeg:</strong> {doctor.ffmpeg_ok ? "Sẵn sàng" : "Thiếu"}</div>
            <div><strong>GPU / OS:</strong> {doctor.gpu_name || doctor.os}</div>
          </div>
        )}

        {/* SceneSpec Selector + Dispatch Render Job */}
        <div className="grid gap-6 lg:grid-cols-12">
          <div className="lg:col-span-5 rounded-2xl border border-slate-200 bg-white p-5 shadow-sm space-y-4 text-xs">
            <div className="flex items-center gap-2 text-sm font-extrabold text-slate-900">
              <FileCode2 className="h-4 w-4 text-sky-700" /> Hàng đợi Render Blender & SceneSpec
            </div>

            <div className="space-y-2">
              <label className="font-bold text-slate-700">Chọn kịch bản cảnh 3D (SceneSpec):</label>
              <select
                value={selectedSceneId}
                onChange={(e) => setSelectedSceneId(e.target.value)}
                className="w-full rounded-xl border border-slate-200 px-3 py-2 font-semibold"
              >
                {scenes.map((sc) => (
                  <option key={sc.scene_id} value={sc.scene_id}>
                    [{sc.chapter_ref || "Scene"}] {sc.name} ({sc.scene_id})
                  </option>
                ))}
              </select>
            </div>

            <div className="space-y-2">
              <label className="font-bold text-slate-700">Cấu hình kết xuất (Render Profile):</label>
              <div className="grid grid-cols-2 gap-2">
                {[
                  ["draft", "Draft (720p kiểm tra nhanh)"],
                  ["standard", "Standard (1080p giảng dạy)"],
                  ["high_quality", "High Quality (Cycles / Full HD)"],
                  ["mobile", "Mobile (480p tối ưu dung lượng)"],
                ].map(([id, lbl]) => (
                  <button
                    key={id}
                    type="button"
                    onClick={() => setProfileName(id)}
                    className={`rounded-xl border p-2 text-left transition ${
                      profileName === id ? "border-[#0B4F8A] bg-sky-50 font-bold text-[#0B4F8A]" : "border-slate-200 hover:bg-slate-50"
                    }`}
                  >
                    {lbl}
                  </button>
                ))}
              </div>
            </div>

            <button
              type="button"
              onClick={launchRenderJob}
              className="w-full inline-flex items-center justify-center gap-2 rounded-xl bg-[#0B4F8A] py-2.5 font-bold text-white hover:bg-sky-800"
            >
              <Play className="h-4 w-4" /> Khởi chạy Render Blender nền thực tế
            </button>

            {activeScene && (
              <div className="rounded-xl bg-slate-900 text-sky-100 p-3 font-mono text-[11px] max-h-60 overflow-auto">
                <div className="text-slate-400 mb-1">// SceneSpec JSON: {activeScene.scene_id}</div>
                {JSON.stringify(activeScene.spec, null, 2)}
              </div>
            )}
          </div>

          {/* Real Render Job Queue & Output Inspector */}
          <div className="lg:col-span-7 space-y-4">
            <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm space-y-3 text-xs">
              <div className="flex items-center justify-between">
                <h2 className="text-sm font-extrabold text-slate-900 flex items-center gap-2">
                  <Cpu className="h-4 w-4 text-purple-700" /> Nhật ký tiến độ Render Jobs ({jobs.length})
                </h2>
                <button
                  type="button"
                  onClick={loadData}
                  className="inline-flex items-center gap-1 rounded-lg border border-slate-200 px-2.5 py-1 font-semibold hover:bg-slate-50"
                >
                  <RefreshCw className="h-3 w-3" /> Làm mới
                </button>
              </div>

              {jobs.length === 0 ? (
                <div className="rounded-xl bg-slate-50 p-6 text-center text-slate-500">
                  Chưa có Render Job trong hàng đợi. Chọn một SceneSpec ở bên trái để khởi chạy.
                </div>
              ) : (
                <div className="space-y-3">
                  {jobs.map((j) => (
                    <div key={j.id} className="rounded-xl border border-slate-200 p-3.5 space-y-2">
                      <div className="flex flex-wrap items-center justify-between gap-2">
                        <div>
                          <span className="font-bold text-slate-900 text-sm">{j.scene_name}</span>
                          <span className="ml-2 rounded bg-slate-100 px-2 py-0.5 text-[10px] font-mono">{j.profile_name}</span>
                        </div>
                        <span
                          className={`rounded-full px-2.5 py-0.5 text-[10px] font-bold uppercase ${
                            j.status === "completed"
                              ? "bg-emerald-100 text-emerald-800"
                              : j.status === "failed"
                              ? "bg-rose-100 text-rose-800"
                              : "bg-amber-100 text-amber-900"
                          }`}
                        >
                          {j.status} • {j.progress_pct}% ({j.current_frame}/{j.total_frames})
                        </span>
                      </div>

                      <div className="h-2 w-full rounded-full bg-slate-100 overflow-hidden">
                        <div className="h-full bg-[#0B4F8A] transition-all" style={{ width: `${j.progress_pct}%` }} />
                      </div>

                      <div className="flex flex-wrap items-center gap-2 pt-1">
                        <button
                          type="button"
                          onClick={() => viewLog(j.id)}
                          className="inline-flex items-center gap-1 rounded border border-slate-200 px-2 py-1 font-semibold hover:bg-slate-50"
                        >
                          <Terminal className="h-3 w-3" /> Xem log thực tế
                        </button>
                        {j.status === "rendering" && (
                          <button
                            type="button"
                            onClick={() => apiFetch(`/factory/jobs/${j.id}/cancel`, { method: "POST" }).then(loadData)}
                            className="inline-flex items-center gap-1 rounded border border-rose-200 px-2 py-1 text-rose-700 font-semibold"
                          >
                            <StopCircle className="h-3 w-3" /> Hủy job
                          </button>
                        )}
                        {(j.status === "failed" || j.status === "cancelled") && (
                          <button
                            type="button"
                            onClick={() => apiFetch(`/factory/jobs/${j.id}/resume`, { method: "POST" }).then(loadData)}
                            className="inline-flex items-center gap-1 rounded border border-sky-200 px-2 py-1 text-sky-800 font-semibold"
                          >
                            <RotateCcw className="h-3 w-3" /> Chạy tiếp từ frame thiếu
                          </button>
                        )}
                        {j.outputs?.video_url && (
                          <a href={withMediaToken(j.outputs.video_url)} target="_blank" rel="noreferrer" className="text-sky-700 font-bold hover:underline flex items-center gap-1">
                            <Film className="h-3 w-3" /> Tải MP4
                          </a>
                        )}
                        {j.outputs?.glb_url && (
                          <a href={withMediaToken(j.outputs.glb_url)} download className="text-indigo-700 font-bold hover:underline flex items-center gap-1">
                            <Box className="h-3 w-3" /> Tải GLB
                          </a>
                        )}
                      </div>

                      {j.outputs?.video_url && (
                        <video controls className="w-full max-h-60 rounded-lg border border-slate-200 mt-2 bg-black">
                          <source src={withMediaToken(j.outputs.video_url)} type="video/mp4" />
                          {j.outputs?.captions_vtt_url && (
                            <track label="Tiếng Việt" kind="subtitles" srcLang="vi" src={withMediaToken(j.outputs.captions_vtt_url)} default />
                          )}
                        </video>
                      )}
                    </div>
                  ))}
                </div>
              )}
            </div>

            {activeLog && (
              <div className="rounded-2xl border border-slate-200 bg-slate-900 p-4 text-slate-200 font-mono text-[11px] max-h-60 overflow-auto">
                <div className="text-emerald-400 font-bold mb-1">Blender Render Log — Job {activeJobId}</div>
                <pre className="whitespace-pre-wrap">{activeLog}</pre>
              </div>
            )}
          </div>
        </div>

        {/* Shared 3D Asset Library Catalog */}
        <section className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm space-y-4 text-xs">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <h2 className="text-sm font-extrabold text-slate-900 flex items-center gap-2">
              <Layers className="h-4 w-4 text-sky-700" /> Thư viện Tài sản 3D Dùng chung ({assets.length} tài sản)
            </h2>
            <div className="flex flex-wrap gap-1.5">
              {["all", "equipment", "component", "geology", "annotation"].map((cat) => (
                <button
                  key={cat}
                  type="button"
                  onClick={() => setAssetCat(cat)}
                  className={`rounded-lg px-2.5 py-1 font-bold uppercase ${
                    assetCat === cat ? "bg-[#0B4F8A] text-white" : "bg-slate-100 text-slate-700"
                  }`}
                >
                  {cat}
                </button>
              ))}
            </div>
          </div>
          <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
            {filteredAssets.map((a) => (
              <div key={a.id} className="rounded-xl border border-slate-200 bg-slate-50/70 overflow-hidden flex flex-col justify-between">
                <div>
                  {a.thumbnail_path && (
                    <img
                      src={a.thumbnail_path}
                      alt={a.name}
                      loading="lazy"
                      className="w-full h-36 object-cover bg-slate-900 border-b border-slate-200"
                    />
                  )}
                  <div className="p-3 space-y-1">
                    <div className="flex items-center justify-between">
                      <span className="font-mono text-[10px] font-bold text-sky-800">{a.code}</span>
                      <span className="rounded bg-white border px-1.5 py-0.5 text-[10px] uppercase">{a.category}</span>
                    </div>
                    <div className="font-bold text-slate-900">{a.name}</div>
                    <div className="text-slate-600 line-clamp-2">{a.description}</div>
                  </div>
                </div>
                <div className="px-3 pb-3 pt-1.5 border-t border-slate-200 flex items-center justify-between text-[10px] text-slate-500">
                  <span>{a.format} • {a.license}</span>
                  <a href={`/equipment?asset=${a.code}`} className="font-bold text-sky-700 hover:underline">
                    Xem 3D →
                  </a>
                </div>
              </div>
            ))}
          </div>
        </section>
      </div>
    </div>
  );
};
