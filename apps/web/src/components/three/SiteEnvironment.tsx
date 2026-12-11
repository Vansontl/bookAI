import React, { useEffect, useMemo } from "react";
import * as THREE from "three";
import { Html } from "@react-three/drei";
import { getPbrMaterialProps, type ProceduralMaterialKind } from "./textures";
import type { ViewerPartInfo } from "./types";

let cachedSkyTex: THREE.CanvasTexture | null = null;

function getSkyGradientTexture(): THREE.CanvasTexture | null {
  if (typeof document === "undefined") return null;
  if (cachedSkyTex) return cachedSkyTex;
  const c = document.createElement("canvas");
  c.width = 32;
  c.height = 256;
  const ctx = c.getContext("2d");
  if (!ctx) return null;
  const grad = ctx.createLinearGradient(0, 0, 0, 256);
  grad.addColorStop(0.0, "#1d6fa5");
  grad.addColorStop(0.32, "#4ea3d8");
  grad.addColorStop(0.54, "#a8d5f2");
  grad.addColorStop(0.68, "#e6f2fa");
  grad.addColorStop(0.76, "#dfd8cc");
  grad.addColorStop(1.0, "#9b8e7b");
  ctx.fillStyle = grad;
  ctx.fillRect(0, 0, 32, 256);
  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.needsUpdate = true;
  cachedSkyTex = tex;
  return tex;
}

export const OutdoorSkyAndLighting: React.FC<{ highQuality: boolean }> = ({ highQuality }) => {
  const skyTex = useMemo(() => getSkyGradientTexture(), []);
  const shadowSize = highQuality ? 2048 : 1024;

  return (
    <>
      <color attach="background" args={["#d7eaf8"]} />
      <fogExp2 attach="fog" args={["#d7eaf8", 0.0085]} />

      {/* Sky dome */}
      <mesh scale={[-1, 1, 1]}>
        <sphereGeometry args={[88, 28, 20]} />
        <meshBasicMaterial map={skyTex ?? undefined} color={skyTex ? "#ffffff" : "#cde4f7"} side={THREE.BackSide} depthWrite={false} />
      </mesh>

      {/* Distant surrounding terrain apron */}
      <mesh position={[0, -7.25, 0]} rotation={[-Math.PI / 2, 0, 0]} receiveShadow>
        <circleGeometry args={[75, 48]} />
        <meshStandardMaterial color="#8f9a82" roughness={0.95} metalness={0.02} />
      </mesh>
      <gridHelper args={[36, 36, "#7b8a97", "#a5b2bd"]} position={[0, -7.21, 0]} />

      {/* Natural daylight 3-point illumination */}
      <hemisphereLight args={["#e8f5ff", "#7b6853", 0.82]} />
      <directionalLight
        position={[14, 21, 13]}
        intensity={1.75}
        color="#fff9ed"
        castShadow
        shadow-mapSize={[shadowSize, shadowSize]}
        shadow-bias={-0.00035}
        shadow-camera-near={1}
        shadow-camera-far={55}
        shadow-camera-left={-15}
        shadow-camera-right={15}
        shadow-camera-top={15}
        shadow-camera-bottom={-15}
      />
      <directionalLight position={[-12, 10, -11]} intensity={0.48} color="#bfdbfe" />
      <ambientLight intensity={0.22} />
    </>
  );
};

export interface EngineeringLabelPinProps {
  pos: [number, number, number];
  text: string;
  show: boolean;
  tone?: "default" | "warning" | "telemetry" | "highlight";
}

export const EngineeringLabelPin: React.FC<EngineeringLabelPinProps> = ({
  pos,
  text,
  show,
  tone = "default",
}) => {
  if (!show) return null;
  const toneClass =
    tone === "warning"
      ? "bg-red-950/92 text-red-100 border-red-400/80"
      : tone === "telemetry"
      ? "bg-emerald-950/92 text-emerald-100 border-emerald-400/80"
      : tone === "highlight"
      ? "bg-amber-950/92 text-amber-100 border-amber-400/80"
      : "bg-slate-900/90 text-white border-sky-400/65";

  return (
    <Html position={pos} center distanceFactor={15} zIndexRange={[10, 0]}>
      <div
        className={`pointer-events-none flex items-center gap-1 whitespace-nowrap rounded-md px-2 py-0.5 text-[10px] font-semibold shadow-md border ${toneClass}`}
      >
        <span className="inline-block h-1.5 w-1.5 rounded-full bg-sky-300" />
        <span>{text}</span>
      </div>
    </Html>
  );
};

