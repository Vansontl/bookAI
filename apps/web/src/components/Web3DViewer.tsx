import React, { Component, Suspense, useEffect, useMemo, useRef, useState } from "react";
import * as THREE from "three";
import { Canvas, useFrame, useThree } from "@react-three/fiber";
import { Html, OrbitControls, useGLTF } from "@react-three/drei";
import {
  Camera,
  Eye,
  Layers,
  Maximize2,
  Minimize2,
  Pause,
  Play,
  RotateCcw,
  Scissors,
  Sliders,
  Sparkles,
} from "lucide-react";
import type { SimulationItem } from "../types";
import { withMediaToken } from "../lib/api";
import type { GeotechSceneProps, ViewerPartInfo } from "./three/types";
import { OutdoorSkyAndLighting } from "./three/SiteEnvironment";
import { resolveSimulationSceneComponent } from "./three/SimulationRegistry";

export type { ViewerPartInfo };

function hasWebGLSupport(): boolean {
  try {
    const canvas = document.createElement("canvas");
    return Boolean(window.WebGLRenderingContext && (canvas.getContext("webgl") || canvas.getContext("webgl2")));
  } catch {
    return false;
  }
}

class GlbErrorBoundary extends Component<
  { fallback: React.ReactNode; children: React.ReactNode },
  { hasError: boolean }
> {
  constructor(props: any) {
    super(props);
    this.state = { hasError: false };
  }
  static getDerivedStateFromError() {
    return { hasError: true };
  }
  render() {
    if (this.state.hasError) return this.props.fallback;
    return this.props.children;
  }
}

const CameraRig: React.FC<{ preset: string; slug: string; controlsRef: React.RefObject<any> }> = ({
  preset,
  slug,
  controlsRef,
}) => {
  const { camera } = useThree();
  useEffect(() => {
    const isTallDamOrExc = slug.includes("ch3") || slug.includes("ch5");
    const map: Record<string, [number, number, number]> = {
      overview: isTallDamOrExc ? [12.5, 8.8, 13.5] : [11.8, 7.6, 12.8],
      plan: [0.01, 20.5, 0.01],
      front: [0, 3.8, 15.5],
      section: [15.5, 2.2, 0.01],
    };
    const pos = map[preset] || map.overview;
    camera.position.set(...pos);
    camera.lookAt(0, -1.0, 0);
    if (controlsRef.current) {
      controlsRef.current.target.set(0, -1.0, 0);
      controlsRef.current.update();
    }
  }, [preset, slug, camera, controlsRef]);
  return null;
};

interface GLBModelProps {
  url: string;
  clippingPlanes: THREE.Plane[];
  isPlaying: boolean;
  speed: number;
  stageIdx: number;
  maxStage: number;
  activeClipName: string;
  showSoil: boolean;
  showEquipment: boolean;
  showStructure: boolean;
  onClipsLoaded?: (names: string[]) => void;
  onSelectPart?: (info: ViewerPartInfo) => void;
}

