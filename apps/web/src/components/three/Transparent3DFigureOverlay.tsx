import React, { Component, Suspense, useEffect, useMemo, useRef, useState } from "react";
import { Link } from "react-router-dom";
import * as THREE from "three";
import { Canvas, useFrame, useThree } from "@react-three/fiber";
import { Center, OrbitControls, useGLTF } from "@react-three/drei";
import {
  ArrowUpRight,
  Box,
  Compass,
  Eye,
  Image as ImageIcon,
  Layers,
  Pause,
  RotateCcw,
  RotateCw,
  Sparkles,
  Wrench,
  X,
} from "lucide-react";
import { getAuthToken, withMediaToken } from "../../lib/api";

export interface Figure3DTarget {
  title: string;
  subtitle?: string;
  sourceRef?: string;
  figureCode?: string;
  simulationSlug?: string | null;
  assetCode?: string | null;
  glbUrl?: string | null;
  sceneGlbUrl?: string | null;
  assetGlbUrl?: string | null;
  originalImageUrl?: string | null;
  bookId?: string;
}

class HologramErrorBoundary extends Component<{ fallback: React.ReactNode; children: React.ReactNode }, { err: boolean }> {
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

const CameraViewController: React.FC<{ preset: string; controlsRef: React.RefObject<any>; version: number }> = ({
  preset,
  controlsRef,
  version,
}) => {
  const { camera } = useThree();
  useEffect(() => {
    const map: Record<string, [number, number, number]> = {
      iso: [8.8, 5.2, 9.8],
      front: [0.0, 2.2, 12.2],
      top: [0.01, 12.8, 0.01],
      side: [12.0, 2.5, 0.01],
    };
    const pos = map[preset] || map.iso;
    camera.position.set(...pos);
    camera.lookAt(0, 0, 0);
    if (controlsRef.current) {
      controlsRef.current.target.set(0, 0, 0);
      controlsRef.current.update();
    }
  }, [preset, version, camera, controlsRef]);
  return null;
};

const FloatingGlbModel: React.FC<{ url: string; animateFloat: boolean; wireframe: boolean }> = ({
  url,
  animateFloat,
  wireframe,
}) => {
  const gltf = useGLTF(withMediaToken(url));
  const groupRef = useRef<THREE.Group>(null);

  const normalized = useMemo(() => {
    const cloned = gltf.scene.clone(true);
    const box = new THREE.Box3().setFromObject(cloned);
    const size = new THREE.Vector3();
    box.getSize(size);
    const maxDim = Math.max(0.01, size.x, size.y, size.z);
    const targetScale = 6.2 / maxDim;
    cloned.traverse((obj: any) => {
      if (obj.isMesh && obj.material) {
        const mats = Array.isArray(obj.material) ? obj.material : [obj.material];
        mats.forEach((m: any) => {
          m.wireframe = wireframe;
          m.side = THREE.DoubleSide;
          m.needsUpdate = true;
        });
      }
    });
    return { cloned, targetScale };
  }, [gltf.scene, wireframe]);

  useFrame(({ clock }) => {
    if (groupRef.current) {
      if (animateFloat) {
        const t = clock.getElapsedTime();
        groupRef.current.position.y = Math.sin(t * 1.65) * 0.14;
      } else {
        groupRef.current.position.y = 0;
      }
    }
  });

  return (
    <group ref={groupRef}>
      <Center>
        <group scale={[normalized.targetScale, normalized.targetScale, normalized.targetScale]}>
          <primitive object={normalized.cloned} />
        </group>
      </Center>
    </group>
  );
};

const HologramOrbitalAura: React.FC<{ animate: boolean }> = ({ animate }) => {
  const outerRef = useRef<THREE.Mesh>(null);
  const innerRef = useRef<THREE.Mesh>(null);
  useFrame(({ clock }) => {
    if (!animate) return;
    const t = clock.getElapsedTime();
    if (outerRef.current) outerRef.current.rotation.z = t * 0.25;
    if (innerRef.current) innerRef.current.rotation.z = -t * 0.4;
  });
  return (
    <group position={[0, -2.95, 0]} rotation={[-Math.PI / 2, 0, 0]}>
      <mesh ref={outerRef}>
        <ringGeometry args={[3.35, 3.52, 64]} />
        <meshBasicMaterial color="#38bdf8" transparent opacity={0.48} side={THREE.DoubleSide} />
      </mesh>
      <mesh ref={innerRef}>
        <ringGeometry args={[2.55, 2.63, 48, 1, 0, Math.PI * 1.4]} />
        <meshBasicMaterial color="#10b981" transparent opacity={0.55} side={THREE.DoubleSide} />
      </mesh>
      <mesh>
        <circleGeometry args={[2.4, 48]} />
        <meshBasicMaterial color="#0ea5e9" transparent opacity={0.07} />
      </mesh>
    </group>
  );
};

const HologramFallbackBox: React.FC<{ animate: boolean }> = ({ animate }) => {
  const ref = useRef<THREE.Group>(null);
  useFrame(({ clock }) => {
    if (ref.current && animate) {
      const t = clock.getElapsedTime();
      ref.current.rotation.y = t * 0.5;
      ref.current.position.y = Math.sin(t * 1.8) * 0.14;
    }
  });
  return (
    <group ref={ref}>
      <mesh>
        <boxGeometry args={[2.4, 2.4, 2.4]} />
        <meshStandardMaterial color="#0ea5e9" roughness={0.25} metalness={0.5} transparent opacity={0.82} />
      </mesh>
      <mesh>
        <boxGeometry args={[2.55, 2.55, 2.55]} />
        <meshBasicMaterial color="#7dd3fc" wireframe transparent opacity={0.45} />
      </mesh>
    </group>
  );
};

export const Transparent3DFigureOverlay: React.FC<{
  target: Figure3DTarget;
  onClose: () => void;
}> = ({ target, onClose }) => {
  const [autoRotate, setAutoRotate] = useState(true);
  const [animateFloat, setAnimateFloat] = useState(true);
  const [wireframe, setWireframe] = useState(false);
  const [showOriginalRef, setShowOriginalRef] = useState(false);
  const [camPreset, setCamPreset] = useState("iso");
  const [camVersion, setCamVersion] = useState(0);

  // Allow switching cleanly between standalone equipment/asset GLB vs full cutaway scene GLB
  const hasBoth = Boolean(target.assetGlbUrl && target.sceneGlbUrl && target.assetGlbUrl !== target.sceneGlbUrl);
  const [viewKind, setViewKind] = useState<"asset" | "scene">(target.assetGlbUrl ? "asset" : "scene");

  const activeGlbUrl =
    viewKind === "scene"
      ? target.sceneGlbUrl || target.glbUrl || target.assetGlbUrl
      : target.assetGlbUrl || target.glbUrl || target.sceneGlbUrl;

  const controlsRef = useRef<any>(null);

  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      if (e.key === "Escape") onClose();
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [onClose]);