export const LoadArrow3D: React.FC<{
  from: [number, number, number];
  to: [number, number, number];
  color?: string;
  shaftRadius?: number;
  headLength?: number;
  headRadius?: number;
  opacity?: number;
  clippingPlanes?: THREE.Plane[];
}> = ({
  from,
  to,
  color = "#ef4444",
  shaftRadius = 0.045,
  headLength = 0.24,
  headRadius = 0.12,
  opacity = 0.95,
  clippingPlanes = [],
}) => {
  const { midShaft, headPos, quat, shaftLen } = useMemo(() => {
    const a = new THREE.Vector3(...from);
    const b = new THREE.Vector3(...to);
    const dir = b.clone().sub(a);
    const total = Math.max(0.08, dir.length());
    const unit = dir.clone().normalize();
    const hLen = Math.min(headLength, total * 0.48);
    const sLen = Math.max(0.02, total - hLen);
    const mid = a.clone().addScaledVector(unit, sLen * 0.5);
    const hPos = a.clone().addScaledVector(unit, sLen + hLen * 0.5);
    const q = new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), unit);
    return {
      midShaft: [mid.x, mid.y, mid.z] as [number, number, number],
      headPos: [hPos.x, hPos.y, hPos.z] as [number, number, number],
      quat: q,
      shaftLen: sLen,
    };
  }, [from, to, headLength]);

  return (
    <group>
      <mesh position={midShaft} quaternion={quat}>
        <cylinderGeometry args={[shaftRadius, shaftRadius, shaftLen, 10]} />
        <meshStandardMaterial
          color={color}
          roughness={0.35}
          metalness={0.2}
          transparent={opacity < 1}
          opacity={opacity}
          clippingPlanes={clippingPlanes}
        />
      </mesh>
      <mesh position={headPos} quaternion={quat}>
        <coneGeometry args={[headRadius, headLength, 12]} />
        <meshStandardMaterial
          color={color}
          roughness={0.35}
          metalness={0.2}
          transparent={opacity < 1}
          opacity={opacity}
          clippingPlanes={clippingPlanes}
        />
      </mesh>
    </group>
  );
};

export type CutoutMode =
  | "none"
  | "front_borehole"
  | "front_curtain"
  | "front_wide"
  | "central_pit"
  | "trench_replace";

interface ContouredStratumOptions {
  sizeX: number;
  sizeZ: number;
  nx: number;
  nz: number;
  topFn: (x: number, z: number) => number;
  botFn: (x: number, z: number) => number;
  isCellCut?: (cx: number, cz: number) => boolean;
}

/**
 * Builds a watertight 3D geological stratum mesh between two undulating horizon surfaces yTop(x,z) and yBot(x,z),
 * carving out any cutaway cells cleanly with vertical cross-section walls.
 */