const GLBModelNode: React.FC<GLBModelProps> = ({
  url,
  clippingPlanes,
  isPlaying,
  speed,
  stageIdx,
  maxStage,
  activeClipName,
  showSoil,
  showEquipment,
  showStructure,
  onClipsLoaded,
  onSelectPart,
}) => {
  const gltf = useGLTF(url) as any;
  const mixerRef = useRef<THREE.AnimationMixer | null>(null);
  const actionsRef = useRef<Record<string, THREE.AnimationAction>>({});

  useEffect(() => {
    const names: string[] = (gltf.animations || []).map((c: THREE.AnimationClip) => c.name || "Clip");
    onClipsLoaded?.(names);
    if (!gltf.animations || gltf.animations.length === 0) return;

    const mixer = new THREE.AnimationMixer(gltf.scene);
    mixerRef.current = mixer;
    const map: Record<string, THREE.AnimationAction> = {};
    gltf.animations.forEach((clip: THREE.AnimationClip) => {
      const act = mixer.clipAction(clip);
      act.setLoop(THREE.LoopRepeat, Infinity);
      map[clip.name || "Clip"] = act;
    });
    actionsRef.current = map;

    const picked = map[activeClipName] || map[names[0]];
    if (picked) {
      Object.values(map).forEach((a) => a.stop());
      picked.play();
    }
    return () => {
      mixer.stopAllAction();
    };
  }, [gltf, activeClipName]);

  useEffect(() => {
    const actions = Object.values(actionsRef.current);
    const activeAction = actionsRef.current[activeClipName] || actions[0];
    if (!isPlaying && activeAction && mixerRef.current) {
      const dur = activeAction.getClip().duration || 1.0;
      const ratio = maxStage > 1 ? (stageIdx - 1) / (maxStage - 1) : 0;
      mixerRef.current.setTime(dur * Math.max(0, Math.min(0.99, ratio)));
    }
  }, [stageIdx, maxStage, isPlaying, activeClipName]);

  useFrame((_, delta) => {
    if (mixerRef.current && isPlaying) {
      mixerRef.current.update(delta * speed);
    }
  });

  useEffect(() => {
    gltf.scene.traverse((obj: any) => {
      const lower = String(obj.name || "").toLowerCase();
      if (lower.startsWith("soil_") || lower.includes("water_table") || lower.includes("plinth")) {
        obj.visible = showSoil;
      } else if (
        lower.includes("rig") ||
        lower.includes("crane") ||
        lower.includes("mixer") ||
        lower.includes("slurry") ||
        lower.includes("desander") ||
        lower.includes("excavator")
      ) {
        obj.visible = showEquipment;
      } else if (
        lower.includes("casing") ||
        lower.includes("rebar") ||
        lower.includes("tremie") ||
        lower.includes("concrete") ||
        lower.includes("sonic")
      ) {
        obj.visible = showStructure;
      }
      if (obj.isMesh && obj.material) {
        const mats = Array.isArray(obj.material) ? obj.material : [obj.material];
        mats.forEach((m: any) => {
          m.clippingPlanes = clippingPlanes;
          m.clipShadows = true;
          m.side = THREE.DoubleSide;
          m.needsUpdate = true;
        });
      }
    });
  }, [gltf, clippingPlanes, showSoil, showEquipment, showStructure]);

  return (
    <primitive
      object={gltf.scene}
      rotation={[-Math.PI / 2, 0, 0]}
      onClick={(e: any) => {
        e.stopPropagation();
        if (onSelectPart && e.object?.name) {
          const lower = String(e.object.name).toLowerCase();
          const cat: ViewerPartInfo["category"] =
            lower.includes("soil") || lower.includes("water")
              ? "Địa tầng"
              : lower.includes("rig") || lower.includes("crane") || lower.includes("mixer") || lower.includes("slurry")
              ? "Thiết bị"
              : "Kết cấu";
          onSelectPart({
            id: String(e.object.name),
            name: String(e.object.name).replace(/_/g, " "),
            category: cat,
            role: "Thành phần hình học trích xuất từ mô hình Blender PBR gốc.",
            specs: "Hỗ trợ mặt cắt địa chất X/Y/Z và AnimationMixer theo giai đoạn.",
          });
        }
      }}
    />
  );
};

const GeotechSceneRouter: React.FC<GeotechSceneProps> = (props) => {
  const SceneComp = resolveSimulationSceneComponent(props.slug);
  return SceneComp ? <SceneComp {...props} /> : <Html center><div className="w-64 rounded-lg bg-white p-3 text-center text-sm text-slate-800 shadow">Chưa có mô hình tương tác cho học liệu này. Vui lòng chọn video hoặc mô hình Blender nếu có.</div></Html>;
};