  const token = getAuthToken();
  const safeOriginalImg =
    target.originalImageUrl && !target.originalImageUrl.toLowerCase().endsWith(".emf") && !target.originalImageUrl.toLowerCase().endsWith(".wdp")
      ? `/${target.originalImageUrl.replace(/^\/+/, "")}${token ? `?access_token=${encodeURIComponent(token)}` : ""}`
      : null;

  return (
    <div
      className="fixed inset-0 z-50 flex flex-col items-center justify-between p-3 sm:p-5 bg-slate-950/35 backdrop-blur-[2px] animate-fadeIn"
      role="dialog"
      aria-modal="true"
      aria-label={`Mô hình 3D trực quan: ${target.title}`}
      onClick={(e) => {
        if (e.target === e.currentTarget) onClose();
      }}
    >
      {/* Top Floating Hologram Header */}
      <div className="w-full max-w-5xl rounded-2xl border border-sky-300/35 bg-slate-950/75 backdrop-blur-md px-4 py-2.5 text-white shadow-xl flex flex-wrap items-center justify-between gap-3">
        <div className="flex items-center gap-2.5 min-w-0">
          <span className="inline-flex items-center gap-1 rounded-full bg-gradient-to-r from-sky-500 to-emerald-500 px-2.5 py-0.5 text-[10px] font-extrabold text-slate-950 shrink-0 shadow">
            <Sparkles className="h-3 w-3" /> 3D NỀN TRONG SUỐT
          </span>
          <div className="min-w-0">
            <h3 className="text-xs sm:text-sm font-extrabold truncate">{target.title}</h3>
            {(target.sourceRef || target.subtitle) && (
              <p className="text-[11px] text-sky-200/90 truncate">{target.sourceRef || target.subtitle}</p>
            )}
          </div>
        </div>

        <div className="flex items-center gap-1.5">
          {hasBoth && (
            <div className="inline-flex rounded-lg border border-white/20 bg-white/10 p-0.5 text-[11px]">
              <button
                type="button"
                onClick={() => setViewKind("asset")}
                className={`rounded-md px-2.5 py-1 font-bold transition ${
                  viewKind === "asset" ? "bg-sky-400 text-slate-950" : "text-slate-200 hover:text-white"
                }`}
              >
                <Wrench className="inline h-3 w-3 mr-1" />Thiết bị / Cấu kiện
              </button>
              <button
                type="button"
                onClick={() => setViewKind("scene")}
                className={`rounded-md px-2.5 py-1 font-bold transition ${
                  viewKind === "scene" ? "bg-emerald-400 text-slate-950" : "text-slate-200 hover:text-white"
                }`}
              >
                <Layers className="inline h-3 w-3 mr-1" />Toàn cảnh Địa tầng
              </button>
            </div>
          )}

          {safeOriginalImg && (
            <button
              type="button"
              onClick={() => setShowOriginalRef((v) => !v)}
              className={`inline-flex items-center gap-1 rounded-lg border px-2.5 py-1 text-[11px] font-bold transition ${
                showOriginalRef
                  ? "bg-amber-400 text-slate-950 border-amber-300"
                  : "bg-white/10 text-white border-white/20 hover:bg-white/20"
              }`}
            >
              <ImageIcon className="h-3.5 w-3.5" /> Ảnh gốc
            </button>
          )}

          <button
            type="button"
            onClick={onClose}
            aria-label="Đóng trình xem 3D trong suốt"
            className="inline-flex items-center gap-1 rounded-lg bg-white/15 px-2.5 py-1 text-xs font-bold text-white hover:bg-rose-500 transition"
          >
            <X className="h-4 w-4" /> Đóng
          </button>
        </div>
      </div>

      {/* Main Floating Transparent-Background 3D Stage */}
      <div className="relative flex-1 w-full max-w-6xl min-h-[340px] flex items-center justify-center">
        <div className="w-full h-full min-h-[360px] max-h-[74vh] cursor-grab active:cursor-grabbing">
          <Canvas
            shadows
            gl={{ alpha: true, antialias: true, powerPreference: "high-performance" }}
            camera={{ position: [8.8, 5.2, 9.8], fov: 40 }}
            style={{ background: "transparent" }}
          >
            {/* Zero solid sky or opaque ground: true transparent stage floating over the textbook! */}
            <hemisphereLight args={["#e0f2fe", "#1e293b", 1.25]} />
            <directionalLight position={[12, 16, 12]} intensity={2.1} color="#ffffff" castShadow />
            <directionalLight position={[-12, 9, -10]} intensity={0.95} color="#38bdf8" />
            <pointLight position={[0, -5, 6]} intensity={0.8} color="#22d3ee" />

            <CameraViewController preset={camPreset} controlsRef={controlsRef} version={camVersion} />
            <HologramOrbitalAura animate={animateFloat} />

            <HologramErrorBoundary fallback={<HologramFallbackBox animate={animateFloat} />}>
              <Suspense fallback={<HologramFallbackBox animate={animateFloat} />}>
                {activeGlbUrl ? (
                  <FloatingGlbModel url={activeGlbUrl} animateFloat={animateFloat} wireframe={wireframe} />
                ) : (
                  <HologramFallbackBox animate={animateFloat} />
                )}
              </Suspense>
            </HologramErrorBoundary>

            <OrbitControls
              ref={controlsRef}
              enableDamping
              dampingFactor={0.08}
              autoRotate={autoRotate}
              autoRotateSpeed={1.6}
              enablePan
            />
          </Canvas>
        </div>

        {/* Optional PiP Reference Image Card (Original textbook figure side-by-side) */}
        {showOriginalRef && safeOriginalImg && (
          <div className="absolute right-3 top-3 z-20 w-56 sm:w-64 rounded-2xl border border-white/25 bg-white/95 p-2.5 shadow-2xl space-y-1.5 text-slate-900">
            <div className="flex items-center justify-between text-[11px] font-bold">
              <span>Hình gốc trong sách</span>
              <button type="button" onClick={() => setShowOriginalRef(false)} className="text-slate-400 hover:text-slate-700">
                <X className="h-3.5 w-3.5" />
              </button>
            </div>
            <img src={safeOriginalImg} alt={target.title} className="w-full max-h-44 object-contain rounded-lg border border-slate-200 bg-white" />
            <div className="text-[10px] text-slate-600 line-clamp-2">{target.title}</div>
          </div>
        )}
      </div>

      {/* Bottom Floating Interaction Dock */}
      <div className="w-full max-w-5xl rounded-2xl border border-sky-300/30 bg-slate-950/80 backdrop-blur-md px-3.5 py-2.5 text-white shadow-xl flex flex-wrap items-center justify-between gap-2 text-[11px]">
        <div className="flex flex-wrap items-center gap-1.5">
          <button
            type="button"
            onClick={() => setAutoRotate((v) => !v)}
            className={`inline-flex items-center gap-1 rounded-lg px-2.5 py-1 font-bold transition ${
              autoRotate ? "bg-sky-500 text-slate-950" : "bg-white/10 text-slate-200 hover:bg-white/20"
            }`}
          >
            {autoRotate ? <Pause className="h-3 w-3" /> : <RotateCw className="h-3 w-3" />}
            {autoRotate ? "Dừng xoay" : "Tự xoay 360°"}
          </button>

          <button
            type="button"
            onClick={() => setAnimateFloat((v) => !v)}
            className={`inline-flex items-center gap-1 rounded-lg px-2.5 py-1 font-bold transition ${
              animateFloat ? "bg-emerald-500 text-slate-950" : "bg-white/10 text-slate-200 hover:bg-white/20"
            }`}
          >
            <Sparkles className="h-3 w-3" /> {animateFloat ? "Hiệu ứng nổi" : "Tĩnh"}
          </button>

          <button
            type="button"
            onClick={() => setWireframe((v) => !v)}
            className={`inline-flex items-center gap-1 rounded-lg px-2.5 py-1 font-bold transition ${
              wireframe ? "bg-amber-400 text-slate-950" : "bg-white/10 text-slate-200 hover:bg-white/20"
            }`}
          >
            <Box className="h-3 w-3" /> Khung lưới
          </button>

          <div className="h-4 w-px bg-white/15 mx-0.5" />

          {[
            ["iso", "Góc 3/4"],
            ["front", "Chính diện"],
            ["top", "Nhìn từ trên"],
            ["side", "Mặt cắt bên"],
          ].map(([id, lbl]) => (
            <button
              key={id}
              type="button"
              onClick={() => {
                setCamPreset(id);
                setCamVersion((v) => v + 1);
              }}
              className={`inline-flex items-center gap-1 rounded-lg px-2 py-1 font-semibold transition ${
                camPreset === id ? "bg-white text-slate-950" : "bg-white/10 text-slate-200 hover:bg-white/20"
              }`}
            >
              <Compass className="h-3 w-3" /> {lbl}
            </button>
          ))}

          <button
            type="button"
            onClick={() => {
              setCamPreset("iso");
              setCamVersion((v) => v + 1);
            }}
            className="inline-flex items-center gap-1 rounded-lg bg-white/10 px-2 py-1 text-slate-200 hover:bg-white/20"
            title="Đặt lại góc nhìn"
          >
            <RotateCcw className="h-3 w-3" />
          </button>
        </div>

        <div className="flex flex-wrap items-center gap-2">
          <span className="hidden md:inline text-slate-300">Kéo chuột xoay 360° • Cuộn để Zoom</span>
          {target.simulationSlug && (
            <Link
              to={`/lab?sim=${target.simulationSlug}`}
              className="inline-flex items-center gap-1 rounded-lg bg-sky-500 px-3 py-1 font-bold text-slate-950 hover:bg-sky-400"
            >
              <Eye className="h-3.5 w-3.5" /> Mô phỏng quy trình đầy đủ <ArrowUpRight className="h-3.5 w-3.5" />
            </Link>
          )}
          {target.assetCode && (
            <Link
              to={`/equipment?asset=${target.assetCode}`}
              className="inline-flex items-center gap-1 rounded-lg border border-amber-300/50 bg-amber-400/20 px-2.5 py-1 font-bold text-amber-200 hover:bg-amber-400/30"
            >
              Chi tiết Thiết bị <ArrowUpRight className="h-3 w-3" />
            </Link>
          )}
        </div>
      </div>
    </div>
  );
};