function buildContouredStratumGeometry(opts: ContouredStratumOptions): THREE.BufferGeometry {
  const { sizeX, sizeZ, nx, nz, topFn, botFn, isCellCut } = opts;
  const halfX = sizeX * 0.5;
  const halfZ = sizeZ * 0.5;
  const dx = sizeX / nx;
  const dz = sizeZ / nz;

  const active: boolean[][] = [];
  for (let ix = 0; ix < nx; ix++) {
    active[ix] = [];
    const cx = -halfX + (ix + 0.5) * dx;
    for (let iz = 0; iz < nz; iz++) {
      const cz = -halfZ + (iz + 0.5) * dz;
      active[ix][iz] = !(isCellCut ? isCellCut(cx, cz) : false);
    }
  }

  const positions: number[] = [];
  const uvs: number[] = [];

  const pushQuad = (
    p0: [number, number, number],
    p1: [number, number, number],
    p2: [number, number, number],
    p3: [number, number, number],
    uv0: [number, number],
    uv1: [number, number],
    uv2: [number, number],
    uv3: [number, number]
  ) => {
    positions.push(...p0, ...p1, ...p2, ...p0, ...p2, ...p3);
    uvs.push(...uv0, ...uv1, ...uv2, ...uv0, ...uv2, ...uv3);
  };

  const uvScale = 0.22;

  for (let ix = 0; ix < nx; ix++) {
    const x0 = -halfX + ix * dx;
    const x1 = x0 + dx;
    for (let iz = 0; iz < nz; iz++) {
      if (!active[ix][iz]) continue;
      const z0 = -halfZ + iz * dz;
      const z1 = z0 + dz;

      const t00 = topFn(x0, z0);
      const t10 = topFn(x1, z0);
      const t11 = topFn(x1, z1);
      const t01 = topFn(x0, z1);

      const b00 = botFn(x0, z0);
      const b10 = botFn(x1, z0);
      const b11 = botFn(x1, z1);
      const b01 = botFn(x0, z1);

      // Top face (+Y normal: counter-clockwise looking from +Y)
      pushQuad(
        [x0, t00, z1],
        [x1, t10, z1],
        [x1, t11, z0],
        [x0, t01, z0],
        // Wait: t00 is (x0,z0), t01 is (x0,z1)! Let's match exact corners:
        [x0 * uvScale, z1 * uvScale],
        [x1 * uvScale, z1 * uvScale],
        [x1 * uvScale, z0 * uvScale],
        [x0 * uvScale, z0 * uvScale]
      );
      // Correct the top vertices stored in last 18 floats so y matches exact (x,z)
      const baseTop = positions.length - 18;
      positions[baseTop + 1] = t01;
      positions[baseTop + 4] = t11;
      positions[baseTop + 7] = t10;
      positions[baseTop + 10] = t01;
      positions[baseTop + 13] = t10;
      positions[baseTop + 16] = t00;

      // Bottom face (-Y normal)
      pushQuad(
        [x0, b00, z0],
        [x1, b10, z0],
        [x1, b11, z1],
        [x0, b01, z1],
        [x0 * uvScale, z0 * uvScale],
        [x1 * uvScale, z0 * uvScale],
        [x1 * uvScale, z1 * uvScale],
        [x0 * uvScale, z1 * uvScale]
      );

      // -X wall
      if (ix === 0 || !active[ix - 1][iz]) {
        pushQuad(
          [x0, b00, z0],
          [x0, b01, z1],
          [x0, t01, z1],
          [x0, t00, z0],
          [z0 * uvScale, b00 * uvScale],
          [z1 * uvScale, b01 * uvScale],
          [z1 * uvScale, t01 * uvScale],
          [z0 * uvScale, t00 * uvScale]
        );
      }
      // +X wall
      if (ix === nx - 1 || !active[ix + 1][iz]) {
        pushQuad(
          [x1, b11, z1],
          [x1, b10, z0],
          [x1, t10, z0],
          [x1, t11, z1],
          [z1 * uvScale, b11 * uvScale],
          [z0 * uvScale, b10 * uvScale],
          [z0 * uvScale, t10 * uvScale],
          [z1 * uvScale, t11 * uvScale]
        );
      }
      // -Z wall
      if (iz === 0 || !active[ix][iz - 1]) {
        pushQuad(
          [x1, b10, z0],
          [x0, b00, z0],
          [x0, t00, z0],
          [x1, t10, z0],
          [x1 * uvScale, b10 * uvScale],
          [x0 * uvScale, b00 * uvScale],
          [x0 * uvScale, t00 * uvScale],
          [x1 * uvScale, t10 * uvScale]
        );
      }
      // +Z wall (front cutaway / front elevation)
      if (iz === nz - 1 || !active[ix][iz + 1]) {
        pushQuad(
          [x0, b01, z1],
          [x1, b11, z1],
          [x1, t11, z1],
          [x0, t01, z1],
          [x0 * uvScale, b01 * uvScale],
          [x1 * uvScale, b11 * uvScale],
          [x1 * uvScale, t11 * uvScale],
          [x0 * uvScale, t01 * uvScale]
        );
      }
    }
  }

  const geom = new THREE.BufferGeometry();
  geom.setAttribute("position", new THREE.Float32BufferAttribute(positions, 3));
  geom.setAttribute("uv", new THREE.Float32BufferAttribute(uvs, 2));
  geom.computeVertexNormals();
  return geom;
}

export interface GeologicalBlockProps {
  cutoutMode?: CutoutMode;
  pitDepth?: number; // positive excavation depth in meters for central_pit (e.g. 0.5 .. 3.8)
  settlementCenterDepression?: number; // optional consolidation settlement bowl (meters)
  alluvialGravelLayer?: boolean; // true for Ch3 dam foundation (coarse cobbles/gravel over fractured rock)
  groundwaterY?: number;
  pitDrawdownY?: number; // optional lowered water table inside pit
  showSoil: boolean;
  showLabels: boolean;
  highQuality: boolean;
  clippingPlanes: THREE.Plane[];
  onSelectPart: (part: ViewerPartInfo) => void;
  soilSpecsOverride?: Partial<Record<1 | 2 | 3 | 4, { name?: string; role?: string; specs?: string }>>;
}