const Engineering2DCrossSection: React.FC<{ simulation: SimulationItem; stageIdx: number; beforeMode: boolean }> = ({
  simulation,
  stageIdx,
  beforeMode,
}) => {
  const s = simulation.slug;
  const ch = simulation.chapter_number || 1;
  const curStep = simulation.steps?.[stageIdx - 1];
  if (!resolveSimulationSceneComponent(s)) return <div className="flex h-full flex-col items-center justify-center gap-2 bg-slate-50 p-6 text-center text-slate-700"><strong>{simulation.title}</strong><p>{curStep?.title}</p><p className="text-sm">Chưa có sơ đồ 2D được xác định cho học liệu này. Hãy chọn video hoặc GLB nếu có.</p></div>;

  return (
    <div className="h-full w-full flex flex-col items-center justify-center p-3 bg-slate-50 text-slate-800">
      <svg viewBox="0 0 680 320" className="w-full max-w-3xl h-full border border-slate-200 rounded-xl bg-sky-50/40 shadow-inner">
        {/* Sky backdrop */}
        <rect x="0" y="0" width="680" height="105" fill="#e0f2fe" />
        {/* Stratified Soil Layers */}
        <rect x="0" y="105" width="680" height="45" fill="#d4be9e" />
        <rect x="0" y="150" width="680" height="75" fill="#8b7d6b" />
        <rect x="0" y="225" width="680" height="50" fill="#dfc496" />
        <rect x="0" y="275" width="680" height="45" fill="#64748b" />
        {/* Wavy Horizon Boundaries */}
        <path d="M0 150 Q170 144 340 151 T680 149" fill="none" stroke="#5c4f41" strokeWidth="1.5" />
        <path d="M0 225 Q170 232 340 224 T680 226" fill="none" stroke="#7c5d3a" strokeWidth="1.5" />
        <path d="M0 275 Q170 271 340 277 T680 273" fill="none" stroke="#334155" strokeWidth="1.8" />
        {/* Groundwater Table */}
        <line x1="0" y1="132" x2="680" y2="132" stroke="#0284c7" strokeDasharray="7 4" strokeWidth="2" />
        <text x="14" y="126" fontSize="11" fontWeight="bold" fill="#0369a1">▽ Mực nước ngầm (MNN)</text>

        <text x="14" y="143" fontSize="10" fill="#44403c">Lớp 1: Đất đắp / Sét dẻo mềm</text>
        <text x="14" y="192" fontSize="10" fill="#f8fafc">Lớp 2: Bùn sét yếu bão hòa nước</text>
        <text x="14" y="255" fontSize="10" fill="#44403c">Lớp 3: Cát hạt trung chứa nước</text>
        <text x="14" y="302" fontSize="10" fill="#f8fafc">Lớp 4: Sét cứng / Đá phong hóa chịu lực</text>

        {!beforeMode && (
          <g>
            {(s.includes("pvd") || s.includes("vacuum")) && (
              <>
                <rect x="170" y="88" width="340" height="17" fill="#eab308" opacity="0.85" />
                {s.includes("vacuum") ? (
                  <rect x="165" y="79" width="350" height="9" fill="#0369a1" opacity="0.88" rx="3" />
                ) : (
                  <polygon points="190,88 220,52 460,52 490,88" fill="#a8764a" opacity="0.9" />
                )}
                {[210, 265, 320, 375, 430].map((px) => (
                  <rect key={px} x={px} y="102" width="7" height="145" fill="#0284c7" rx="1" />
                ))}
                <text x="235" y="45" fontSize="11" fontWeight="bold" fill="#0c4a6e">
                  {s.includes("vacuum") ? "Cố kết chân không (-75 kPa) & Màng kín khí HDPE" : "Đắp gia tải + Đệm cát + Bấc thấm PVD"}
                </text>
              </>
            )}

            {(s.includes("compaction") || s.includes("replacement") || s.includes("sand-piles") || s.includes("bamboo") || s.includes("dsm") || s.includes("jet") || s.includes("other-soft")) && (
              <>
                {s.includes("replacement") && <rect x="190" y="105" width="300" height="65" fill="#eab308" opacity="0.82" />}
                {(s.includes("dsm") || s.includes("jet") || s.includes("sand-piles")) &&
                  [220, 275, 330, 385, 440].map((cx) => (
                    <rect
                      key={cx}
                      x={cx}
                      y="105"
                      width={s.includes("jet") ? 36 : 22}
                      height="175"
                      fill={s.includes("sand-piles") ? "#d97706" : "#059669"}
                      opacity="0.82"
                      rx="3"
                    />
                  ))}
                {s.includes("bamboo") &&
                  [235, 265, 295, 325, 355, 385, 415].map((bx) => (
                    <rect key={bx} x={bx} y="142" width="7" height="105" fill="#65a30d" rx="1" />
                  ))}
                {s.includes("dynamic") && (
                  <>
                    <rect x="315" y="42" width="46" height="32" fill="#334155" />
                    <circle cx="338" cy="155" r="38" fill="none" stroke="#ea580c" strokeDasharray="5 3" strokeWidth="2.5" />
                  </>
                )}
                <text x="215" y="55" fontSize="11" fontWeight="bold" fill="#7c2d12">
                  {simulation.title} — Bước {stageIdx}: {curStep?.title}
                </text>
              </>
            )}

            {s.includes("ch3") && (
              <>
                <polygon points="180,105 220,25 270,25 350,105" fill="#94a3b8" stroke="#475569" strokeWidth="1.5" />
                <rect x="0" y="42" width="212" height="63" fill="#0ea5e9" opacity="0.45" />
                {s.includes("bentonite") ? (
                  <rect x="260" y="105" width="32" height="190" fill="#78716c" stroke="#44403c" strokeWidth="2" />
                ) : (
                  [235, 260, 285].map((gx) => (
                    <rect key={gx} x={gx} y="105" width="16" height="185" fill="#059669" opacity="0.82" rx="3" />
                  ))
                )}
                <path d="M120 105 C140 280, 320 305, 420 120" fill="none" stroke="#0284c7" strokeWidth="2.5" strokeDasharray="5 3" />
                <text x="295" y="60" fontSize="11" fontWeight="bold" fill="#065f46">
                  {s.includes("sleeve") ? "Ống măng séc & Tampon kép nền cát sỏi" : s.includes("bentonite") ? "Tường hào Bentonite liên tục" : "Đập thủy lợi & Màn chống thấm"}
                </text>
              </>
            )}

            {(s.includes("ch5") || s.includes("plaxis")) && (
              <>
                <rect x="85" y="25" width="95" height="80" fill="#efe8dc" stroke="#64748b" strokeWidth="1.5" />
                <rect x="210" y="95" width={s.includes("barrette") ? 18 : 10} height="190" fill="#1e3a5f" />
                <rect x="460" y="95" width={s.includes("barrette") ? 18 : 10} height="190" fill="#1e3a5f" />
                <rect x="220" y="105" width="240" height="105" fill={s.includes("bottom-sealing") ? "#bae6fd" : "#e2e8f0"} />
                {s.includes("bottom-sealing") && <rect x="220" y="195" width="240" height="32" fill="#64748b" />}
                {!s.includes("ground-anchors") && !s.includes("bottom-sealing") && (
                  <>
                    <line x1="220" y1="130" x2="460" y2="130" stroke="#d97706" strokeWidth="6" />
                    <line x1="220" y1="175" x2="460" y2="175" stroke="#d97706" strokeWidth="6" />
                  </>
                )}
                {s.includes("ground-anchors") && (
                  <>
                    <line x1="215" y1="145" x2="110" y2="195" stroke="#dc2626" strokeWidth="4" />
                    <line x1="465" y1="145" x2="575" y2="205" stroke="#059669" strokeWidth="5" />
                  </>
                )}
                <text x="235" y="88" fontSize="11" fontWeight="bold" fill="#0f172a">
                  Ch.{ch} Bảo vệ hố móng — {curStep?.title || "Giai đoạn " + stageIdx}
                </text>
              </>
            )}

            {!(s.includes("pvd") || s.includes("vacuum") || s.includes("compaction") || s.includes("replacement") || s.includes("sand-piles") || s.includes("bamboo") || s.includes("dsm") || s.includes("jet") || s.includes("other-soft") || s.includes("ch3") || s.includes("ch5") || s.includes("plaxis")) && (
              <>
                <rect x="312" y="96" width="56" height="62" fill="none" stroke="#ea580c" strokeWidth="5" />
                <rect x="318" y="105" width="44" height="186" fill={s.includes("steel") ? "#334155" : "#94a3b8"} stroke="#334155" strokeWidth="1.5" />
                <line x1="326" y1="102" x2="326" y2="288" stroke="#1e293b" strokeWidth="2" />
                <line x1="354" y1="102" x2="354" y2="288" stroke="#1e293b" strokeWidth="2" />
                <rect x="336" y="75" width="8" height="205" fill="#0B4F8A" />
                <text x="215" y="64" fontSize="11" fontWeight="bold" fill="#0B4F8A">
                  Ch.{ch} Mặt cắt Kết cấu — {curStep?.title || "Giai đoạn " + stageIdx}
                </text>
              </>
            )}
          </g>
        )}
      </svg>
    </div>
  );
};

