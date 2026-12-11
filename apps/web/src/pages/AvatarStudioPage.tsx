import React, { useEffect, useState } from "react";
import { Activity, Cpu, Database, Film, Play, RefreshCw, ShieldCheck, Trash2, Upload } from "lucide-react";
import { apiFetch } from "../lib/api";
import { useApp } from "../context/AppContext";
import { AuthGateCard } from "../components/AuthGateCard";
import { AvatarPanel } from "../components/ui";
import { useAvatarTutor } from "../hooks/useAvatarTutor";

export const AvatarStudioPage: React.FC = () => {
  const { user, showToast } = useApp();
  const tutor = useAvatarTutor("sidebar");

  const [avatars, setAvatars] = useState<any[]>([]);
  const [prep, setPrep] = useState<any>(null);
  const [health, setHealth] = useState<any>(null);
  const [cacheSummary, setCacheSummary] = useState<any>(null);

  const [testText, setTestText] = useState(
    "Xin chào sinh viên Trường Đại học Thủy lợi. Ở Mục 4.2, khi thi công cọc khoan nhồi BTCT cần dùng dung dịch Bentonite và đổ bê tông bằng ống Tremie."
  );
  const [testMode, setTestMode] = useState<"viseme" | "prerender">("viseme");
  const [lastResult, setLastResult] = useState<any>(null);
  const [testing, setTesting] = useState(false);

  const [uploadStateName, setUploadStateName] = useState("idle");
  const [uploadFile, setUploadFile] = useState<File | null>(null);

  const loadAll = async () => {
    try {
      const [avRes, hlRes] = await Promise.all([
        apiFetch<{ items: any[] }>("/avatar/list"),
        apiFetch("/avatar/health").catch(() => null),
      ]);
      setAvatars(avRes.items || []);
      setHealth(hlRes);
      const [prRes, caRes] = await Promise.all([
        apiFetch("/avatar/preparation").catch(() => null),
        apiFetch("/avatar/cache/summary").catch(() => null),
      ]);
      setPrep(prRes);
      setCacheSummary(caRes);
    } catch (err: any) {
      showToast(err.message || "Không tải được trạng thái Avatar Runtime");
    }
  };

  useEffect(() => {
    if (user) loadAll();
  }, [user]);

  const handleTestSpeak = async (e: React.FormEvent) => {
    e.preventDefault();
    setTesting(true);
    try {
      const res = await tutor.speakText(testText, { mode: testMode, speakingState: "explaining" });
      if (!res) return;
      setLastResult(res);
      await loadAll();
      showToast(`Đã tạo thử nghiệm (${res.mode}) thành công!`);
    } catch (err: any) {
      showToast(err.message || "Lỗi tổng hợp giọng nói / Lipsync");
    } finally {
      setTesting(false);
    }
  };

  const handleUploadState = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!uploadFile) return;
    const fd = new FormData();
    fd.append("state_name", uploadStateName);
    fd.append("file", uploadFile);
    try {
      await apiFetch("/avatar/upload-state", { method: "POST", body: fd });
      showToast(`Đã cập nhật video trạng thái '${uploadStateName}' thành công.`);
      setUploadFile(null);
      await loadAll();
    } catch (err: any) {
      showToast(err.message || "Tải lên video Flow thất bại");
    }
  };

  if (!user) {
    return (
      <AuthGateCard
        title="Đăng nhập Giảng viên / Quản trị để mở TLU Avatar Studio"
        description="Quản lý nhân vật nữ sinh viên TLU từ Google Flow, kiểm tra sức khỏe GPU MuseTalk CUDA, từ điển phát âm và bộ nhớ đệm Lipsync."
      />
    );
  }

  const primaryAvatar = avatars[0];

  return (
    <div className="min-h-screen bg-[var(--tlu-bg)] py-6 px-4">
      <div className="mx-auto max-w-7xl space-y-6">
        <div className="flex flex-wrap items-center justify-between gap-4 rounded-2xl border border-[var(--tlu-border)] bg-[var(--tlu-surface)] p-5 shadow-sm">
          <div>
            <h1 className="text-xl font-extrabold text-[var(--tlu-text)]">
              TLU AI Tutor Studio — Quản lý Nhân vật, TTS Tiếng Việt & MuseTalk Lipsync
            </h1>
            <p className="text-xs text-[var(--tlu-text-muted)] mt-0.5">
              Tái sử dụng đồng nhất nhân vật Google Flow (TLU AI Kiosk V2.0) • Đồng bộ một đồng hồ âm thanh • 3 chế độ (Pre-render CUDA, Stream, Viseme Bank).
            </p>
          </div>
          <button
            type="button"
            onClick={loadAll}
            className="inline-flex items-center gap-1.5 rounded-xl border border-[var(--tlu-border)] px-3.5 py-2 text-xs font-bold text-[var(--tlu-text)] hover:bg-slate-50"
          >
            <RefreshCw className="h-3.5 w-3.5" /> Làm mới trạng thái
          </button>
        </div>

        <div className="grid gap-6 lg:grid-cols-12">
          {/* Left: Live Avatar Stage & Interactive Lipsync Tester */}
          <div className="lg:col-span-5 space-y-4">
            <AvatarPanel
              avatarName={primaryAvatar?.display_name || "Minh Anh — Trợ giảng AI TLU"}
              portraitUrl={primaryAvatar?.portrait_url || "/storage/avatars/tlu_nu_sinh_v1/avatar_portrait.png"}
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

            <form onSubmit={handleTestSpeak} className="rounded-2xl border border-[var(--tlu-border)] bg-[var(--tlu-surface)] p-4 shadow-sm space-y-3 text-xs">
              <div className="font-extrabold text-[var(--tlu-text)] flex items-center gap-1.5">
                <Play className="h-4 w-4 text-[var(--tlu-primary)]" /> Kiểm thử Phát âm & Đồng bộ Môi
              </div>
              <textarea
                rows={3}
                value={testText}
                onChange={(e) => setTestText(e.target.value)}
                className="w-full rounded-xl border border-[var(--tlu-border)] p-2.5 text-xs"
              />
              <div className="flex flex-wrap items-center gap-2">
                <select
                  value={testMode}
                  onChange={(e) => setTestMode(e.target.value as any)}
                  className="rounded-lg border border-[var(--tlu-border)] px-2.5 py-1.5 font-semibold"
                >
                  <option value="viseme">Chế độ Viseme Bank + Piper Offline (Tức thì)</option>
                  <option value="prerender">Chế độ Pre-render MuseTalk 1.5 CUDA MP4</option>
                </select>
                <button
                  type="submit"
                  disabled={testing}
                  className="ml-auto rounded-xl bg-[var(--tlu-primary)] px-4 py-2 font-bold text-white hover:opacity-95 disabled:opacity-50"
                >
                  {testing ? "Đang xử lý..." : "Chạy thử nghiệm"}
                </button>
              </div>
              {lastResult && (
                <div className="rounded-xl bg-slate-50 border border-slate-200 p-3 space-y-1 text-[11px]">
                  <div><strong>Văn bản đọc (đã chuẩn hóa):</strong> {lastResult.spoken_text}</div>
                  <div className="text-slate-600">
                    Chế độ: <strong>{lastResult.mode}</strong> • Thời lượng: {lastResult.duration_sec}s
                    {lastResult.av_sync_metrics?.start_offset_ms !== undefined && (
                      <> • Độ lệch A/V đo thực tế: <strong>{lastResult.av_sync_metrics.start_offset_ms} ms</strong></>
                    )}
                    {lastResult.vram_peak_mb ? <> • Peak VRAM: {lastResult.vram_peak_mb} MB</> : null}
                  </div>
                </div>
              )}
            </form>
          </div>

          {/* Right: Hardware Health, Flow Assets, Upload & 12-Key Cache */}
          <div className="lg:col-span-7 space-y-5">
            {/* GPU / Binary Health */}
            <div className="rounded-2xl border border-[var(--tlu-border)] bg-[var(--tlu-surface)] p-5 shadow-sm space-y-3 text-xs">
              <h2 className="text-sm font-extrabold text-[var(--tlu-text)] flex items-center gap-2">
                <Cpu className="h-4 w-4 text-[var(--tlu-primary)]" /> Trạng thái Phần cứng & Bộ lập lịch GPU
              </h2>
              {health ? (
                <div className="grid sm:grid-cols-2 gap-3">
                  <div className="rounded-xl border border-slate-200 bg-slate-50 p-3 space-y-1">
                    <div className="font-bold text-slate-900">GPU & VRAM (nvidia-smi thực tế)</div>
                    {health.gpu?.available ? (
                      <div className="text-slate-700 space-y-0.5">
                        <div>{health.gpu.name}</div>
                        <div>VRAM đang dùng: <strong>{health.gpu.vram_used_mb} / {health.gpu.vram_total_mb} MB</strong></div>
                        <div>Tải GPU: {health.gpu.gpu_utilization_pct}% • Nhiệt độ: {health.gpu.temperature_c}°C</div>
                      </div>
                    ) : (
                      <div className="text-amber-700">Chế độ CPU / Không phát hiện GPU CUDA</div>
                    )}
                  </div>
                  <div className="rounded-xl border border-slate-200 bg-slate-50 p-3 space-y-1">
                    <div className="font-bold text-slate-900 flex items-center gap-1">
                      <Activity className="h-3.5 w-3.5 text-emerald-700" /> Thành phần Runtime
                    </div>
                    <div>Piper TTS Offline: <strong>{health.piper_offline_available ? "Sẵn sàng" : "Thiếu"}</strong></div>
                    <div>MuseTalk 1.5 CUDA: <strong>{health.musetalk_cuda_ready ? "Sẵn sàng" : "Dự phòng Viseme Bank"}</strong></div>
                    <div>FFmpeg: <strong>{health.ffmpeg_available ? "Sẵn sàng" : "Thiếu"}</strong> • CPU: {health.cpu_percent}%</div>
                    {prep && (
                      <div>Frame Cache đã chuẩn bị: <strong>{prep.musetalk_prepared_frames || prep.viseme_frame_count} frames</strong></div>
                    )}
                  </div>
                </div>
              ) : (
                <p className="text-slate-500">Đang kiểm tra phần cứng...</p>
              )}
            </div>

            {/* Flow State Assets & Custom Flow Upload */}
            <div className="rounded-2xl border border-[var(--tlu-border)] bg-[var(--tlu-surface)] p-5 shadow-sm space-y-4 text-xs">
              <div className="flex items-center justify-between">
                <h2 className="text-sm font-extrabold text-[var(--tlu-text)] flex items-center gap-2">
                  <Film className="h-4 w-4 text-[var(--tlu-primary)]" /> Video Trạng thái Google Flow Nguyên bản
                </h2>
                {primaryAvatar?.is_ready && (
                  <span className="inline-flex items-center gap-1 rounded-full bg-emerald-50 border border-emerald-200 px-2.5 py-0.5 font-bold text-emerald-800">
                    <ShieldCheck className="h-3.5 w-3.5" /> Đã xác minh nhân vật gốc
                  </span>
                )}
              </div>
              <div className="grid grid-cols-2 sm:grid-cols-3 gap-2.5">
                {primaryAvatar?.states &&
                  Object.entries(primaryAvatar.states).map(([stName, info]: any) => (
                    <div key={stName} className="rounded-xl border border-slate-200 p-2 space-y-1.5 bg-slate-50">
                      <video
                        src={info.url}
                        muted
                        loop
                        playsInline
                        controls
                        className="w-full h-24 rounded-lg object-cover bg-black"
                      />
                      <div className="flex items-center justify-between font-bold text-[11px]">
                        <span>{stName}</span>
                        <span className="text-slate-500">{info.duration_sec}s</span>
                      </div>
                    </div>
                  ))}
              </div>

              <form onSubmit={handleUploadState} className="border-t border-slate-200 pt-3 flex flex-wrap items-center gap-2">
                <span className="font-bold text-slate-700">Cập nhật video Flow mới (Admin):</span>
                <select
                  value={uploadStateName}
                  onChange={(e) => setUploadStateName(e.target.value)}
                  className="rounded-lg border border-slate-200 px-2 py-1"
                >
                  {["idle", "listening", "thinking", "greeting", "speaking", "speaking_neutral"].map((s) => (
                    <option key={s} value={s}>{s}</option>
                  ))}
                </select>
                <input type="file" accept=".mp4" onChange={(e) => setUploadFile(e.target.files?.[0] || null)} />
                <button
                  type="submit"
                  disabled={!uploadFile}
                  className="inline-flex items-center gap-1 rounded-lg bg-[#0B4F8A] px-3 py-1.5 font-bold text-white disabled:opacity-50"
                >
                  <Upload className="h-3.5 w-3.5" /> Tải lên
                </button>
              </form>
            </div>

            {/* 12-Key Avatar Media Cache */}
            {cacheSummary && (
              <div className="rounded-2xl border border-[var(--tlu-border)] bg-[var(--tlu-surface)] p-5 shadow-sm space-y-3 text-xs">
                <div className="flex items-center justify-between">
                  <h2 className="text-sm font-extrabold text-[var(--tlu-text)] flex items-center gap-2">
                    <Database className="h-4 w-4 text-[var(--tlu-primary)]" />
                    Bộ nhớ đệm Video Avatar ({cacheSummary.total_entries} mục · {cacheSummary.total_size_mb} MB)
                  </h2>
                  <span className="text-[11px] text-slate-500">
                    Dùng chung: {cacheSummary.shared_entries} • Cá nhân: {cacheSummary.personal_entries}
                  </span>
                </div>
                <div className="space-y-1.5 max-h-52 overflow-y-auto">
                  {(cacheSummary.items || []).map((c: any) => (
                    <div key={c.id} className="flex items-center justify-between rounded-xl border border-slate-200 px-3 py-2">
                      <div className="truncate pr-2">
                        <span className="font-bold">{c.content_id || c.cache_key}</span>{" "}
                        <span className="text-slate-500">
                          • {c.lipsync_engine} • {c.is_personal ? "Cá nhân" : `Dùng chung (${c.access_scope})`} • {c.duration_sec}s ({c.size_mb} MB)
                        </span>
                      </div>
                      <button
                        type="button"
                        onClick={async () => {
                          await apiFetch(`/avatar/cache/${c.id}`, { method: "DELETE" });
                          loadAll();
                        }}
                        className="text-rose-600 hover:underline shrink-0"
                        title="Xóa khỏi cache"
                      >
                        <Trash2 className="h-3.5 w-3.5" />
                      </button>
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
};