export const GeologicalBlock: React.FC<GeologicalBlockProps> = ({
  cutoutMode = "front_wide",
  pitDepth = 2.4,
  settlementCenterDepression = 0,
  alluvialGravelLayer = false,
  groundwaterY = -1.15,
  pitDrawdownY,
  showSoil,
  showLabels,
  highQuality,
  clippingPlanes,
  onSelectPart,
  soilSpecsOverride,
}) => {
  const sizeX = 14.4;
  const sizeZ = 10.4;
  const nx = highQuality ? 36 : 24;
  const nz = highQuality ? 26 : 18;

  const geometries = useMemo(() => {
    const settleBowl = (x: number, z: number) => {
      if (settlementCenterDepression <= 0.001) return 0;
      const r2 = (x * x) / 18 + (z * z) / 11;
      return -settlementCenterDepression * Math.exp(-r2);
    };

    const h0 = (x: number, z: number) => 0 + settleBowl(x, z);
    const h1 = (x: number, z: number) =>
      -1.15 + 0.14 * Math.sin(x * 0.48 + 0.4) + 0.09 * Math.cos(z * 0.55) + settleBowl(x, z) * 0.85;
    const h2 = (x: number, z: number) =>
      -3.55 + 0.24 * Math.sin(x * 0.36 - 0.7) + 0.16 * Math.cos(z * 0.45 + 0.3) + settleBowl(x, z) * 0.3;
    const h3 = (x: number, z: number) =>
      -5.35 + 0.26 * Math.cos(x * 0.32 + 0.5) + 0.15 * Math.sin(z * 0.5 - 0.4) - x * 0.025;
    const h4 = () => -7.2;

    const makeCutPredicate = (layerIdx: 1 | 2 | 3 | 4) => (cx: number, cz: number): boolean => {
      if (cutoutMode === "front_borehole") {
        // Semi-cylindrical/stepped front viewing window exposing the borehole from y=0 to bedrock
        if (layerIdx <= 3 && cz > 0.05 && Math.abs(cx) < 1.55) return true;
        if (layerIdx === 4 && cz > 0.05 && Math.abs(cx) < 1.15) return true;
        return false;
      }
      if (cutoutMode === "front_curtain") {
        // Exposes front half under dam heel & seepage zone
        if (layerIdx <= 3 && cz > 0.45 && cx > -5.4 && cx < 2.8) return true;
        if (layerIdx === 4 && cz > 1.25 && cx > -4.2 && cx < 2.2) return true;
        return false;
      }
      if (cutoutMode === "front_wide") {
        // Clean front geological bench exposing underground piles/drains/columns on the +Z half
        if (layerIdx <= 3 && cz > 1.35 && Math.abs(cx) < 5.4) return true;
        return false;
      }
      if (cutoutMode === "trench_replace") {
        if (layerIdx <= 2 && Math.abs(cx - 0.8) < 1.9 && Math.abs(cz) < 2.6) return true;
        if (layerIdx <= 3 && cz > 1.65 && Math.abs(cx) < 5.4) return true;
        return false;
      }
      if (cutoutMode === "central_pit") {
        const inPit = Math.abs(cx) < 2.75 && Math.abs(cz) < 2.65;
        if (!inPit) return false;
        // Cut layers that are above -pitDepth
        if (layerIdx === 1 && pitDepth > 0.25) return true;
        if (layerIdx === 2 && pitDepth > 1.2) return true;
        if (layerIdx === 3 && pitDepth > 3.55) return true;
        return false;
      }
      return false;
    };

    const g1 = buildContouredStratumGeometry({
      sizeX,
      sizeZ,
      nx,
      nz,
      topFn: h0,
      botFn: h1,
      isCellCut: makeCutPredicate(1),
    });
    const g2 = buildContouredStratumGeometry({
      sizeX,
      sizeZ,
      nx,
      nz,
      topFn: h1,
      botFn: h2,
      isCellCut: makeCutPredicate(2),
    });
    const g3 = buildContouredStratumGeometry({
      sizeX,
      sizeZ,
      nx,
      nz,
      topFn: h2,
      botFn: h3,
      isCellCut: makeCutPredicate(3),
    });
    const g4 = buildContouredStratumGeometry({
      sizeX,
      sizeZ,
      nx,
      nz,
      topFn: h3,
      botFn: h4,
      isCellCut: makeCutPredicate(4),
    });

    return { g1, g2, g3, g4 };
  }, [sizeX, sizeZ, nx, nz, cutoutMode, pitDepth, settlementCenterDepression]);

  useEffect(() => {
    return () => {
      geometries.g1.dispose();
      geometries.g2.dispose();
      geometries.g3.dispose();
      geometries.g4.dispose();
    };
  }, [geometries]);

  if (!showSoil) return null;

  const layer3Kind: ProceduralMaterialKind = alluvialGravelLayer ? "coarseGravel" : "siltySand";

  const info1 = {
    name: soilSpecsOverride?.[1]?.name ?? "Lớp 1: Đất lấp đầm chặt / Tầng đất mặt",
    role: soilSpecsOverride?.[1]?.role ?? "Mặt bằng thi công trên mặt đất tự nhiên (0.0 đến -1.2 m)",
    specs: soilSpecsOverride?.[1]?.specs ?? "γ = 18.2 kN/m³, c = 12 kPa, φ = 22°, SPT N = 6–9",
  };
  const info2 = {
    name: soilSpecsOverride?.[2]?.name ?? "Lớp 2: Bùn sét hữu cơ yếu bão hòa nước",
    role: soilSpecsOverride?.[2]?.role ?? "Tầng đất yếu tính nén lún lớn, sức chịu tải thấp (-1.2 đến -3.6 m)",
    specs: soilSpecsOverride?.[2]?.specs ?? "γ = 15.6 kN/m³, e₀ = 1.35–1.85, cu = 14–22 kPa, SPT N = 1–3",
  };
  const info3 = {
    name:
      soilSpecsOverride?.[3]?.name ??
      (alluvialGravelLayer
        ? "Lớp 3: Tầng cuội sỏi cát bồi tích thấm nước mạnh"
        : "Lớp 3: Cát pha / Sét pha trạng thái dẻo mềm đến chặt vừa"),
    role:
      soilSpecsOverride?.[3]?.role ??
      (alluvialGravelLayer
        ? "Tầng thấm mạnh dưới đáy đập cần xử lý màn chống thấm (-3.6 đến -5.4 m)"
        : "Tầng đất trung gian truyền ma sát bên thân cọc (-3.6 đến -5.4 m)"),
    specs:
      soilSpecsOverride?.[3]?.specs ??
      (alluvialGravelLayer
        ? "Hệ số thấm k = 2×10⁻² cm/s, độ rỗng lớn, dễ xói ngầm"
        : "γ = 19.1 kN/m³, φ = 26°, c = 15 kPa, SPT N = 14–22"),
  };
  const info4 = {
    name: soilSpecsOverride?.[4]?.name ?? "Lớp 4: Tầng cuội sỏi chặt / Đá gốc phong hóa nhẹ",
    role: soilSpecsOverride?.[4]?.role ?? "Tầng chịu lực tốt đặt mũi cọc hoặc ngàm chân màn chống thấm (< -5.4 m)",
    specs: soilSpecsOverride?.[4]?.specs ?? "γ = 21.8 kN/m³, qu > 450 kPa, RQD = 65–80%, SPT N > 40",
  };

  return (
    <group>
      {/* Layer 1: Topsoil / working fill */}
      <mesh
        geometry={geometries.g1}
        receiveShadow
        castShadow
        onClick={(e) => {
          e.stopPropagation();
          onSelectPart({ id: "stratum_1", category: "Địa tầng", ...info1 });
        }}
      >
        <meshStandardMaterial
          {...getPbrMaterialProps("topsoil", clippingPlanes, { repeat: [3, 3], highQuality })}
        />
      </mesh>

      {/* Layer 2: Soft organic dark mud / clay */}
      <mesh
        geometry={geometries.g2}
        receiveShadow
        castShadow
        onClick={(e) => {
          e.stopPropagation();
          onSelectPart({ id: "stratum_2", category: "Địa tầng", ...info2 });
        }}
      >
        <meshStandardMaterial
          {...getPbrMaterialProps("softMud", clippingPlanes, { repeat: [3, 2], highQuality })}
        />
      </mesh>

      {/* Layer 3: Silty sand or alluvial cobble-gravel */}
      <mesh
        geometry={geometries.g3}
        receiveShadow
        castShadow
        onClick={(e) => {
          e.stopPropagation();
          onSelectPart({ id: "stratum_3", category: "Địa tầng", ...info3 });
        }}
      >
        <meshStandardMaterial
          {...getPbrMaterialProps(layer3Kind, clippingPlanes, { repeat: [3, 2], highQuality })}
        />
      </mesh>

      {/* Layer 4: Bedrock / bearing stratum */}
      <mesh
        geometry={geometries.g4}
        receiveShadow
        castShadow
        onClick={(e) => {
          e.stopPropagation();
          onSelectPart({ id: "stratum_4", category: "Địa tầng", ...info4 });
        }}
      >
        <meshStandardMaterial
          {...getPbrMaterialProps("bedrock", clippingPlanes, { repeat: [3, 2], highQuality })}
        />
      </mesh>

      {/* Central pit dynamic soil floor when partially excavated */}
      {cutoutMode === "central_pit" && (
        <mesh
          position={[0, (-pitDepth - 5.35) * 0.5, 0]}
          receiveShadow
          onClick={(e) => {
            e.stopPropagation();
            onSelectPart({
              id: "pit_subgrade",
              category: "Địa tầng",
              name: `Đáy hố đào hiện tại (Cao trình -${pitDepth.toFixed(1)} m)`,
              role: "Mặt đất đáy hố móng theo phân đợt đào",
              specs: "Cần kiểm soát ổn định bục đáy, đẩy trồi và hạ mực nước ngầm",
            });
          }}
        >
          <boxGeometry args={[5.52, Math.max(0.25, 5.35 - pitDepth), 5.32]} />
          <meshStandardMaterial
            {...getPbrMaterialProps(pitDepth > 2.2 ? "siltySand" : "softMud", clippingPlanes, {
              repeat: [2, 2],
              highQuality,
            })}
          />
        </mesh>
      )}

      {/* Groundwater Phreatic Plane & Perimeter Marker */}
      {cutoutMode === "central_pit" && pitDrawdownY !== undefined ? (
        <group>
          {/* Outer high groundwater table */}
          {[
            [-5.0, 0, 4.4, 10.42],
            [5.0, 0, 4.4, 10.42],
            [0, -3.95, 5.6, 2.52],
            [0, 3.95, 5.6, 2.52],
          ].map(([px, pz, sx, sz], i) => (
            <mesh key={i} position={[px, groundwaterY, pz]} rotation={[-Math.PI / 2, 0, 0]}>
              <planeGeometry args={[sx, sz]} />
              <meshStandardMaterial
                {...getPbrMaterialProps("waterSurface", clippingPlanes, {
                  opacity: 0.34,
                  repeat: [2, 2],
                  highQuality,
                })}
              />
            </mesh>
          ))}
          {/* Lowered water level inside pit */}
          <mesh position={[0, pitDrawdownY, 0]} rotation={[-Math.PI / 2, 0, 0]}>
            <planeGeometry args={[5.4, 5.2]} />
            <meshStandardMaterial
              {...getPbrMaterialProps("waterSurface", clippingPlanes, {
                opacity: 0.28,
                repeat: [2, 2],
                highQuality,
              })}
            />
          </mesh>
        </group>
      ) : (
        <mesh
          position={[0, groundwaterY, 0]}
          rotation={[-Math.PI / 2, 0, 0]}
          onClick={(e) => {
            e.stopPropagation();
            onSelectPart({
              id: "groundwater",
              category: "Địa tầng",
              name: `Mặt nước ngầm tự nhiên (${groundwaterY.toFixed(2)} m)`,
              role: " Tạo áp lực nước lỗ rỗng u = γw·hw lên đất nền và kết cấu chắn",
              specs: "γw = 9.81 kN/m³; ảnh hưởng trực tiếp đến ứng suất hữu hiệu σ' = σ - u",
            });
          }}
        >
          <planeGeometry args={[sizeX + 0.06, sizeZ + 0.06]} />
          <meshStandardMaterial
            {...getPbrMaterialProps("waterSurface", clippingPlanes, {
              opacity: 0.3,
              repeat: [4, 3],
              highQuality,
            })}
          />
        </mesh>
      )}

      {/* Crisp cyan phreatic line along front face */}
      <mesh position={[0, groundwaterY, sizeZ * 0.5 + 0.02]}>
        <boxGeometry args={[sizeX + 0.04, 0.045, 0.03]} />
        <meshStandardMaterial color="#0ea5e9" emissive="#0284c7" emissiveIntensity={0.35} clippingPlanes={clippingPlanes} />
      </mesh>

      <EngineeringLabelPin
        pos={[-6.1, groundwaterY + 0.25, sizeZ * 0.5]}
        text={`▽ MNN (${groundwaterY.toFixed(1)}m)`}
        show={showLabels}
      />
    </group>
  );
};