interface Web3DViewerProps {
  simulation: SimulationItem;
  compact?: boolean;
  externalStageIdx?: number;
  externalCameraPreset?: string;
}

export const Web3DViewer: React.FC<Web3DViewerProps> = ({
  simulation,
  compact = false,
  externalStageIdx,
  externalCameraPreset,
}) => {
  const [webglOk] = useState(() => hasWebGLSupport());
  const [mode2D, setMode2D] = useState(!webglOk);
  const [highQuality, setHighQuality] = useState(true);
  const [useGlbMode, setUseGlbMode] = useState(() => !resolveSimulationSceneComponent(simulation.slug) && Boolean(simulation.glb_url));
  const [glbClips, setGlbClips] = useState<string[]>([]);
  const [activeClipName, setActiveClipName] = useState("");

  const [preset, setPreset] = useState("overview");
  const [stageIdx, setStageIdx] = useState(1);
  const [isPlaying, setIsPlaying] = useState(true);
  const [speed, setSpeed] = useState(1);
  const [beforeMode, setBeforeMode] = useState(false);
  const [showSoil, setShowSoil] = useState(true);
  const [showEquipment, setShowEquipment] = useState(true);
  const [showStructure, setShowStructure] = useState(true);
  const [showLabels, setShowLabels] = useState(true);
  const [clipX, setClipX] = useState(8);
  const [clipY, setClipY] = useState(8);
  const [clipZ, setClipZ] = useState(8);
  const [selectedPart, setSelectedPart] = useState<ViewerPartInfo | null>(null);
  const [isFullscreen, setIsFullscreen] = useState(false);

  const [params, setParams] = useState<Record<string, number>>(() => {
    const init: Record<string, number> = {};
    (simulation.parameters || []).forEach((p) => {
      init[p.name] = p.default;
    });
    return init;
  });

  // Reset per-simulation state cleanly when user switches between the 9 models
  useEffect(() => {
    const init: Record<string, number> = {};
    (simulation.parameters || []).forEach((p) => {
      init[p.name] = p.default;
    });
    setParams(init);
    setStageIdx(1);
    setIsPlaying(true);
    setBeforeMode(false);
    setUseGlbMode(!resolveSimulationSceneComponent(simulation.slug) && Boolean(simulation.glb_url));
    setGlbClips([]);
    setActiveClipName("");
    setSelectedPart(null);
    setPreset("overview");
    setClipX(8);
    setClipY(8);
    setClipZ(8);
  }, [simulation.slug]);

  useEffect(() => {
    if (externalStageIdx !== undefined && externalStageIdx >= 1) {
      setStageIdx(externalStageIdx);
      setIsPlaying(false);
    }
  }, [externalStageIdx, simulation.slug]);

  useEffect(() => {
    if (externalCameraPreset) {
      setPreset(externalCameraPreset);
    }
  }, [externalCameraPreset, simulation.slug]);

  const controlsRef = useRef<any>(null);
  const containerRef = useRef<HTMLDivElement | null>(null);
  const maxStage = Math.max(1, simulation.steps?.length || 1);

  const clippingPlanes = useMemo(
    () => [
      new THREE.Plane(new THREE.Vector3(-1, 0, 0), clipX),
      new THREE.Plane(new THREE.Vector3(0, -1, 0), clipY),
      new THREE.Plane(new THREE.Vector3(0, 0, -1), clipZ),
    ],
    [clipX, clipY, clipZ]
  );

  useEffect(() => {
    if (!isPlaying || maxStage <= 1) return;
    const timer = setInterval(() => {
      setStageIdx((s) => (s >= maxStage ? 1 : s + 1));
    }, Math.round(3000 / speed));
    return () => clearInterval(timer);
  }, [isPlaying, speed, maxStage]);

  const currentStep = simulation.steps?.[stageIdx - 1];

  const toggleFullscreen = async () => {
    if (!containerRef.current) return;
    if (!document.fullscreenElement) {
      await containerRef.current.requestFullscreen().catch(() => undefined);
      setIsFullscreen(true);
    } else {
      await document.exitFullscreen().catch(() => undefined);
      setIsFullscreen(false);
    }
  };

  return (
    <div ref={containerRef} className="flex flex-col rounded-2xl border border-slate-200 bg-white shadow-sm overflow-hidden">
      {/* Header Badge & Model Switcher */}
      <div className="flex flex-wrap items-center justify-between gap-2 border-b border-slate-200 bg-slate-50 px-4 py-2.5">
        <div>
          <div className="flex flex-wrap items-center gap-2">
            <span className="rounded-full bg-indigo-100 px-2.5 py-0.5 text-[11px] font-bold text-indigo-800">
              {simulation.level_badge}
            </span>
            <span className="text-xs text-slate-500">{simulation.source_ref}</span>
          </div>
          <h3 className="text-sm font-bold text-slate-900 mt-0.5">{simulation.title}</h3>
        </div>

        <div className="flex flex-wrap items-center gap-1.5 text-xs">
          {useGlbMode && glbClips.length > 0 && (
            <select
              aria-label="Chọn animation clip GLB"
              value={activeClipName}
              onChange={(e) => setActiveClipName(e.target.value)}
              className="rounded-md border border-purple-200 bg-purple-50 px-2 py-1 font-semibold text-purple-900"
            >
              {glbClips.map((cn) => (
                <option key={cn} value={cn}>
                  Clip: {cn}
                </option>
              ))}
            </select>
          )}
          {simulation.glb_url && !mode2D && (
            <button
              type="button"
              onClick={() => setUseGlbMode(!useGlbMode)}
              className={`rounded-md border px-2.5 py-1 font-semibold transition ${
                useGlbMode
                  ? "border-purple-300 bg-purple-50 text-purple-800"
                  : "border-slate-300 bg-white text-slate-700 hover:bg-slate-100"
              }`}
            >
              {useGlbMode ? "Đang xem Blender GLB" : "Xem file Blender .GLB"}
            </button>
          )}
          {!mode2D && (
            <button
              type="button"
              onClick={() => setHighQuality(!highQuality)}
              title="Chuyển đổi chất lượng bóng đổ và texture 3D"
              className={`inline-flex items-center gap-1 rounded-md border px-2.5 py-1 font-semibold ${
                highQuality
                  ? "border-sky-300 bg-sky-50 text-sky-800"
                  : "border-slate-300 bg-white text-slate-600"
              }`}
            >
              <Sparkles className="h-3 w-3" />
              {highQuality ? "Đồ họa Cao" : "Tiết kiệm GPU"}
            </button>
          )}
          <button
            type="button"
            onClick={() => setMode2D(!mode2D)}
            className="rounded-md border border-slate-300 bg-white px-2.5 py-1 font-semibold text-slate-700 hover:bg-slate-100"
          >
            {mode2D ? "Chuyển sang 3D WebGL" : "Chế độ 2D mặt cắt"}
          </button>
          <button
            type="button"
            onClick={toggleFullscreen}
            aria-label="Toàn màn hình 3D"
            className="rounded-md border border-slate-300 bg-white p-1.5 text-slate-700 hover:bg-slate-100"
          >
            {isFullscreen ? <Minimize2 className="h-3.5 w-3.5" /> : <Maximize2 className="h-3.5 w-3.5" />}
          </button>
        </div>
      </div>

      {/* 3D Canvas or 2D Engineering Cross-Section SVG */}
      <div className={`relative w-full bg-slate-900 ${compact ? "h-80" : "h-[480px]"}`}>
        {mode2D ? (
          <Engineering2DCrossSection simulation={simulation} stageIdx={stageIdx} beforeMode={beforeMode} />
        ) : (
          <Canvas
            shadows={highQuality}
            dpr={highQuality ? [1, 2] : [1, 1.25]}
            camera={{ position: [12, 7.8, 13], fov: 40 }}
            gl={{ localClippingEnabled: true, antialias: highQuality, powerPreference: "high-performance" }}
          >
            <OutdoorSkyAndLighting highQuality={highQuality} />
            <CameraRig preset={preset} slug={simulation.slug} controlsRef={controlsRef} />

            {useGlbMode && simulation.glb_url ? (
              <GlbErrorBoundary key={simulation.slug + ":" + simulation.glb_url}
                fallback={
                  <GeotechSceneRouter
                    slug={simulation.slug}
                    stageIndex={stageIdx}
                    maxStage={maxStage}
                    isPlaying={isPlaying}
                    speed={speed}
                    beforeMode={beforeMode}
                    highQuality={highQuality}
                    showSoil={showSoil}
                    showEquipment={showEquipment}
                    showStructure={showStructure}
                    showLabels={showLabels}
                    params={params}
                    clippingPlanes={clippingPlanes}
                    onSelectPart={setSelectedPart}
                  />
                }
              >
                <Suspense fallback={null}>
                  <GLBModelNode
                    url={withMediaToken(simulation.glb_url)}
                    clippingPlanes={clippingPlanes}
                    isPlaying={isPlaying}
                    speed={speed}
                    stageIdx={stageIdx}
                    maxStage={maxStage}
                    activeClipName={activeClipName}
                    showSoil={showSoil}
                    showEquipment={showEquipment}
                    showStructure={showStructure}
                    onClipsLoaded={(names) => {
                      setGlbClips(names);
                      if (!activeClipName && names.length > 0) setActiveClipName(names[0]);
                    }}
                    onSelectPart={setSelectedPart}
                  />
                </Suspense>
              </GlbErrorBoundary>
            ) : (
              <GeotechSceneRouter
                slug={simulation.slug}
                stageIndex={stageIdx}
                maxStage={maxStage}
                isPlaying={isPlaying}
                speed={speed}
                beforeMode={beforeMode}
                highQuality={highQuality}
                showSoil={showSoil}
                showEquipment={showEquipment}
                showStructure={showStructure}
                showLabels={showLabels}
                params={params}
                clippingPlanes={clippingPlanes}
                onSelectPart={setSelectedPart}
              />
            )}

            <OrbitControls ref={controlsRef} enableDamping dampingFactor={0.08} maxPolarAngle={Math.PI * 0.495} />
          </Canvas>
        )}

        {/* Camera Presets & Layer Controls Overlay */}
        {!mode2D && (
          <div className="pointer-events-none absolute top-2.5 left-2.5 right-2.5 flex flex-wrap justify-between gap-2 text-[11px]">
            <div className="pointer-events-auto flex flex-wrap gap-1 rounded-lg bg-slate-900/78 p-1 backdrop-blur border border-slate-700/70">
              {[
                ["overview", "Tổng thể"],
                ["front", "Chính diện"],
                ["plan", "Mặt bằng"],
                ["section", "Mặt cắt"],
              ].map(([id, lbl]) => (
                <button
                  key={id}
                  type="button"
                  onClick={() => setPreset(id)}
                  className={`flex items-center gap-1 rounded px-2 py-1 font-semibold transition ${
                    preset === id ? "bg-sky-600 text-white" : "text-slate-200 hover:bg-slate-700"
                  }`}
                >
                  <Camera className="h-3 w-3" /> {lbl}
                </button>
              ))}
            </div>

            <div className="pointer-events-auto flex flex-wrap gap-1 rounded-lg bg-slate-900/78 p-1 backdrop-blur border border-slate-700/70">
              {[
                ["Địa tầng", showSoil, setShowSoil],
                ["Thiết bị", showEquipment, setShowEquipment],
                ["Kết cấu", showStructure, setShowStructure],
                ["Nhãn", showLabels, setShowLabels],
              ].map(([lbl, state, setter]: any) => (
                <button
                  key={lbl}
                  type="button"
                  onClick={() => setter(!state)}
                  className={`flex items-center gap-1 rounded px-2 py-1 font-semibold transition ${
                    state ? "bg-emerald-600 text-white" : "text-slate-300 hover:bg-slate-700"
                  }`}
                >
                  <Eye className="h-3 w-3" /> {lbl}
                </button>
              ))}
              <button
                type="button"
                onClick={() => setBeforeMode(!beforeMode)}
                className={`rounded px-2 py-1 font-semibold ${
                  beforeMode ? "bg-amber-600 text-white" : "bg-slate-800 text-slate-200 hover:bg-slate-700"
                }`}
              >
                {beforeMode ? "Hiện trạng: Trước xử lý" : "Trước / Sau"}
              </button>
            </div>
          </div>
        )}

        {/* Clicked Part Info Banner */}
        {selectedPart && (
          <div className="absolute bottom-2.5 left-2.5 right-2.5 md:right-auto md:max-w-md rounded-xl bg-slate-900/92 p-3 text-xs text-white shadow-xl backdrop-blur border border-sky-500/45">
            <div className="flex items-start justify-between gap-2">
              <div>
                {selectedPart.category && (
                  <span className="text-[10px] font-bold uppercase tracking-wider text-amber-300">
                    {selectedPart.category}
                  </span>
                )}
                <div className="font-bold text-sky-300">{selectedPart.name}</div>
              </div>
              <button
                type="button"
                onClick={() => setSelectedPart(null)}
                className="text-slate-400 hover:text-white font-bold"
              >
                ✕
              </button>
            </div>
            <div className="mt-1 text-slate-200">
              <strong>Vai trò:</strong> {selectedPart.role}
            </div>
            <div className="mt-0.5 text-slate-300">
              <strong>Kỹ thuật:</strong> {selectedPart.specs}
            </div>
          </div>
        )}
      </div>

      {/* Stage Timeline + Clipping Planes + Dynamic Parameters */}
      <div className="grid gap-4 p-4 lg:grid-cols-12 bg-white border-t border-slate-200 text-xs min-w-0">
        {/* Left: Construction Stages Timeline */}
        <div className="lg:col-span-7 min-w-0 space-y-2.5">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <div className="flex flex-wrap items-center gap-1.5">
              <button
                type="button"
                onClick={() => setIsPlaying(!isPlaying)}
                className="inline-flex items-center gap-1 rounded-lg bg-[#0B4F8A] px-3 py-1.5 font-bold text-white hover:bg-sky-800"
              >
                {isPlaying ? <Pause className="h-3.5 w-3.5" /> : <Play className="h-3.5 w-3.5" />}
                {isPlaying ? "Tạm dừng" : "Chạy trình tự"}
              </button>
              <button
                type="button"
                onClick={() => {
                  setIsPlaying(false);
                  setStageIdx(1);
                }}
                className="inline-flex items-center gap-1 rounded-lg border border-slate-200 px-2.5 py-1.5 font-semibold text-slate-700 hover:bg-slate-50"
              >
                <RotateCcw className="h-3.5 w-3.5" /> Tua lại
              </button>
              {[0.5, 1, 2].map((sp) => (
                <button
                  key={sp}
                  type="button"
                  onClick={() => setSpeed(sp)}
                  className={`rounded px-2 py-1 font-semibold ${
                    speed === sp ? "bg-sky-100 text-sky-800" : "text-slate-500 hover:bg-slate-100"
                  }`}
                >
                  {sp}x
                </button>
              ))}
            </div>
            <span className="font-semibold text-slate-500">
              Bước {stageIdx}/{maxStage}
            </span>
          </div>

          {/* Step pills */}
          <div className="flex flex-wrap gap-1.5">
            {(simulation.steps || []).map((st) => (
              <button
                key={st.step_index}
                type="button"
                onClick={() => {
                  setIsPlaying(false);
                  setStageIdx(st.step_index);
                }}
                className={`rounded-lg border px-2.5 py-1 text-left transition ${
                  stageIdx === st.step_index
                    ? "border-[#0B4F8A] bg-sky-50 text-[#0B4F8A] font-bold"
                    : "border-slate-200 text-slate-600 hover:bg-slate-50"
                }`}
              >
                {st.step_index}. {st.title}
              </button>
            ))}
          </div>

          {currentStep && (
            <div className="rounded-xl border border-slate-200 bg-slate-50 p-3 space-y-1">
              <div className="font-bold text-slate-900">{currentStep.title}</div>
              <p className="text-slate-700">
                <strong>Mục đích:</strong> {currentStep.purpose}
              </p>
              {currentStep.tasks?.length > 0 && (
                <p className="text-slate-600">
                  <strong>Công việc:</strong> {currentStep.tasks.join(" • ")}
                </p>
              )}
              {currentStep.qc_checks?.length > 0 && (
                <p className="text-emerald-800">
                  <strong>Kiểm soát QC:</strong> {currentStep.qc_checks.join(" • ")}
                </p>
              )}
              {currentStep.technical_notes && (
                <p className="text-amber-800">
                  <strong>Lưu ý kỹ thuật:</strong> {currentStep.technical_notes}
                </p>
              )}
            </div>
          )}
        </div>

        {/* Right: Clipping Planes + Parameter Sliders */}
        <div className="lg:col-span-5 min-w-0 space-y-3">
          <div className="rounded-xl border border-slate-200 p-3">
            <div className="flex items-center justify-between gap-2 mb-2">
              <span className="flex items-center gap-1.5 font-bold text-slate-800 min-w-0">
                <Scissors className="h-3.5 w-3.5 shrink-0 text-sky-700" />
                Mặt phẳng cắt lớp địa chất (Clipping Planes)
              </span>
              <button
                type="button"
                onClick={() => {
                  setClipX(8);
                  setClipY(8);
                  setClipZ(8);
                }}
                className="shrink-0 text-[11px] font-semibold text-sky-700 hover:underline"
              >
                Đặt lại
              </button>
            </div>
            <div className="space-y-1.5">
              {[
                ["Cắt phương X", clipX, setClipX, -5, 8],
                ["Cắt phương Y (Độ sâu)", clipY, setClipY, -4, 8],
                ["Cắt phương Z", clipZ, setClipZ, -4, 8],
              ].map(([lbl, val, setter, mn, mx]: any) => (
                <div key={lbl} className="flex items-center gap-2 min-w-0">
                  <span className="w-24 sm:w-36 shrink-0 truncate text-slate-600">{lbl}</span>
                  <input
                    type="range"
                    min={mn}
                    max={mx}
                    step={0.2}
                    value={val}
                    onChange={(e) => setter(parseFloat(e.target.value))}
                    className="min-w-0 flex-1 w-full accent-[#0B4F8A]"
                  />
                  <span className="w-9 shrink-0 text-right font-mono">{val.toFixed(1)}</span>
                </div>
              ))}
            </div>
          </div>

          {simulation.parameters && simulation.parameters.length > 0 && (
            <div className="rounded-xl border border-slate-200 p-3">
              <div className="flex items-center gap-1.5 font-bold text-slate-800 mb-2">
                <Sliders className="h-3.5 w-3.5 text-sky-700" />
                Tham số tương tác mô hình
              </div>
              <div className="space-y-2">
                {simulation.parameters.map((pr) => (
                  <div key={pr.name} className="flex items-center gap-2 min-w-0">
                    <span className="w-24 sm:w-40 shrink-0 text-slate-600 truncate" title={pr.label}>
                      {pr.label}
                    </span>
                    <input
                      type="range"
                      min={pr.min}
                      max={pr.max}
                      step={pr.max - pr.min <= 5 ? 0.1 : 1}
                      value={params[pr.name] ?? pr.default}
                      onChange={(e) => setParams({ ...params, [pr.name]: parseFloat(e.target.value) })}
                      className="min-w-0 flex-1 w-full accent-[#0B4F8A]"
                    />
                    <span className="w-14 shrink-0 text-right font-mono">
                      {params[pr.name] ?? pr.default} {pr.unit}
                    </span>
                  </div>
                ))}
              </div>
            </div>
          )}

          {simulation.simplification_note && (
            <div className="rounded-lg bg-amber-50 p-2.5 text-[11px] text-amber-900 border border-amber-200">
              <strong>Giới hạn mô phỏng giáo dục:</strong> {simulation.simplification_note}
            </div>
          )}
        </div>
      </div>
    </div>
  );
};
