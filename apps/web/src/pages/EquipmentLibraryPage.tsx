import React, { Component, Suspense, useEffect, useMemo, useState } from "react";
import { Link, useSearchParams } from "react-router-dom";
import * as THREE from "three";
import { Canvas } from "@react-three/fiber";
import { Center, OrbitControls, useGLTF } from "@react-three/drei";
import {
  ArrowUpRight,
  Box,
  Boxes,
  CheckCircle2,
  Compass,
  Eye,
  Info,
  Layers,
  RotateCcw,
  RotateCw,
  Search,
  Wrench,
  X,
} from "lucide-react";
import { apiFetch } from "../lib/api";
import {
  ConcreteMixerTruck,
  CrawlerCrane,
  DiaphragmGrabRig,
  GroutMixingStation,
  HydraulicExcavator,
  InclinedAnchorDrillAndJackRig,
  PVDMandrelRig,
  PileDriverAndStaticPress,
  RotaryDrillingRig,
  SoilMixingAndJetRig,
  VacuumPumpStation,
  VibratoryRoller,
  VibroflotProbeRig,
} from "../components/three/EquipmentModels";
import type { ViewerPartInfo } from "../components/three/types";

interface AssetItem {
  id: string;
  code: string;
  name: string;
  category: string;
  description: string;
  format: string;
  version: string;
  license: string;
  dimensions: Record<string, any>;
  glb_path: string | null;
  thumbnail_path: string | null;
  metadata?: {
    chapter_ref?: string;
    related_sim_slug?: string;
    key_specs?: string;
    working_principle?: string;
    parts_breakdown?: string[];
  };
}

class AssetGlbBoundary extends Component<{ fallback: React.ReactNode; children: React.ReactNode }, { err: boolean }> {
  constructor(props: any) {
    super(props);
    this.state = { err: false };
  }
  static getDerivedStateFromError() {
    return { err: true };
  }
  componentDidUpdate(prevProps: Readonly<{ children: React.ReactNode }>) {
    if (prevProps.children !== this.props.children && this.state.err) {
      this.setState({ err: false });
    }
  }
  render() {
    return this.state.err ? this.props.fallback : this.props.children;
  }
}

const GlbAssetTurntable: React.FC<{ url: string; wireframe: boolean }> = ({ url, wireframe }) => {
  const gltf = useGLTF(url);
  useEffect(() => {
    gltf.scene.traverse((obj: any) => {
      if (obj.isMesh && obj.material) {
        const mats = Array.isArray(obj.material) ? obj.material : [obj.material];
        mats.forEach((m: any) => {
          m.wireframe = wireframe;
          m.side = THREE.DoubleSide;
          m.needsUpdate = true;
        });
      }
    });
  }, [gltf, wireframe]);
  return (
    <Center>
      <primitive object={gltf.scene} />
    </Center>
  );
};