export interface SiteSurfacePropsConfig {
  variant?: "standard" | "dam" | "urban" | "compact_showcase";
  showCabin?: boolean;
  showStockpile?: boolean;
  showTripod?: boolean;
  tripodPos?: [number, number, number];
  highQuality: boolean;
  clippingPlanes: THREE.Plane[];
  onSelectPart: (part: ViewerPartInfo) => void;
}

export const SafetyBarrierSegment: React.FC<{
  position: [number, number, number];
  rotationY?: number;
  length?: number;
  clippingPlanes: THREE.Plane[];
}> = ({ position, rotationY = 0, length = 2.2, clippingPlanes }) => {
  const stripeCount = 5;
  const segLen = length / stripeCount;
  return (
    <group position={position} rotation={[0, rotationY, 0]}>
      {/* Posts */}
      {[-length * 0.46, length * 0.46].map((x, idx) => (
        <mesh key={idx} position={[x, 0.45, 0]} castShadow>
          <cylinderGeometry args={[0.035, 0.035, 0.9, 8]} />
          <meshStandardMaterial color="#f59e0b" roughness={0.4} metalness={0.5} clippingPlanes={clippingPlanes} />
        </mesh>
      ))}
      {/* Top & mid red-white striped rails */}
      {[0.78, 0.46].map((ry, rIdx) => (
        <group key={rIdx} position={[0, ry, 0]}>
          {Array.from({ length: stripeCount }).map((_, sIdx) => (
            <mesh
              key={sIdx}
              position={[-length * 0.5 + (sIdx + 0.5) * segLen, 0, 0]}
              castShadow
            >
              <boxGeometry args={[segLen * 0.98, 0.075, 0.035]} />
              <meshStandardMaterial
                color={sIdx % 2 === 0 ? "#dc2626" : "#f8fafc"}
                roughness={0.45}
                clippingPlanes={clippingPlanes}
              />
            </mesh>
          ))}
        </group>
      ))}
    </group>
  );
};

