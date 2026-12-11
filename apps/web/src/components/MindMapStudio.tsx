import React, { useEffect, useMemo, useRef, useState } from "react";
import { Link } from "react-router-dom";
import {
  BookOpen,
  Boxes,
  Copy,
  Download,
  FileJson,
  GitBranch,
  LayoutGrid,
  Plus,
  RefreshCw,
  Save,
  Search,
  Sparkles,
  Trash2,
  ZoomIn,
  ZoomOut,
} from "lucide-react";
import { apiFetch } from "../lib/api";
import { useApp } from "../context/AppContext";

export interface MindNode {
  id: string;
  label: string;
  x: number;
  y: number;
  page?: number;
  pdf_page_index?: number;
  level?: number;
  parent?: string | null;
  group?: string;
  note?: string;
  sim_slug?: string;
}

export interface MindEdge {
  from: string;
  to: string;
  label?: string;
}

const GROUP_PALETTE: Record<string, { fill: string; stroke: string; text: string; badge: string }> = {
  core: { fill: "#0B4F8A", stroke: "#072B4D", text: "#FFFFFF", badge: "Chủ đề gốc" },
  soil: { fill: "#FEF3C7", stroke: "#D97706", text: "#78350F", badge: "Đất & Địa tầng" },
  d1: { fill: "#E0F2FE", stroke: "#0284C7", text: "#0C4A6E", badge: "Mục lớn" },
  d2: { fill: "#F1F5F9", stroke: "#475569", text: "#0F172A", badge: "Tiểu mục" },
  d3: { fill: "#F8FAFC", stroke: "#64748B", text: "#1E293B", badge: "Chi tiết" },
  term: { fill: "#ECFDF5", stroke: "#059669", text: "#064E3B", badge: "Thuật ngữ" },
  sim: { fill: "#EEF2FF", stroke: "#4F46E5", text: "#312E81", badge: "Mô hình 3D" },
  custom: { fill: "#FDF2F8", stroke: "#DB2777", text: "#831843", badge: "Ghi chú riêng" },
};

interface MindMapStudioProps {
  bookId: string;
  initialChapter?: number;
  systemMaps: any[];
}