const ProceduralEquipmentPreview: React.FC<{ code: string; onSelect: (p: ViewerPartInfo) => void }> = ({
  code,
  onSelect,
}) => {
  const emptyClip: THREE.Plane[] = [];
  return (
    <Center>
      <group>
        {code === "eq_bored_pile_rig" && (
          <RotaryDrillingRig position={[0, 0, 0]} isPlaying={false} speed={1} clippingPlanes={emptyClip} highQuality onSelectPart={onSelect} />
        )}
        {(code === "eq_crawler_crane" || code === "eq_dynamic_tamper") && (
          <CrawlerCrane position={[0, 0, 0]} clippingPlanes={emptyClip} highQuality onSelectPart={onSelect} />
        )}
        {code === "eq_pile_driver_rig" && (
          <PileDriverAndStaticPress mode="diesel_hammer" position={[0, 0, 0]} clippingPlanes={emptyClip} highQuality onSelectPart={onSelect} />
        )}
        {code === "eq_static_pile_press" && (
          <PileDriverAndStaticPress mode="static_press" position={[0, 0, 0]} clippingPlanes={emptyClip} highQuality onSelectPart={onSelect} />
        )}
        {code === "eq_vibro_hammer" && (
          <PileDriverAndStaticPress mode="vibro_hammer" position={[0, 0, 0]} clippingPlanes={emptyClip} highQuality onSelectPart={onSelect} />
        )}
        {code === "eq_pvd_mandrel_rig" && (
          <PVDMandrelRig position={[0, 0, 0]} clippingPlanes={emptyClip} highQuality isPlaying={false} speed={1} onSelectPart={onSelect} />
        )}
        {code === "eq_dsm_mixer_rig" && (
          <SoilMixingAndJetRig position={[0, 0, 0]} mode="dsm" clippingPlanes={emptyClip} highQuality onSelectPart={onSelect} />
        )}
        {code === "eq_jet_grout_rig" && (
          <SoilMixingAndJetRig position={[0, 0, 0]} mode="jet" clippingPlanes={emptyClip} highQuality onSelectPart={onSelect} />
        )}
        {code === "eq_vibratory_roller" && (
          <VibratoryRoller position={[0, 0, 0]} clippingPlanes={emptyClip} highQuality onSelectPart={onSelect} />
        )}
        {code === "eq_vibroflot_probe" && (
          <VibroflotProbeRig position={[0, 0, 0]} clippingPlanes={emptyClip} highQuality onSelectPart={onSelect} />
        )}
        {code === "eq_vacuum_pump_membrane" && (
          <VacuumPumpStation position={[0, 0, 0]} clippingPlanes={emptyClip} highQuality onSelectPart={onSelect} />
        )}
        {code === "eq_grout_pump_mixer" && (
          <GroutMixingStation position={[0, 0, 0]} hoseTargetWorldOffset={[2.5, 0.2, 0]} clippingPlanes={emptyClip} highQuality onSelectPart={onSelect} />
        )}
        {code === "eq_trench_grab" && (
          <DiaphragmGrabRig position={[0, 0, 0]} clippingPlanes={emptyClip} highQuality onSelectPart={onSelect} />
        )}
        {code === "eq_anchor_drill_jack" && (
          <InclinedAnchorDrillAndJackRig position={[0, 0, 0]} clippingPlanes={emptyClip} highQuality onSelectPart={onSelect} />
        )}
        {code === "eq_concrete_mixer_truck" && (
          <ConcreteMixerTruck position={[0, 0, 0]} clippingPlanes={emptyClip} highQuality onSelectPart={onSelect} />
        )}
        {code === "eq_excavator_pit" && (
          <HydraulicExcavator position={[0, 0, 0]} clippingPlanes={emptyClip} highQuality onSelectPart={onSelect} />
        )}
        {!code.startsWith("eq_") && (
          <mesh castShadow>
            <boxGeometry args={[2.2, 2.2, 2.2]} />
            <meshStandardMaterial color="#0B4F8A" metalness={0.35} roughness={0.4} />
          </mesh>
        )}
      </group>
    </Center>
  );
};

const CATEGORY_LABELS: Record<string, string> = {
  all: "Tất cả tài sản 3D",
  equipment: "Máy móc & Thiết bị thi công",
  structure: "Cấu kiện & Bộ phận công trình",
  geology: "Địa tầng & Mặt bằng công trường",
  graphic: "Ký hiệu đồ họa kỹ thuật",
};