export const SurveyTripod: React.FC<{
  position: [number, number, number];
  clippingPlanes: THREE.Plane[];
  onSelectPart: (part: ViewerPartInfo) => void;
}> = ({ position, clippingPlanes, onSelectPart }) => (
  <group
    position={position}
    onClick={(e) => {
      e.stopPropagation();
      onSelectPart({
        id: "survey_tripod",
        category: "Quan trắc",
        name: "Máy toàn đạc điện tử & Thủy chuẩn quang học",
        role: "Định vị tim mốc cọc, kiểm tra độ thẳng đứng tháp khoan và quan trắc lún",
        specs: "Sai số định vị tim cọc ≤ ±10–20 mm, độ chính xác góc ±2″",
      });
    }}
  >
    {[0, (Math.PI * 2) / 3, (Math.PI * 4) / 3].map((ang, i) => (
      <group key={i} rotation={[0, ang, 0]}>
        <mesh position={[0.16, 0.52, 0]} rotation={[0, 0, 0.24]} castShadow>
          <cylinderGeometry args={[0.016, 0.02, 1.08, 6]} />
          <meshStandardMaterial color="#eab308" roughness={0.4} metalness={0.3} clippingPlanes={clippingPlanes} />
        </mesh>
      </group>
    ))}
    {/* Tribrach + optical total station head */}
    <mesh position={[0, 1.04, 0]} castShadow>
      <cylinderGeometry args={[0.09, 0.1, 0.05, 12]} />
      <meshStandardMaterial color="#334155" metalness={0.6} roughness={0.35} clippingPlanes={clippingPlanes} />
    </mesh>
    <mesh position={[0, 1.16, 0]} castShadow>
      <boxGeometry args={[0.14, 0.19, 0.13]} />
      <meshStandardMaterial color="#f59e0b" roughness={0.35} clippingPlanes={clippingPlanes} />
    </mesh>
    <mesh position={[0, 1.18, 0.07]} rotation={[Math.PI / 2, 0, 0]}>
      <cylinderGeometry args={[0.032, 0.032, 0.12, 12]} />
      <meshStandardMaterial color="#0f172a" metalness={0.8} roughness={0.2} clippingPlanes={clippingPlanes} />
    </mesh>
  </group>
);