export const MindMapStudio: React.FC<MindMapStudioProps> = ({ bookId, initialChapter = 1, systemMaps }) => {
  const { user, showToast } = useApp();

  const [userMaps, setUserMaps] = useState<any[]>([]);
  const [activeMapId, setActiveMapId] = useState<string | null>(null);
  const [isEditingPersonal, setIsEditingPersonal] = useState<boolean>(false);
  const [mapTitle, setMapTitle] = useState<string>("Sơ đồ tư duy Chương 1");
  const [mapChapter, setMapChapter] = useState<number>(initialChapter);
  const [nodes, setNodes] = useState<MindNode[]>([]);
  const [edges, setEdges] = useState<MindEdge[]>([]);

  // Generator controls
  const [genChapter, setGenChapter] = useState<number>(initialChapter);
  const [genKeyword, setGenKeyword] = useState<string>("");
  const [genDepth, setGenDepth] = useState<number>(2);
  const [genWithTerms, setGenWithTerms] = useState<boolean>(true);
  const [genWithSims, setGenWithSims] = useState<boolean>(true);
  const [genLayout, setGenLayout] = useState<"mindmap" | "tree">("mindmap");
  const [generating, setGenerating] = useState<boolean>(false);

  // Canvas & interaction state
  const svgRef = useRef<SVGSVGElement | null>(null);
  const [zoom, setZoom] = useState<number>(0.95);
  const [pan, setPan] = useState<{ x: number; y: number }>({ x: 0, y: 0 });
  const [selectedNodeId, setSelectedNodeId] = useState<string | null>(null);
  const [collapsedIds, setCollapsedIds] = useState<Record<string, boolean>>({});
  const [searchTerm, setSearchTerm] = useState<string>("");
  const [linkingFromId, setLinkingFromId] = useState<string | null>(null);

  const dragRef = useRef<
    | { kind: "node"; nodeId: string; startX: number; startY: number; origX: number; origY: number }
    | { kind: "pan"; startX: number; startY: number; origPanX: number; origPanY: number }
    | null
  >(null);

  // Load user's saved personal mind maps
  const loadUserMaps = async () => {
    if (!user || !bookId) return;
    try {
      const res = await apiFetch<{ items: any[] }>(`/learning/books/${bookId}/user-mindmaps`);
      setUserMaps(res.items);
    } catch {
      setUserMaps([]);
    }
  };

  useEffect(() => {
    loadUserMaps();
  }, [bookId, user]);

  // Initialize from system map matching initialChapter
  useEffect(() => {
    if (systemMaps.length === 0) return;
    const found = systemMaps.find((m) => m.chapter_number === initialChapter) || systemMaps[0];
    loadMapIntoCanvas(found, false);
  }, [systemMaps, initialChapter]);

  const loadMapIntoCanvas = (m: any, personal: boolean) => {
    setActiveMapId(personal ? m.id : null);
    setIsEditingPersonal(personal);
    setMapTitle(m.title || "Sơ đồ tư duy");
    setMapChapter(m.chapter_number || 1);
    const normalized: MindNode[] = (m.nodes || []).map((nd: any, idx: number) => ({
      ...nd,
      x: typeof nd.x === "number" ? nd.x : 220 + (idx % 4) * 240,
      y: typeof nd.y === "number" ? nd.y : 90 + Math.floor(idx / 4) * 120,
      pdf_page_index: nd.pdf_page_index || nd.page,
      page: nd.page || nd.pdf_page_index,
      group: nd.group || (idx === 0 ? "core" : "d1"),
    }));
    setNodes(normalized);
    setEdges(m.edges || []);
    setSelectedNodeId(normalized[0]?.id || null);
    setCollapsedIds({});
    setPan({ x: 0, y: 0 });
  };

  // Auto-Generate Mind Map from Textbook Structure / Topic
  const handleAutoGenerate = async () => {
    setGenerating(true);
    try {
      const draft = await apiFetch<any>(`/learning/books/${bookId}/mindmaps/generate`, {
        method: "POST",
        body: JSON.stringify({
          chapter_number: genChapter,
          max_depth: genDepth,
          with_terms: genWithTerms,
          with_simulations: genWithSims,
          topic_keyword: genKeyword.trim() || null,
          layout: genLayout,
        }),
      });
      setActiveMapId(null);
      setIsEditingPersonal(true);
      setMapTitle(draft.title || `Sơ đồ tự động Chương ${genChapter}`);
      setMapChapter(draft.chapter_number || genChapter);
      setNodes(draft.nodes || []);
      setEdges(draft.edges || []);
      setSelectedNodeId(draft.nodes?.[0]?.id || null);
      setCollapsedIds({});
      setPan({ x: 0, y: 0 });
      showToast(`Đã tạo sơ đồ tư duy (${(draft.nodes || []).length} nút) từ giáo trình!`);
    } catch (err: any) {
      showToast(err.message || "Không tạo được sơ đồ tự động.");
    } finally {
      setGenerating(false);
    }
  };

  const handleStartBlankMap = () => {
    const root: MindNode = {
      id: `n_${Date.now()}`,
      label: `Chủ đề trọng tâm Chương ${genChapter}`,
      x: 640,
      y: 340,
      level: 0,
      group: "core",
      pdf_page_index: 1,
      page: 1,
      note: "Kích để đổi tên và bấm '+ Thêm nhánh con' để phát triển sơ đồ ôn tập.",
    };
    setActiveMapId(null);
    setIsEditingPersonal(true);
    setMapTitle(`Sơ đồ ôn tập cá nhân – Chương ${genChapter}`);
    setMapChapter(genChapter);
    setNodes([root]);
    setEdges([]);
    setSelectedNodeId(root.id);
    setCollapsedIds({});
    setPan({ x: 0, y: 0 });
  };

  const handleForkToEditable = () => {
    setActiveMapId(null);
    setIsEditingPersonal(true);
    setMapTitle(`${mapTitle} (Bản chỉnh sửa cá nhân)`);
    showToast("Đã chuyển sang chế độ chỉnh sửa cá nhân — bạn có thể kéo thả, thêm nhánh và lưu lại!");
  };

  const handleAddChildNode = () => {
    const parent = nodes.find((n) => n.id === selectedNodeId) || nodes[0];
    if (!parent) return;
    setIsEditingPersonal(true);
    const siblingCount = edges.filter((e) => e.from === parent.id).length;
    const dir = parent.x >= 640 ? 1 : -1;
    const newId = `nd_${Date.now().toString(36)}`;
    const child: MindNode = {
      id: newId,
      label: "Ý chính mới",
      x: parent.group === "core" ? 640 + (siblingCount % 2 === 0 ? 240 : -240) : parent.x + dir * 210,
      y: parent.y + (siblingCount - 1) * 68,
      level: (parent.level || 0) + 1,
      parent: parent.id,
      group: parent.group === "core" ? "d1" : "custom",
      pdf_page_index: parent.pdf_page_index || 1,
      page: parent.pdf_page_index || 1,
    };
    setNodes([...nodes, child]);
    setEdges([...edges, { from: parent.id, to: newId, label: "" }]);
    setSelectedNodeId(newId);
  };

  const handleDeleteSelectedNode = () => {
    if (!selectedNodeId) return;
    if (nodes.length <= 1) {
      showToast("Không thể xóa nút gốc duy nhất của sơ đồ.");
      return;
    }
    setIsEditingPersonal(true);
    setNodes(nodes.filter((n) => n.id !== selectedNodeId));
    setEdges(edges.filter((e) => e.from !== selectedNodeId && e.to !== selectedNodeId));
    setSelectedNodeId(nodes[0]?.id || null);
  };

  const updateSelectedNode = (patch: Partial<MindNode>) => {
    if (!selectedNodeId) return;
    setIsEditingPersonal(true);
    setNodes((prev) =>
      prev.map((n) =>
        n.id === selectedNodeId
          ? {
              ...n,
              ...patch,
              page: patch.pdf_page_index ?? n.page,
              pdf_page_index: patch.pdf_page_index ?? n.pdf_page_index,
            }
          : n
      )
    );
  };

  const handleRelayout = async (mode: "mindmap" | "tree") => {
    try {
      const res = await apiFetch<{ nodes: MindNode[] }>("/learning/mindmaps/relayout", {
        method: "POST",
        body: JSON.stringify({ nodes, edges, layout: mode }),
      });
      setNodes(res.nodes);
      setGenLayout(mode);
      setPan({ x: 0, y: 0 });
      showToast("Đã tự động sắp xếp lại bố cục sơ đồ tư duy.");
    } catch (err: any) {
      showToast(err.message);
    }
  };

  const handleSaveMindMap = async () => {
    if (!user) {
      showToast("Vui lòng đăng nhập để lưu sơ đồ tư duy vào sổ tay cá nhân.");
      return;
    }
    try {
      const payload = {
        title: mapTitle.trim() || "Sơ đồ tư duy cá nhân",
        chapter_number: mapChapter,
        nodes,
        edges,
      };
      if (activeMapId) {
        const updated = await apiFetch<any>(`/learning/user-mindmaps/${activeMapId}`, {
          method: "PUT",
          body: JSON.stringify(payload),
        });
        setActiveMapId(updated.id);
        showToast("Đã cập nhật sơ đồ tư duy cá nhân.");
      } else {
        const created = await apiFetch<any>(`/learning/books/${bookId}/user-mindmaps`, {
          method: "POST",
          body: JSON.stringify(payload),
        });
        setActiveMapId(created.id);
        setIsEditingPersonal(true);
        showToast("Đã lưu sơ đồ tư duy mới vào tài khoản của bạn!");
      }
      await loadUserMaps();
    } catch (err: any) {
      showToast(err.message);
    }
  };

  const handleDeleteSavedMap = async (id: string) => {
    try {
      await apiFetch(`/learning/user-mindmaps/${id}`, { method: "DELETE" });
      if (activeMapId === id) {
        setActiveMapId(null);
      }
      await loadUserMaps();
      showToast("Đã xóa sơ đồ tư duy cá nhân.");
    } catch (err: any) {
      showToast(err.message);
    }
  };

  const exportPng = () => {
    if (!svgRef.current) return;
    const xml = new XMLSerializer().serializeToString(svgRef.current);
    const blob = new Blob([xml], { type: "image/svg+xml;charset=utf-8" });
    const url = URL.createObjectURL(blob);
    const img = new Image();
    img.onload = () => {
      const canvas = document.createElement("canvas");
      canvas.width = 1600;
      canvas.height = 1000;
      const ctx = canvas.getContext("2d");
      if (ctx) {
        ctx.fillStyle = "#F8FAFC";
        ctx.fillRect(0, 0, canvas.width, canvas.height);
        ctx.drawImage(img, 0, 0, canvas.width, canvas.height);
        const a = document.createElement("a");
        a.href = canvas.toDataURL("image/png");
        a.download = `${mapTitle.replace(/\s+/g, "-").toLowerCase()}.png`;
        a.click();
      }
      URL.revokeObjectURL(url);
    };
    img.src = url;
  };

  const exportJson = () => {
    const blob = new Blob([JSON.stringify({ title: mapTitle, chapter_number: mapChapter, nodes, edges }, null, 2)], {
      type: "application/json",
    });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = `mindmap-c${mapChapter}.json`;
    a.click();
    URL.revokeObjectURL(url);
  };

  // Compute hidden descendants of collapsed nodes
  const hiddenNodeSet = useMemo(() => {
    const hidden = new Set<string>();
    const childrenMap: Record<string, string[]> = {};
    for (const e of edges) {
      childrenMap[e.from] = childrenMap[e.from] || [];
      childrenMap[e.from].push(e.to);
    }
    const markDescendants = (nid: string) => {
      for (const ch of childrenMap[nid] || []) {
        if (!hidden.has(ch)) {
          hidden.add(ch);
          markDescendants(ch);
        }
      }
    };
    for (const [nid, isCol] of Object.entries(collapsedIds)) {
      if (isCol) markDescendants(nid);
    }
    return hidden;
  }, [edges, collapsedIds]);

  const childrenCountMap = useMemo(() => {
    const counts: Record<string, number> = {};
    for (const e of edges) counts[e.from] = (counts[e.from] || 0) + 1;
    return counts;
  }, [edges]);

  const selectedNode = nodes.find((n) => n.id === selectedNodeId) || null;
  const maxCanvasY = useMemo(() => Math.max(720, ...nodes.map((n) => (n.y || 0) + 90)), [nodes]);

  return (
    <div className="space-y-4">
      {/* Top Generator & Map Switcher Card */}
      <div className="rounded-2xl border border-slate-200 bg-white p-4 shadow-sm space-y-3.5">
        <div className="flex flex-wrap items-center justify-between gap-2 border-b border-slate-100 pb-3">
          <div>
            <h2 className="text-base font-extrabold text-slate-900 flex items-center gap-2">
              <GitBranch className="h-4 w-4 text-sky-700" />
              Xưởng Sơ đồ Tư duy Tương tác — Tạo tự động & Tự biên tập
            </h2>
            <p className="text-xs text-slate-500">
              Tạo sơ đồ tư duy tự động từ cấu trúc chương hoặc từ khóa bất kỳ, kéo thả nhánh, thêm ghi chú ôn tập, liên kết trang sách và lưu cá nhân.
            </p>
          </div>
          <div className="flex flex-wrap gap-1.5 text-xs">
            <button
              type="button"
              onClick={handleStartBlankMap}
              className="inline-flex items-center gap-1 rounded-xl border border-slate-300 bg-white px-3 py-1.5 font-bold text-slate-700 hover:bg-slate-50"
            >
              <Plus className="h-3.5 w-3.5 text-sky-700" /> Tạo sơ đồ trắng mới
            </button>
            <button
              type="button"
              onClick={handleSaveMindMap}
              className="inline-flex items-center gap-1 rounded-xl bg-emerald-600 px-3.5 py-1.5 font-bold text-white shadow-xs hover:bg-emerald-700"
            >
              <Save className="h-3.5 w-3.5" /> {activeMapId ? "Cập nhật sơ đồ đã lưu" : "Lưu vào Sơ đồ của tôi"}
            </button>
          </div>
        </div>

        {/* Auto-Generate Controls Bar */}
        <div className="grid gap-2.5 md:grid-cols-12 items-end rounded-xl bg-sky-50/70 border border-sky-200 p-3 text-xs">
          <div className="md:col-span-2">
            <label className="block font-bold text-slate-700 mb-1">Chương nguồn</label>
            <select
              value={genChapter}
              onChange={(e) => setGenChapter(parseInt(e.target.value, 10))}
              className="w-full rounded-lg border border-slate-200 bg-white px-2.5 py-1.5 font-semibold"
            >
              {[1, 2, 3, 4, 5, 6].map((c) => (
                <option key={c} value={c}>
                  Chương {c}
                </option>
              ))}
            </select>
          </div>
          <div className="md:col-span-4">
            <label className="block font-bold text-slate-700 mb-1">Từ khóa chuyên đề (bỏ trống = cả chương)</label>
            <input
              type="text"
              value={genKeyword}
              onChange={(e) => setGenKeyword(e.target.value)}
              placeholder="VD: cọc khoan nhồi, bấc thấm, ống măng séc..."
              className="w-full rounded-lg border border-slate-200 bg-white px-2.5 py-1.5"
            />
          </div>
          <div className="md:col-span-2">
            <label className="block font-bold text-slate-700 mb-1">Độ sâu nhánh</label>
            <select
              value={genDepth}
              onChange={(e) => setGenDepth(parseInt(e.target.value, 10))}
              className="w-full rounded-lg border border-slate-200 bg-white px-2 py-1.5 font-semibold"
            >
              <option value={1}>Mục chính (Cấp 1)</option>
              <option value={2}>Tiểu mục (Cấp 2)</option>
              <option value={3}>Chi tiết sâu (Cấp 3)</option>
            </select>
          </div>
          <div className="md:col-span-2 flex flex-col gap-1 pb-0.5">
            <label className="inline-flex items-center gap-1.5 cursor-pointer font-medium text-slate-700">
              <input
                type="checkbox"
                checked={genWithTerms}
                onChange={(e) => setGenWithTerms(e.target.checked)}
                className="accent-[#0B4F8A]"
              />
              Đính kèm Thuật ngữ
            </label>
            <label className="inline-flex items-center gap-1.5 cursor-pointer font-medium text-slate-700">
              <input
                type="checkbox"
                checked={genWithSims}
                onChange={(e) => setGenWithSims(e.target.checked)}
                className="accent-[#0B4F8A]"
              />
              Đính kèm Mô hình 3D
            </label>
          </div>
          <div className="md:col-span-2">
            <button
              type="button"
              disabled={generating}
              onClick={handleAutoGenerate}
              className="w-full inline-flex items-center justify-center gap-1.5 rounded-xl bg-[#0B4F8A] px-3 py-2 font-bold text-white shadow hover:bg-sky-800 disabled:opacity-50"
            >
              <Sparkles className="h-3.5 w-3.5" />
              {generating ? "Đang dựng..." : "Tạo tự động"}
            </button>
          </div>
        </div>

        {/* Preset Chapter Maps + User's Saved Maps Pills */}
        <div className="flex flex-wrap items-center gap-2 text-xs">
          <span className="font-bold text-slate-500">Sơ đồ gốc 6 chương:</span>
          {systemMaps.map((cm) => (
            <button
              key={cm.id}
              type="button"
              onClick={() => loadMapIntoCanvas(cm, false)}
              className={`rounded-lg px-2.5 py-1 font-bold transition ${
                !isEditingPersonal && mapChapter === cm.chapter_number
                  ? "bg-[#0B4F8A] text-white"
                  : "bg-slate-100 text-slate-700 hover:bg-slate-200"
              }`}
            >
              Chương {cm.chapter_number}
            </button>
          ))}

          {userMaps.length > 0 && (
            <>
              <span className="ml-2 font-bold text-emerald-700">Sơ đồ đã lưu ({userMaps.length}):</span>
              {userMaps.map((um) => (
                <div key={um.id} className="inline-flex items-center rounded-lg border border-emerald-200 bg-emerald-50">
                  <button
                    type="button"
                    onClick={() => loadMapIntoCanvas(um, true)}
                    className={`px-2.5 py-1 font-bold ${activeMapId === um.id ? "text-emerald-950 underline" : "text-emerald-800"}`}
                  >
                    {um.title.slice(0, 26)}
                  </button>
                  <button
                    type="button"
                    onClick={() => handleDeleteSavedMap(um.id)}
                    title="Xóa sơ đồ này"
                    className="pr-2 text-slate-400 hover:text-rose-600"
                  >
                    ×
                  </button>
                </div>
              ))}
            </>
          )}
        </div>
      </div>

      {/* Main Workspace: Interactive Canvas (Left 8 cols) + Node Inspector (Right 4 cols) */}
      <div className="grid gap-4 lg:grid-cols-12">
        <div className="lg:col-span-8 xl:col-span-9 rounded-2xl border border-slate-200 bg-white p-3.5 shadow-sm space-y-2.5">
          {/* Canvas Toolbar */}
          <div className="flex flex-wrap items-center justify-between gap-2 text-xs">
            <div className="flex items-center gap-2 flex-1 min-w-[200px]">
              <input
                type="text"
                value={mapTitle}
                onChange={(e) => {
                  setIsEditingPersonal(true);
                  setMapTitle(e.target.value);
                }}
                aria-label="Tiêu đề sơ đồ tư duy"
                className="flex-1 rounded-lg border border-slate-200 px-2.5 py-1 font-extrabold text-slate-900 focus:border-sky-500 focus:outline-none"
              />
              {!isEditingPersonal && (
                <button
                  type="button"
                  onClick={handleForkToEditable}
                  className="inline-flex items-center gap-1 rounded-lg bg-amber-50 border border-amber-200 px-2.5 py-1 font-bold text-amber-900 hover:bg-amber-100"
                >
                  <Copy className="h-3 w-3" /> Nhân bản để sửa
                </button>
              )}
            </div>

            <div className="flex flex-wrap items-center gap-1.5">
              <div className="relative">
                <Search className="absolute left-2 top-1/2 -translate-y-1/2 h-3 w-3 text-slate-400" />
                <input
                  type="text"
                  value={searchTerm}
                  onChange={(e) => setSearchTerm(e.target.value)}
                  placeholder="Tìm nút..."
                  className="w-28 rounded-lg border border-slate-200 pl-6 pr-2 py-1 text-[11px]"
                />
              </div>
              <button
                type="button"
                onClick={() => handleRelayout("mindmap")}
                title="Căn bố cục tỏa nhánh 2 bên"
                className="inline-flex items-center gap-1 rounded-lg border border-slate-200 px-2 py-1 font-semibold hover:bg-slate-50"
              >
                <LayoutGrid className="h-3 w-3" /> Tỏa nhánh
              </button>
              <button
                type="button"
                onClick={() => handleRelayout("tree")}
                title="Căn bố cục cây ngang"
                className="inline-flex items-center gap-1 rounded-lg border border-slate-200 px-2 py-1 font-semibold hover:bg-slate-50"
              >
                <RefreshCw className="h-3 w-3" /> Cây ngang
              </button>
              <button
                type="button"
                onClick={() => setZoom((z) => Math.max(0.5, Number((z - 0.12).toFixed(2))))}
                className="rounded-lg border border-slate-200 p-1 hover:bg-slate-50"
              >
                <ZoomOut className="h-3.5 w-3.5" />
              </button>
              <span className="font-mono text-[11px] w-10 text-center">{Math.round(zoom * 100)}%</span>
              <button
                type="button"
                onClick={() => setZoom((z) => Math.min(1.8, Number((z + 0.12).toFixed(2))))}
                className="rounded-lg border border-slate-200 p-1 hover:bg-slate-50"
              >
                <ZoomIn className="h-3.5 w-3.5" />
              </button>
              <button
                type="button"
                onClick={exportPng}
                className="inline-flex items-center gap-1 rounded-lg border border-slate-200 px-2.5 py-1 font-bold text-slate-700 hover:bg-slate-50"
              >
                <Download className="h-3 w-3" /> PNG
              </button>
              <button
                type="button"
                onClick={exportJson}
                className="inline-flex items-center gap-1 rounded-lg border border-slate-200 px-2 py-1 font-semibold text-slate-600 hover:bg-slate-50"
              >
                <FileJson className="h-3 w-3" /> JSON
              </button>
            </div>
          </div>

          {linkingFromId && (
            <div className="rounded-lg bg-indigo-50 border border-indigo-200 px-3 py-1.5 text-xs text-indigo-900 flex items-center justify-between">
              <span>Đang nối nhánh: Hãy kích vào nút đích trên sơ đồ để tạo mũi tên liên kết...</span>
              <button type="button" onClick={() => setLinkingFromId(null)} className="font-bold underline">
                Hủy
              </button>
            </div>
          )}

          {/* Interactive Draggable / Zoomable SVG Mind Map Stage */}
          <div className="relative overflow-auto rounded-xl border border-slate-200 bg-gradient-to-br from-slate-50 to-sky-50/30 h-[560px]">
            <svg
              ref={svgRef}
              viewBox={`0 0 1280 ${maxCanvasY}`}
              style={{
                width: `${Math.round(1280 * zoom)}px`,
                height: `${Math.round(maxCanvasY * zoom)}px`,
              }}
              onMouseDown={(e) => {
                if ((e.target as Element).tagName === "svg") {
                  dragRef.current = {
                    kind: "pan",
                    startX: e.clientX,
                    startY: e.clientY,
                    origPanX: pan.x,
                    origPanY: pan.y,
                  };
                }
              }}
              onMouseMove={(e) => {
                if (!dragRef.current) return;
                if (dragRef.current.kind === "pan") {
                  setPan({
                    x: dragRef.current.origPanX + (e.clientX - dragRef.current.startX) / zoom,
                    y: dragRef.current.origPanY + (e.clientY - dragRef.current.startY) / zoom,
                  });
                } else if (dragRef.current.kind === "node") {
                  const dx = (e.clientX - dragRef.current.startX) / zoom;
                  const dy = (e.clientY - dragRef.current.startY) / zoom;
                  const targetId = dragRef.current.nodeId;
                  const nx = Math.round(dragRef.current.origX + dx);
                  const ny = Math.round(dragRef.current.origY + dy);
                  setNodes((prev) => prev.map((n) => (n.id === targetId ? { ...n, x: nx, y: ny } : n)));
                }
              }}
              onMouseUp={() => {
                dragRef.current = null;
              }}
              onMouseLeave={() => {
                dragRef.current = null;
              }}
              className="select-none cursor-grab active:cursor-grabbing"
            >
              <g transform={`translate(${pan.x}, ${pan.y})`}>
                {/* Curved Bézier Edges */}
                {edges.map((ed, idx) => {
                  if (hiddenNodeSet.has(ed.from) || hiddenNodeSet.has(ed.to)) return null;
                  const src = nodes.find((n) => n.id === ed.from);
                  const dst = nodes.find((n) => n.id === ed.to);
                  if (!src || !dst) return null;
                  const mx = (src.x + dst.x) / 2;
                  const pal = GROUP_PALETTE[dst.group || "d1"] || GROUP_PALETTE.d1;
                  const dPath = `M ${src.x} ${src.y} C ${mx} ${src.y}, ${mx} ${dst.y}, ${dst.x} ${dst.y}`;
                  return (
                    <g key={`${ed.from}_${ed.to}_${idx}`}>
                      <path d={dPath} fill="none" stroke={pal.stroke} strokeWidth={2.2} strokeOpacity={0.65} />
                      {ed.label && (
                        <text
                          x={mx}
                          y={(src.y + dst.y) / 2 - 5}
                          textAnchor="middle"
                          fontSize="10"
                          fill="#475569"
                          fontWeight="600"
                        >
                          {ed.label}
                        </text>
                      )}
                    </g>
                  );
                })}

                {/* Interactive Nodes */}
                {nodes.map((nd) => {
                  if (hiddenNodeSet.has(nd.id)) return null;
                  const pal = GROUP_PALETTE[nd.group || "d1"] || GROUP_PALETTE.d1;
                  const isSelected = nd.id === selectedNodeId;
                  const isSearchHit =
                    Boolean(searchTerm.trim()) && nd.label.toLowerCase().includes(searchTerm.trim().toLowerCase());
                  const boxW = nd.group === "core" ? 230 : 196;
                  const boxH = nd.group === "core" ? 54 : 44;
                  const hasChildren = (childrenCountMap[nd.id] || 0) > 0;
                  const isCollapsed = Boolean(collapsedIds[nd.id]);
                  const pg = nd.pdf_page_index || nd.page;

                  return (
                    <g
                      key={nd.id}
                      transform={`translate(${nd.x}, ${nd.y})`}
                      onMouseDown={(e) => {
                        e.stopPropagation();
                        if (linkingFromId && linkingFromId !== nd.id) {
                          setIsEditingPersonal(true);
                          setEdges((prev) => [...prev, { from: linkingFromId, to: nd.id, label: "liên hệ" }]);
                          setLinkingFromId(null);
                          return;
                        }
                        setSelectedNodeId(nd.id);
                        dragRef.current = {
                          kind: "node",
                          nodeId: nd.id,
                          startX: e.clientX,
                          startY: e.clientY,
                          origX: nd.x,
                          origY: nd.y,
                        };
                      }}
                      className="cursor-pointer"
                    >
                      <rect
                        x={-boxW / 2}
                        y={-boxH / 2}
                        width={boxW}
                        height={boxH}
                        rx={12}
                        fill={pal.fill}
                        stroke={isSearchHit ? "#F59E0B" : isSelected ? "#0284C7" : pal.stroke}
                        strokeWidth={isSelected || isSearchHit ? 3.2 : 1.6}
                      />
                      <text
                        x={0}
                        y={pg ? -3 : 4}
                        textAnchor="middle"
                        fontSize={nd.group === "core" ? "12.5" : "11"}
                        fontWeight="700"
                        fill={pal.text}
                      >
                        {nd.label.length > 28 ? `${nd.label.slice(0, 27)}…` : nd.label}
                      </text>
                      {pg && (
                        <text
                          x={0}
                          y={13}
                          textAnchor="middle"
                          fontSize="9.5"
                          fill={nd.group === "core" ? "#BAE6FD" : "#64748B"}
                          fontWeight="600"
                        >
                          Trang PDF {pg}
                        </text>
                      )}

                      {/* Expand / Collapse Subtree Pill */}
                      {hasChildren && nd.group !== "core" && (
                        <g
                          transform={`translate(${boxW / 2 - 4}, 0)`}
                          onClick={(e) => {
                            e.stopPropagation();
                            setCollapsedIds((prev) => ({ ...prev, [nd.id]: !prev[nd.id] }));
                          }}
                        >
                          <circle r={9} fill="#FFFFFF" stroke={pal.stroke} strokeWidth={1.5} />
                          <text x={0} y={3.5} textAnchor="middle" fontSize="11" fontWeight="bold" fill={pal.stroke}>
                            {isCollapsed ? "+" : "−"}
                          </text>
                        </g>
                      )}
                    </g>
                  );
                })}
              </g>
            </svg>
          </div>
        </div>

        {/* Right Panel: Node Inspector & Quick Editing Controls */}
        <aside className="lg:col-span-4 xl:col-span-3 rounded-2xl border border-slate-200 bg-white p-4 shadow-sm space-y-4 h-fit text-xs">
          <div className="flex items-center justify-between border-b border-slate-100 pb-2.5">
            <h3 className="text-sm font-extrabold text-slate-900">Chi tiết & Chỉnh sửa Nút</h3>
            <span className="rounded-full bg-slate-100 px-2.5 py-0.5 text-[10px] font-bold text-slate-600">
              {nodes.length} nút • {edges.length} nhánh
            </span>
          </div>

          {selectedNode ? (
            <div className="space-y-3">
              <div>
                <label className="block font-bold text-slate-700 mb-1">Tên nhánh / Khái niệm</label>
                <input
                  type="text"
                  value={selectedNode.label}
                  onChange={(e) => updateSelectedNode({ label: e.target.value })}
                  className="w-full rounded-lg border border-slate-200 px-2.5 py-1.5 font-semibold focus:border-sky-500 focus:outline-none"
                />
              </div>

              <div className="grid grid-cols-2 gap-2">
                <div>
                  <label className="block font-bold text-slate-700 mb-1">Nhóm màu</label>
                  <select
                    value={selectedNode.group || "d1"}
                    onChange={(e) => updateSelectedNode({ group: e.target.value })}
                    className="w-full rounded-lg border border-slate-200 px-2 py-1.5 font-semibold"
                  >
                    {Object.entries(GROUP_PALETTE).map(([k, v]) => (
                      <option key={k} value={k}>
                        {v.badge}
                      </option>
                    ))}
                  </select>
                </div>
                <div>
                  <label className="block font-bold text-slate-700 mb-1">Trang PDF sách</label>
                  <input
                    type="number"
                    min={1}
                    value={selectedNode.pdf_page_index || selectedNode.page || 1}
                    onChange={(e) => updateSelectedNode({ pdf_page_index: Math.max(1, parseInt(e.target.value, 10) || 1) })}
                    className="w-full rounded-lg border border-slate-200 px-2.5 py-1.5 font-mono"
                  />
                </div>
              </div>

              <div>
                <label className="block font-bold text-slate-700 mb-1">Ghi chú tóm tắt ôn thi</label>
                <textarea
                  rows={3}
                  value={selectedNode.note || ""}
                  onChange={(e) => updateSelectedNode({ note: e.target.value })}
                  placeholder="Ghi công thức, điều kiện áp dụng hoặc ý chính cần nhớ cho nhánh này..."
                  className="w-full rounded-lg border border-slate-200 p-2"
                />
              </div>

              <div className="grid grid-cols-2 gap-2 pt-1">
                <button
                  type="button"
                  onClick={handleAddChildNode}
                  className="inline-flex items-center justify-center gap-1 rounded-xl bg-[#0B4F8A] px-2.5 py-2 font-bold text-white hover:bg-sky-800"
                >
                  <Plus className="h-3.5 w-3.5" /> Thêm nhánh con
                </button>
                <button
                  type="button"
                  onClick={() => setLinkingFromId(selectedNode.id)}
                  className="inline-flex items-center justify-center gap-1 rounded-xl border border-indigo-200 bg-indigo-50 px-2.5 py-2 font-bold text-indigo-800 hover:bg-indigo-100"
                >
                  Nối liên kết
                </button>
              </div>

              <div className="flex flex-wrap gap-2 pt-1 border-t border-slate-100">
                {(selectedNode.pdf_page_index || selectedNode.page) && (
                  <Link
                    to={`/books/${bookId}/read?page=${selectedNode.pdf_page_index || selectedNode.page}`}
                    className="flex-1 inline-flex items-center justify-center gap-1 rounded-xl border border-sky-200 bg-sky-50 px-3 py-2 font-bold text-sky-800 hover:bg-sky-100"
                  >
                    <BookOpen className="h-3.5 w-3.5" /> Mở trang {selectedNode.pdf_page_index || selectedNode.page}
                  </Link>
                )}
                {selectedNode.sim_slug && (
                  <Link
                    to={`/lab?sim=${selectedNode.sim_slug}`}
                    className="flex-1 inline-flex items-center justify-center gap-1 rounded-xl border border-indigo-200 bg-indigo-50 px-3 py-2 font-bold text-indigo-800 hover:bg-indigo-100"
                  >
                    <Boxes className="h-3.5 w-3.5" /> Mở 3D
                  </Link>
                )}
                <button
                  type="button"
                  onClick={handleDeleteSelectedNode}
                  className="inline-flex items-center justify-center gap-1 rounded-xl border border-rose-200 bg-rose-50 px-2.5 py-2 font-bold text-rose-700 hover:bg-rose-100"
                >
                  <Trash2 className="h-3.5 w-3.5" /> Xóa
                </button>
              </div>
            </div>
          ) : (
            <p className="text-slate-500">Kích chọn một nút bất kỳ trên sơ đồ để sửa nội dung, thêm nhánh con hoặc mở trang sách tương ứng.</p>
          )}
        </aside>
      </div>
    </div>
  );
};