export const EquipmentLibraryPage: React.FC = () => {
  const [searchParams, setSearchParams] = useSearchParams();
  const [assets, setAssets] = useState<AssetItem[]>([]);
  const [loading, setLoading] = useState(true);
  const [catFilter, setCatFilter] = useState<string>("all");
  const [query, setQuery] = useState<string>("");
  const [selectedAsset, setSelectedAsset] = useState<AssetItem | null>(null);
  const [autoRotate, setAutoRotate] = useState(true);
  const [wireframe, setWireframe] = useState(false);
  const [preferProcFallback, setPreferProcFallback] = useState(false);
  const [clickedPart, setClickedPart] = useState<ViewerPartInfo | null>(null);

  useEffect(() => {
    let mounted = true;
    setLoading(true);
    apiFetch<{ items: AssetItem[] }>("/factory/assets")
      .then((res) => {
        if (!mounted) return;
        setAssets(res.items);
        const wanted = searchParams.get("asset");
        if (wanted) {
          const hit = res.items.find((a) => a.code === wanted);
          if (hit) setSelectedAsset(hit);
        } else if (res.items.length > 0) {
          const firstEquip = res.items.find((a) => a.category === "equipment") || res.items[0];
          setSelectedAsset(firstEquip);
        }
      })
      .finally(() => {
        if (mounted) setLoading(false);
      });
    return () => {
      mounted = false;
    };
  }, []);

  const filteredAssets = useMemo(() => {
    const q = query.trim().toLowerCase();
    return assets.filter((a) => {
      if (catFilter !== "all" && a.category !== catFilter) return false;
      if (!q) return true;
      return (
        a.name.toLowerCase().includes(q) ||
        a.code.toLowerCase().includes(q) ||
        a.description.toLowerCase().includes(q) ||
        (a.metadata?.chapter_ref || "").toLowerCase().includes(q)
      );
    });
  }, [assets, catFilter, query]);

  const counts = useMemo(() => {
    const m: Record<string, number> = { all: assets.length, equipment: 0, structure: 0, geology: 0, graphic: 0 };
    assets.forEach((a) => {
      m[a.category] = (m[a.category] || 0) + 1;
    });
    return m;
  }, [assets]);

  const openInspector = (a: AssetItem) => {
    setSelectedAsset(a);
    setClickedPart(null);
    setPreferProcFallback(false);
    setSearchParams({ asset: a.code });
    window.scrollTo({ top: 0, behavior: "smooth" });
  };

  return (
    <div className="min-h-screen bg-slate-50 py-6 px-4">
      <div className="mx-auto max-w-7xl space-y-6">
        {/* Header */}
        <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm flex flex-wrap items-center justify-between gap-4">
          <div>
            <div className="inline-flex items-center gap-1.5 rounded-full bg-amber-50 border border-amber-200 px-3 py-0.5 text-[11px] font-bold text-amber-800 mb-1.5">
              <Wrench className="h-3.5 w-3.5" /> Thư viện Máy móc, Thiết bị & Cấu kiện 3D Trực quan (Blender + WebGL)
            </div>
            <h1 className="text-xl sm:text-2xl font-extrabold text-slate-900">
              Hệ thống Máy móc, Thiết bị & Cấu kiện Thi công Nền móng ({assets.length} mô hình)
            </h1>
            <p className="text-xs text-slate-500 mt-0.5">
              Quan sát trực quan cấu tạo từng thiết bị thi công trong giáo trình với ảnh kết xuất Blender 4.5 và mô hình .GLB xoay 360°.
            </p>
          </div>
          <Link
            to="/lab"
            className="inline-flex items-center gap-1.5 rounded-xl bg-[#0B4F8A] px-4 py-2 text-xs font-bold text-white shadow hover:bg-sky-800"
          >
            <Boxes className="h-4 w-4" /> Sang Phòng Mô phỏng Quy trình (45 mô hình)
          </Link>
        </div>

        {/* Interactive 3D Equipment Inspector */}
        {selectedAsset && (
          <section className="rounded-2xl border border-sky-200 bg-white shadow-sm overflow-hidden grid lg:grid-cols-12">
            <div className="lg:col-span-7 relative h-[380px] sm:h-[440px] bg-gradient-to-b from-slate-900 via-slate-800 to-slate-900">
              <div className="absolute top-3 left-3 right-3 z-10 flex flex-wrap items-center justify-between gap-2 pointer-events-none">
                <div className="rounded-lg bg-slate-950/80 backdrop-blur px-3 py-1.5 text-xs text-white border border-white/15 pointer-events-auto">
                  <span className="font-mono text-sky-300 font-bold">{selectedAsset.code}</span> •{" "}
                  <span className="font-semibold">{selectedAsset.name}</span>
                </div>
                <div className="flex items-center gap-1.5 pointer-events-auto">
                  <button
                    type="button"
                    onClick={() => setAutoRotate((v) => !v)}
                    className={`rounded-lg px-2.5 py-1 text-[11px] font-bold border ${
                      autoRotate ? "bg-sky-600 text-white border-sky-500" : "bg-slate-900/80 text-slate-200 border-white/20"
                    }`}
                  >
                    <RotateCw className="inline h-3 w-3 mr-1" />
                    {autoRotate ? "Đang xoay 360°" : "Tạm dừng xoay"}
                  </button>
                  <button
                    type="button"
                    onClick={() => setWireframe((v) => !v)}
                    className={`rounded-lg px-2.5 py-1 text-[11px] font-bold border ${
                      wireframe ? "bg-amber-500 text-slate-950 border-amber-400" : "bg-slate-900/80 text-slate-200 border-white/20"
                    }`}
                  >
                    <Layers className="inline h-3 w-3 mr-1" /> Khung lưới
                  </button>
                  {selectedAsset.code.startsWith("eq_") && (
                    <button
                      type="button"
                      onClick={() => setPreferProcFallback((v) => !v)}
                      className="rounded-lg bg-slate-900/80 text-slate-200 border border-white/20 px-2.5 py-1 text-[11px] font-bold hover:bg-slate-800"
                    >
                      <RotateCcw className="inline h-3 w-3 mr-1" />
                      {preferProcFallback ? "Chế độ GLB" : "Cấu tạo WebGL"}
                    </button>
                  )}
                </div>
              </div>

              <Canvas shadows camera={{ position: [8.5, 6.2, 9.5], fov: 42 }}>
                <color attach="background" args={["#0f172a"]} />
                <hemisphereLight args={["#e0f2fe", "#475569", 1.1]} />
                <directionalLight position={[10, 14, 10]} intensity={1.9} castShadow />
                <directionalLight position={[-10, 8, -8]} intensity={0.65} color="#93c5fd" />

                {/* Studio Inspection Turntable Base */}
                <mesh position={[0, -2.9, 0]} receiveShadow>
                  <cylinderGeometry args={[4.8, 5.1, 0.25, 48]} />
                  <meshStandardMaterial color="#1e293b" metalness={0.35} roughness={0.5} />
                </mesh>
                <gridHelper args={[14, 14, "#38bdf8", "#1e293b"]} position={[0, -2.76, 0]} />

                <AssetGlbBoundary
                  fallback={<ProceduralEquipmentPreview code={selectedAsset.code} onSelect={setClickedPart} />}
                >
                  <Suspense fallback={<ProceduralEquipmentPreview code={selectedAsset.code} onSelect={setClickedPart} />}>
                    {selectedAsset.glb_path && !preferProcFallback ? (
                      <GlbAssetTurntable url={selectedAsset.glb_path} wireframe={wireframe} />
                    ) : (
                      <ProceduralEquipmentPreview code={selectedAsset.code} onSelect={setClickedPart} />
                    )}
                  </Suspense>
                </AssetGlbBoundary>

                <OrbitControls enableDamping autoRotate={autoRotate} autoRotateSpeed={1.2} />
              </Canvas>

              <div className="absolute bottom-2.5 left-3 z-10 text-[10px] text-slate-300 bg-slate-950/75 px-2.5 py-1 rounded-md border border-white/10">
                Kéo chuột để xoay 360° • Cuộn để phóng to/thu nhỏ chi tiết thiết bị
              </div>
            </div>

            {/* Technical Breakdown Panel */}
            <div className="lg:col-span-5 p-5 flex flex-col justify-between gap-4 text-xs border-t lg:border-t-0 lg:border-l border-slate-200">
              <div className="space-y-3">
                <div className="flex items-start justify-between gap-2">
                  <div>
                    <span className="inline-block rounded bg-sky-100 text-sky-800 px-2 py-0.5 text-[10px] font-bold uppercase mb-1">
                      {CATEGORY_LABELS[selectedAsset.category] || selectedAsset.category}
                    </span>
                    <h2 className="text-lg font-extrabold text-slate-900 leading-snug">{selectedAsset.name}</h2>
                    {selectedAsset.metadata?.chapter_ref && (
                      <div className="text-[11px] font-semibold text-sky-700 mt-0.5">
                        Tham chiếu giáo trình: {selectedAsset.metadata.chapter_ref}
                      </div>
                    )}
                  </div>
                  <button
                    type="button"
                    onClick={() => setSelectedAsset(null)}
                    aria-label="Đóng khung 3D"
                    className="rounded-lg p-1 text-slate-400 hover:bg-slate-100 hover:text-slate-700"
                  >
                    <X className="h-4 w-4" />
                  </button>
                </div>

                <p className="text-slate-600 leading-relaxed">{selectedAsset.description}</p>

                {selectedAsset.metadata?.working_principle && (
                  <div className="rounded-xl bg-sky-50/80 border border-sky-200 p-3 space-y-1">
                    <div className="font-bold text-sky-900 flex items-center gap-1.5">
                      <Compass className="h-3.5 w-3.5" /> Nguyên lý làm việc & Vai trò thi công
                    </div>
                    <p className="text-slate-700 leading-relaxed">{selectedAsset.metadata.working_principle}</p>
                  </div>
                )}

                {selectedAsset.metadata?.key_specs && (
                  <div className="rounded-xl bg-amber-50/80 border border-amber-200 p-2.5 text-[11px] text-amber-950">
                    <strong>Thông số kỹ thuật trong sách:</strong> {selectedAsset.metadata.key_specs}
                  </div>
                )}

                {selectedAsset.metadata?.parts_breakdown && selectedAsset.metadata.parts_breakdown.length > 0 && (
                  <div className="space-y-1.5">
                    <div className="font-bold text-slate-800">Cấu tạo bộ phận chính:</div>
                    <ul className="space-y-1">
                      {selectedAsset.metadata.parts_breakdown.map((pt, idx) => (
                        <li key={idx} className="flex items-start gap-1.5 text-slate-700">
                          <CheckCircle2 className="h-3.5 w-3.5 text-emerald-600 shrink-0 mt-0.5" />
                          <span>{pt}</span>
                        </li>
                      ))}
                    </ul>
                  </div>
                )}

                {clickedPart && (
                  <div className="rounded-xl bg-emerald-50 border border-emerald-200 p-2.5 text-[11px] text-emerald-950">
                    <div className="font-bold flex items-center gap-1">
                      <Info className="h-3.5 w-3.5" /> {clickedPart.name}
                    </div>
                    <div>{clickedPart.role}</div>
                  </div>
                )}
              </div>

              <div className="pt-3 border-t border-slate-200 flex flex-wrap gap-2">
                {selectedAsset.metadata?.related_sim_slug && (
                  <Link
                    to={`/lab?sim=${selectedAsset.metadata.related_sim_slug}`}
                    className="flex-1 inline-flex items-center justify-center gap-1.5 rounded-xl bg-[#0B4F8A] px-3 py-2 font-bold text-white hover:bg-sky-800"
                  >
                    Xem quy trình thi công 3D <ArrowUpRight className="h-3.5 w-3.5" />
                  </Link>
                )}
                {selectedAsset.glb_path && (
                  <a
                    href={selectedAsset.glb_path}
                    download={`${selectedAsset.code}.glb`}
                    className="inline-flex items-center gap-1.5 rounded-xl border border-slate-200 bg-slate-50 px-3 py-2 font-bold text-slate-700 hover:bg-slate-100"
                  >
                    <Box className="h-3.5 w-3.5" /> Tải .GLB
                  </a>
                )}
              </div>
            </div>
          </section>
        )}

        {/* Filter & Search Toolbar */}
        <div className="rounded-2xl border border-slate-200 bg-white p-4 shadow-sm flex flex-col md:flex-row gap-3 items-stretch md:items-center justify-between">
          <div className="flex flex-wrap gap-1.5 text-xs">
            {(["all", "equipment", "structure", "geology", "graphic"] as const).map((cat) => (
              <button
                key={cat}
                type="button"
                onClick={() => setCatFilter(cat)}
                className={`rounded-xl px-3 py-1.5 font-bold transition ${
                  catFilter === cat ? "bg-[#0B4F8A] text-white" : "bg-slate-100 text-slate-700 hover:bg-slate-200"
                }`}
              >
                {CATEGORY_LABELS[cat]} ({counts[cat] || 0})
              </button>
            ))}
          </div>

          <div className="relative w-full md:w-80">
            <Search className="absolute left-3 top-1/2 -translate-y-1/2 h-4 w-4 text-slate-400" />
            <input
              type="text"
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              placeholder="Tìm thiết bị (máy khoan, búa rung, bấc thấm...)"
              className="w-full rounded-xl border border-slate-200 pl-9 pr-3 py-1.5 text-xs focus:border-sky-600 focus:outline-none"
            />
          </div>
        </div>

        {/* Visual 3D Asset Card Grid */}
        {loading ? (
          <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
            {[1, 2, 3, 4].map((i) => (
              <div key={i} className="h-72 animate-pulse rounded-2xl bg-slate-200" />
            ))}
          </div>
        ) : (
          <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
            {filteredAssets.map((asset) => {
              const isSelected = selectedAsset?.code === asset.code;
              return (
                <div
                  key={asset.id}
                  className={`group rounded-2xl border bg-white overflow-hidden shadow-sm transition hover:shadow-md flex flex-col justify-between ${
                    isSelected ? "border-[#0B4F8A] ring-2 ring-sky-200" : "border-slate-200"
                  }`}
                >
                  <div>
                    {/* Real Blender 3D Studio Preview Image */}
                    <button
                      type="button"
                      onClick={() => openInspector(asset)}
                      className="relative w-full aspect-[4/3] bg-slate-900 overflow-hidden block text-left"
                    >
                      {asset.thumbnail_path ? (
                        <img
                          src={asset.thumbnail_path}
                          alt={asset.name}
                          loading="lazy"
                          className="h-full w-full object-cover transition duration-300 group-hover:scale-105"
                        />
                      ) : (
                        <div className="h-full w-full flex flex-col items-center justify-center text-slate-400 text-xs gap-2">
                          <Box className="h-8 w-8 text-sky-400" />
                          <span>Xem mô hình 3D</span>
                        </div>
                      )}
                      <span className="absolute top-2 left-2 rounded-md bg-slate-950/80 px-2 py-0.5 font-mono text-[10px] font-bold text-sky-300">
                        {asset.code}
                      </span>
                      <span className="absolute bottom-2 right-2 inline-flex items-center gap-1 rounded-md bg-[#0B4F8A]/90 px-2 py-0.5 text-[10px] font-bold text-white shadow">
                        <Eye className="h-3 w-3" /> 3D 360°
                      </span>
                    </button>

                    <div className="p-3.5 space-y-1.5">
                      <div className="text-[10px] font-bold text-sky-700 truncate">
                        {asset.metadata?.chapter_ref || asset.category.toUpperCase()}
                      </div>
                      <h3 className="text-sm font-bold text-slate-900 line-clamp-2">{asset.name}</h3>
                      <p className="text-xs text-slate-600 line-clamp-2">{asset.description}</p>
                    </div>
                  </div>

                  <div className="px-3.5 pb-3.5 pt-2 border-t border-slate-100 flex items-center justify-between gap-2 text-[11px]">
                    <button
                      type="button"
                      onClick={() => openInspector(asset)}
                      className="font-bold text-[#0B4F8A] hover:underline inline-flex items-center gap-1"
                    >
                      <Box className="h-3 w-3" /> Xem 3D
                    </button>
                    {asset.metadata?.related_sim_slug && (
                      <Link
                        to={`/lab?sim=${asset.metadata.related_sim_slug}`}
                        className="font-semibold text-slate-600 hover:text-sky-800 inline-flex items-center gap-0.5"
                      >
                        Quy trình <ArrowUpRight className="h-3 w-3" />
                      </Link>
                    )}
                  </div>
                </div>
              );
            })}
          </div>
        )}
      </div>
    </div>
  );
};