export const SiteSurfaceContext: React.FC<SiteSurfacePropsConfig> = ({
  variant = "standard",
  showCabin = true,
  showStockpile = true,
  showTripod = true,
  tripodPos = [4.9, 0.02, -1.6],
  highQuality,
  clippingPlanes,
  onSelectPart,
}) => {
  if (variant === "dam") {
    return (
      <group>
        {/* Valley grass abutment benches on back side */}
        <mesh position={[0, 0.02, -4.4]} rotation={[-Math.PI / 2, 0, 0]} receiveShadow>
          <planeGeometry args={[14.2, 1.9]} />
          <meshStandardMaterial {...getPbrMaterialProps("grassPad", clippingPlanes, { repeat: [6, 1], highQuality })} />
        </mesh>
        {showTripod && <SurveyTripod position={[2.6, 0.02, -3.5]} clippingPlanes={clippingPlanes} onSelectPart={onSelectPart} />}
      </group>
    );
  }

  return (
    <group>
      {/* Grass border along outer edges */}
      <mesh position={[0, 0.012, -4.55]} rotation={[-Math.PI / 2, 0, 0]} receiveShadow>
        <planeGeometry args={[14.3, 1.65]} />
        <meshStandardMaterial {...getPbrMaterialProps("grassPad", clippingPlanes, { repeat: [7, 1], highQuality })} />
      </mesh>

      {/* Compacted crushed-stone construction haul road along rear */}
      {variant !== "urban" && (
        <mesh position={[0, 0.02, -3.35]} rotation={[-Math.PI / 2, 0, 0]} receiveShadow>
          <planeGeometry args={[13.8, 1.55]} />
          <meshStandardMaterial
            {...getPbrMaterialProps("compactedGravelPad", clippingPlanes, { repeat: [7, 1.4], highQuality })}
          />
        </mesh>
      )}

      {/* Site engineering office container */}
      {showCabin && variant !== "urban" && (
        <group
          position={[-5.3, 0.02, -3.9]}
          onClick={(e) => {
            e.stopPropagation();
            onSelectPart({
              id: "site_office",
              category: "Thiết bị",
              name: "Nhà điều hành Ban chỉ huy & Phòng QC hiện trường",
              role: "Lưu trữ hồ sơ thiết kế, nhật ký khoan/ép cọc và thiết bị thí nghiệm hiện trường",
              specs: "Container kỹ thuật tiêu chuẩn 20ft, trang bị tủ mẫu & thiết bị đo dung dịch",
            });
          }}
        >
          <mesh position={[0, 0.72, 0]} castShadow receiveShadow>
            <boxGeometry args={[2.7, 1.4, 1.35]} />
            <meshStandardMaterial
              {...getPbrMaterialProps("tluBlueSteel", clippingPlanes, { repeat: [2, 1], highQuality })}
            />
          </mesh>
          {/* Roof trim */}
          <mesh position={[0, 1.44, 0]} castShadow>
            <boxGeometry args={[2.78, 0.07, 1.42]} />
            <meshStandardMaterial color="#f8fafc" roughness={0.5} clippingPlanes={clippingPlanes} />
          </mesh>
          {/* Windows & door */}
          {[-0.65, 0.25].map((wx, i) => (
            <mesh key={i} position={[wx, 0.82, 0.685]}>
              <boxGeometry args={[0.52, 0.46, 0.02]} />
              <meshStandardMaterial color="#bae6fd" metalness={0.65} roughness={0.18} clippingPlanes={clippingPlanes} />
            </mesh>
          ))}
          <mesh position={[1.02, 0.62, 0.685]}>
            <boxGeometry args={[0.44, 1.1, 0.02]} />
            <meshStandardMaterial color="#e2e8f0" roughness={0.5} clippingPlanes={clippingPlanes} />
          </mesh>
          {/* AC unit */}
          <mesh position={[1.42, 0.98, 0]} castShadow>
            <boxGeometry args={[0.16, 0.34, 0.46]} />
            <meshStandardMaterial color="#cbd5e1" roughness={0.5} clippingPlanes={clippingPlanes} />
          </mesh>
        </group>
      )}

      {/* Stacked steel pipes & rebar bundle stockpile on timber sleepers */}
      {showStockpile && variant !== "urban" && (
        <group
          position={[5.35, 0.02, -3.75]}
          onClick={(e) => {
            e.stopPropagation();
            onSelectPart({
              id: "material_stockpile",
              category: "Kết cấu",
              name: "Bãi tập kết ống thép / cốt thép trên đà kê gỗ",
              role: "Bảo quản vật tư cách mặt đất ≥ 20 cm chống ẩm bẩn và biến dạng",
              specs: "Ống vách, ống Tremie và thép chủ được nghiệm thu chứng chỉ xuất xưởng trước thi công",
            });
          }}
        >
          {/* Timber sleepers */}
          {[-0.65, 0.65].map((tx, i) => (
            <mesh key={i} position={[tx, 0.06, 0]} castShadow>
              <boxGeometry args={[0.14, 0.12, 1.15]} />
              <meshStandardMaterial color="#78553a" roughness={0.85} clippingPlanes={clippingPlanes} />
            </mesh>
          ))}
          {/* Stacked pipes */}
          {[-0.32, 0, 0.32].map((pz, i) => (
            <mesh key={i} position={[0, 0.24, pz]} rotation={[0, 0, Math.PI / 2]} castShadow>
              <cylinderGeometry args={[0.13, 0.13, 1.9, 14]} />
              <meshStandardMaterial
                {...getPbrMaterialProps("rebarDarkSteel", clippingPlanes, { repeat: [2, 1], highQuality })}
              />
            </mesh>
          ))}
          {[-0.16, 0.16].map((pz, i) => (
            <mesh key={`top_${i}`} position={[0, 0.46, pz]} rotation={[0, 0, Math.PI / 2]} castShadow>
              <cylinderGeometry args={[0.13, 0.13, 1.9, 14]} />
              <meshStandardMaterial
                {...getPbrMaterialProps("tluBlueSteel", clippingPlanes, { repeat: [2, 1], highQuality })}
              />
            </mesh>
          ))}
        </group>
      )}

      {/* Safety barriers along rear road edge */}
      {variant !== "urban" && (
        <>
          <SafetyBarrierSegment position={[-2.2, 0.02, -2.55]} length={2.1} clippingPlanes={clippingPlanes} />
          <SafetyBarrierSegment position={[2.5, 0.02, -2.55]} length={2.1} clippingPlanes={clippingPlanes} />
        </>
      )}

      {showTripod && <SurveyTripod position={tripodPos} clippingPlanes={clippingPlanes} onSelectPart={onSelectPart} />}
    </group>
  );
};
