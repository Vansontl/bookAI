import React, { useEffect, useMemo, useRef } from "react";
import * as THREE from "three";
import { useFrame } from "@react-three/fiber";
import { getPbrMaterialProps } from "./textures";
import type { ViewerPartInfo } from "./types";

export interface CommonEquipProps {
  position?: [number, number, number];
  rotationY?: number;
  scale?: number;
  isPlaying?: boolean;
  speed?: number;
  highQuality?: boolean;
  clippingPlanes: THREE.Plane[];
  onSelectPart: (part: ViewerPartInfo) => void;
}

/**
 * Reusable realistic tracked crawler undercarriage with sprockets, idlers, track shoes & slewing ring.
 */
export const CrawlerUndercarriage: React.FC<{
  width?: number;
  length?: number;
  trackWidth?: number;
  trackHeight?: number;
  clippingPlanes: THREE.Plane[];
}> = ({ width = 2.1, length = 2.9, trackWidth = 0.44, trackHeight = 0.48, clippingPlanes }) => {
  const halfSpan = (width - trackWidth) * 0.5;
  const halfLen = length * 0.5 - trackHeight * 0.5;
  const r = trackHeight * 0.5;

  return (
    <group>
      {[-halfSpan, halfSpan].map((tx, idx) => (
        <group key={idx} position={[tx, r, 0]}>
          {/* Center track beam & belt */}
          <mesh castShadow receiveShadow>
            <boxGeometry args={[trackWidth, trackHeight, halfLen * 2]} />
            <meshStandardMaterial color="#272b30" roughness={0.78} metalness={0.35} clippingPlanes={clippingPlanes} />
          </mesh>
          {/* Inner steel track frame */}
          <mesh>
            <boxGeometry args={[trackWidth * 0.72, trackHeight * 0.58, halfLen * 1.9]} />
            <meshStandardMaterial color="#3f4650" roughness={0.55} metalness={0.55} clippingPlanes={clippingPlanes} />
          </mesh>
          {/* Front idler & rear drive sprocket */}
          {[-halfLen, halfLen].map((tz, sIdx) => (
            <group key={sIdx} position={[0, 0, tz]}>
              <mesh rotation={[0, 0, Math.PI / 2]} castShadow>
                <cylinderGeometry args={[r, r, trackWidth, 16]} />
                <meshStandardMaterial color="#23272c" roughness={0.75} metalness={0.4} clippingPlanes={clippingPlanes} />
              </mesh>
              <mesh rotation={[0, 0, Math.PI / 2]}>
                <cylinderGeometry args={[r * 0.55, r * 0.55, trackWidth * 1.04, 12]} />
                <meshStandardMaterial color="#d97706" roughness={0.45} metalness={0.5} clippingPlanes={clippingPlanes} />
              </mesh>
            </group>
          ))}
          {/* Grouser track cleats on top */}
          {[-0.85, -0.42, 0, 0.42, 0.85].map((f, gIdx) => (
            <mesh key={gIdx} position={[0, r + 0.015, f * halfLen]}>
              <boxGeometry args={[trackWidth * 0.96, 0.03, 0.07]} />
              <meshStandardMaterial color="#181b1f" roughness={0.85} metalness={0.3} clippingPlanes={clippingPlanes} />
            </mesh>
          ))}
        </group>
      ))}
      {/* Carbody crossbeam & slewing bearing ring */}
      <mesh position={[0, r * 1.05, 0]} castShadow>
        <boxGeometry args={[width - trackWidth * 1.2, trackHeight * 0.55, length * 0.52]} />
        <meshStandardMaterial color="#334155" roughness={0.55} metalness={0.5} clippingPlanes={clippingPlanes} />
      </mesh>
      <mesh position={[0, trackHeight + 0.05, 0]} castShadow>
        <cylinderGeometry args={[0.58, 0.62, 0.14, 20]} />
        <meshStandardMaterial color="#1e293b" roughness={0.45} metalness={0.65} clippingPlanes={clippingPlanes} />
      </mesh>
    </group>
  );
};

/**
 * 4-chord 3D steel lattice truss boom / mast with horizontal & diagonal bracing.
 */
export const LatticeTrussSection: React.FC<{
  width?: number;
  depth?: number;
  length: number;
  bays?: number;
  color?: string;
  chordRadius?: number;
  clippingPlanes: THREE.Plane[];
}> = ({ width = 0.52, depth = 0.52, length, bays = 7, color = "#e59a0c", chordRadius = 0.032, clippingPlanes }) => {
  const hx = width * 0.5;
  const hz = depth * 0.5;
  const bayH = length / bays;
  const diagLenXZ = Math.sqrt(width * width + bayH * bayH);
  const diagAngXZ = Math.atan2(width, bayH);

  return (
    <group>
      {/* 4 corner main chords */}
      {[
        [-hx, -hz],
        [hx, -hz],
        [-hx, hz],
        [hx, hz],
      ].map(([cx, cz], idx) => (
        <mesh key={idx} position={[cx, length * 0.5, cz]} castShadow>
          <cylinderGeometry args={[chordRadius, chordRadius, length, 8]} />
          <meshStandardMaterial color={color} roughness={0.38} metalness={0.5} clippingPlanes={clippingPlanes} />
        </mesh>
      ))}

      {/* Horizontal ties & diagonal X-lacing per bay */}
      {Array.from({ length: bays }).map((_, b) => {
        const y0 = b * bayH;
        const ym = y0 + bayH * 0.5;
        const sign = b % 2 === 0 ? 1 : -1;
        return (
          <group key={b}>
            {/* Front & back horizontal struts */}
            {[-hz, hz].map((cz, sIdx) => (
              <group key={sIdx}>
                <mesh position={[0, y0 + bayH, cz]} rotation={[0, 0, Math.PI / 2]}>
                  <cylinderGeometry args={[chordRadius * 0.55, chordRadius * 0.55, width, 6]} />
                  <meshStandardMaterial color={color} roughness={0.42} metalness={0.5} clippingPlanes={clippingPlanes} />
                </mesh>
                <mesh position={[0, ym, cz]} rotation={[0, 0, sign * diagAngXZ]}>
                  <cylinderGeometry args={[chordRadius * 0.5, chordRadius * 0.5, diagLenXZ, 6]} />
                  <meshStandardMaterial color={color} roughness={0.42} metalness={0.5} clippingPlanes={clippingPlanes} />
                </mesh>
              </group>
            ))}
            {/* Left & right side diagonals */}
            {[-hx, hx].map((cx, sIdx) => (
              <mesh key={`sd_${sIdx}`} position={[cx, ym, 0]} rotation={[-sign * diagAngXZ, 0, 0]}>
                <cylinderGeometry args={[chordRadius * 0.5, chordRadius * 0.5, diagLenXZ, 6]} />
                <meshStandardMaterial color={color} roughness={0.42} metalness={0.5} clippingPlanes={clippingPlanes} />
              </mesh>
            ))}
          </group>
        );
      })}
    </group>
  );
};

/**
 * Detailed Upper Slewing Cab & Engine House for Heavy Rigs/Cranes.
 */
const RigUpperHouse: React.FC<{
  bodyKind?: "machineryYellow" | "tluBlueSteel";
  highQuality?: boolean;
  clippingPlanes: THREE.Plane[];
}> = ({ bodyKind = "machineryYellow", highQuality = true, clippingPlanes }) => (
  <group position={[0, 0.56, 0]}>
    {/* Turntable deck */}
    <mesh position={[0, 0.08, -0.1]} castShadow>
      <boxGeometry args={[2.0, 0.16, 2.55]} />
      <meshStandardMaterial color="#334155" roughness={0.55} metalness={0.5} clippingPlanes={clippingPlanes} />
    </mesh>

    {/* Engine compartment (left/center) */}
    <mesh position={[-0.32, 0.56, -0.25]} castShadow receiveShadow>
      <boxGeometry args={[1.22, 0.82, 1.85]} />
      <meshStandardMaterial
        {...getPbrMaterialProps(bodyKind, clippingPlanes, { repeat: [1.5, 1], highQuality })}
      />
    </mesh>
    {/* Radiator louver grille */}
    <mesh position={[-0.94, 0.58, -0.35]}>
      <boxGeometry args={[0.03, 0.48, 0.92]} />
      <meshStandardMaterial color="#1e293b" roughness={0.7} metalness={0.4} clippingPlanes={clippingPlanes} />
    </mesh>
    {/* Exhaust pipe & muffler */}
    <mesh position={[-0.55, 1.18, -0.82]} castShadow>
      <cylinderGeometry args={[0.055, 0.065, 0.46, 10]} />
      <meshStandardMaterial color="#475569" roughness={0.35} metalness={0.75} clippingPlanes={clippingPlanes} />
    </mesh>

    {/* Operator Cab (right front) with tinted glass windows */}
    <group position={[0.62, 0.62, 0.25]}>
      <mesh castShadow>
        <boxGeometry args={[0.72, 0.96, 1.18]} />
        <meshStandardMaterial color="#1e293b" roughness={0.4} metalness={0.4} clippingPlanes={clippingPlanes} />
      </mesh>
      {/* Front & side glass */}
      <mesh position={[0, 0.08, 0.595]}>
        <boxGeometry args={[0.62, 0.68, 0.02]} />
        <meshStandardMaterial color="#7dd3fc" roughness={0.12} metalness={0.75} opacity={0.78} transparent clippingPlanes={clippingPlanes} />
      </mesh>
      <mesh position={[0.365, 0.08, 0]}>
        <boxGeometry args={[0.02, 0.64, 0.92]} />
        <meshStandardMaterial color="#7dd3fc" roughness={0.12} metalness={0.75} opacity={0.75} transparent clippingPlanes={clippingPlanes} />
      </mesh>
      {/* Roof FOPS guard & amber beacon */}
      <mesh position={[0, 0.5, 0.04]} castShadow>
        <boxGeometry args={[0.76, 0.05, 1.24]} />
        <meshStandardMaterial
          {...getPbrMaterialProps(bodyKind, clippingPlanes, { repeat: [1, 1], highQuality })}
        />
      </mesh>
      <mesh position={[0, 0.56, -0.32]}>
        <cylinderGeometry args={[0.045, 0.055, 0.09, 12]} />
        <meshStandardMaterial color="#f59e0b" emissive="#f59e0b" emissiveIntensity={0.8} clippingPlanes={clippingPlanes} />
      </mesh>
    </group>

    {/* Heavy Cast-Iron Rear Counterweight */}
    <mesh position={[0, 0.52, -1.35]} castShadow>
      <boxGeometry args={[2.04, 0.78, 0.52]} />
      <meshStandardMaterial color="#1f2937" roughness={0.62} metalness={0.45} clippingPlanes={clippingPlanes} />
    </mesh>
    <mesh position={[0, 0.34, -1.62]}>
      <boxGeometry args={[1.92, 0.14, 0.02]} />
      <meshStandardMaterial color="#f59e0b" roughness={0.4} clippingPlanes={clippingPlanes} />
    </mesh>
  </group>
);

/**
 * 1. Rotary Drilling Rig (Máy khoan cọc nhồi Kelly xoay)
 * Positioned so the drilling Kelly bar & bucket align at local (0, y, mastOffsetZ).
 */
export const RotaryDrillingRig: React.FC<
  CommonEquipProps & {
    activeDrilling?: boolean;
    drillTargetDepth?: number; // positive depth below ground (e.g. 4.8)
    bucketRadius?: number;
  }
> = ({
  position = [0, 0, -2.15],
  rotationY = 0,
  scale = 1,
  activeDrilling = true,
  drillTargetDepth = 4.6,
  bucketRadius = 0.44,
  isPlaying = false,
  speed = 1,
  highQuality = true,
  clippingPlanes,
  onSelectPart,
}) => {
  const kellyGroupRef = useRef<THREE.Group | null>(null);
  const rotaryHeadRef = useRef<THREE.Group | null>(null);
  const phaseRef = useRef(0);

  // Mast center sits 2.15m in front of rig center so when rig is at z = -2.15, bucket drills right at (0, 0)!
  const mastZ = 2.15;

  useFrame((_, delta) => {
    if (isPlaying && activeDrilling) {
      phaseRef.current += delta * speed;
    }
    const t = phaseRef.current;
    const stroke = activeDrilling ? (Math.sin(t * 1.25) * 0.5 + 0.5) * drillTargetDepth * 0.45 : 0;
    const baseDepth = activeDrilling ? -drillTargetDepth * 0.52 - stroke : 0.75;

    if (kellyGroupRef.current) {
      kellyGroupRef.current.position.y = baseDepth;
      if (activeDrilling && isPlaying) {
        kellyGroupRef.current.rotation.y += delta * speed * 2.8;
      }
    }
    if (rotaryHeadRef.current) {
      rotaryHeadRef.current.position.y = activeDrilling ? 2.1 - (stroke / Math.max(1, drillTargetDepth)) * 1.1 : 3.2;
    }
  });

  return (
    <group
      position={position}
      rotation={[0, rotationY, 0]}
      scale={scale}
      onClick={(e) => {
        e.stopPropagation();
        onSelectPart({
          id: "rotary_kelly_rig",
          category: "Thiết bị",
          name: "Máy khoan cọc nhồi thủy lực cần Kelly lồng (Rotary Drilling Rig)",
          role: "Khoan tạo lỗ cọc thẳng đứng sâu tới tầng đá gốc nhờ mô-men xoắn lớn & gầu khoan thùng",
          specs: "Mô-men xoắn 180–280 kN·m, độ thẳng đứng tháp kiểm soát ≤ 1%, tốc độ khoan điều chỉnh theo địa tầng",
        });
      }}
    >
      <CrawlerUndercarriage width={2.25} length={3.1} clippingPlanes={clippingPlanes} />
      <RigUpperHouse bodyKind="machineryYellow" highQuality={highQuality} clippingPlanes={clippingPlanes} />

      {/* Dual Hydraulic Luffing Cylinders supporting mast */}
      {[-0.44, 0.44].map((lx, idx) => (
        <group key={idx} position={[lx, 1.25, 0.85]} rotation={[0.36, 0, 0]}>
          <mesh position={[0, 1.0, 0]} castShadow>
            <cylinderGeometry args={[0.075, 0.08, 2.0, 10]} />
            <meshStandardMaterial color="#b45309" roughness={0.4} metalness={0.5} clippingPlanes={clippingPlanes} />
          </mesh>
          <mesh position={[0, 2.25, 0]}>
            <cylinderGeometry args={[0.045, 0.045, 1.5, 10]} />
            <meshStandardMaterial color="#e2e8f0" roughness={0.15} metalness={0.92} clippingPlanes={clippingPlanes} />
          </mesh>
        </group>
      ))}

      {/* Lower mast support A-arm */}
      {[-0.48, 0.48].map((lx, idx) => (
        <mesh key={idx} position={[lx, 0.92, 1.25]} rotation={[Math.PI / 2, 0, 0]} castShadow>
          <boxGeometry args={[0.16, 1.55, 0.18]} />
          <meshStandardMaterial color="#334155" roughness={0.5} metalness={0.6} clippingPlanes={clippingPlanes} />
        </mesh>
      ))}

      {/* Vertical Lattice Leader Mast */}
      <group position={[0, 0.35, mastZ - 0.36]}>
        <LatticeTrussSection width={0.56} depth={0.46} length={6.9} bays={9} color="#e59a0c" clippingPlanes={clippingPlanes} />
        {/* Guide rails on front of mast */}
        {[-0.22, 0.22].map((rx, idx) => (
          <mesh key={idx} position={[rx, 3.45, 0.25]}>
            <boxGeometry args={[0.05, 6.8, 0.06]} />
            <meshStandardMaterial color="#475569" roughness={0.35} metalness={0.75} clippingPlanes={clippingPlanes} />
          </mesh>
        ))}
        {/* Top Crown Pulley Head (Cathead) */}
        <mesh position={[0, 7.05, 0.16]} castShadow>
          <boxGeometry args={[0.62, 0.36, 0.86]} />
          <meshStandardMaterial color="#d97706" roughness={0.4} metalness={0.5} clippingPlanes={clippingPlanes} />
        </mesh>
        <mesh position={[0, 7.12, 0.42]} rotation={[0, 0, Math.PI / 2]}>
          <cylinderGeometry args={[0.2, 0.2, 0.16, 16]} />
          <meshStandardMaterial color="#1e293b" roughness={0.4} metalness={0.7} clippingPlanes={clippingPlanes} />
        </mesh>
      </group>

      {/* Sliding Hydraulic Rotary Drive Head */}
      <group ref={rotaryHeadRef} position={[0, 2.4, mastZ]}>
        <mesh position={[0, 0, -0.14]} castShadow>
          <boxGeometry args={[0.78, 0.68, 0.56]} />
          <meshStandardMaterial
            {...getPbrMaterialProps("tluBlueSteel", clippingPlanes, { repeat: [1, 1], highQuality })}
          />
        </mesh>
        <mesh castShadow>
          <cylinderGeometry args={[0.26, 0.28, 0.72, 16]} />
          <meshStandardMaterial color="#0f172a" roughness={0.38} metalness={0.7} clippingPlanes={clippingPlanes} />
        </mesh>
      </group>

      {/* Wire hoist cable from cathead to Kelly swivel */}
      <mesh position={[0, 4.4, mastZ]}>
        <cylinderGeometry args={[0.016, 0.016, 5.8, 6]} />
        <meshStandardMaterial color="#94a3b8" metalness={0.85} roughness={0.25} clippingPlanes={clippingPlanes} />
      </mesh>

      {/* Telescopic Kelly Bar + Cylindrical Soil Drilling Bucket with Cutting Teeth */}
      <group ref={kellyGroupRef} position={[0, activeDrilling ? -2.2 : 0.75, mastZ]}>
        {/* Outer & inner Kelly telescopic tubes */}
        <mesh position={[0, 3.6, 0]} castShadow>
          <cylinderGeometry args={[0.095, 0.095, 5.4, 12]} />
          <meshStandardMaterial color="#64748b" metalness={0.82} roughness={0.28} clippingPlanes={clippingPlanes} />
        </mesh>
        <mesh position={[0, 1.4, 0]} castShadow>
          <cylinderGeometry args={[0.068, 0.068, 3.2, 12]} />
          <meshStandardMaterial color="#cbd5e1" metalness={0.88} roughness={0.22} clippingPlanes={clippingPlanes} />
        </mesh>

        {/* Cylindrical Drilling Bucket */}
        <group position={[0, -0.35, 0]}>
          <mesh castShadow>
            <cylinderGeometry args={[bucketRadius, bucketRadius * 0.98, 1.05, 20]} />
            <meshStandardMaterial
              {...getPbrMaterialProps("rebarDarkSteel", clippingPlanes, { repeat: [2, 1], highQuality })}
            />
          </mesh>
          {/* Reinforcing wear bands */}
          {[-0.36, 0.36].map((by, i) => (
            <mesh key={i} position={[0, by, 0]}>
              <cylinderGeometry args={[bucketRadius * 1.03, bucketRadius * 1.03, 0.08, 20]} />
              <meshStandardMaterial color="#d97706" roughness={0.45} metalness={0.6} clippingPlanes={clippingPlanes} />
            </mesh>
          ))}
          {/* Bottom rotary cutting teeth */}
          {[0, 1, 2, 3, 4, 5].map((k) => {
            const ang = (k / 6) * Math.PI * 2;
            return (
              <mesh
                key={k}
                position={[Math.cos(ang) * bucketRadius * 0.78, -0.58, Math.sin(ang) * bucketRadius * 0.78]}
                rotation={[0.25, -ang, 0]}
              >
                <coneGeometry args={[0.055, 0.16, 6]} />
                <meshStandardMaterial color="#f59e0b" metalness={0.8} roughness={0.25} clippingPlanes={clippingPlanes} />
              </mesh>
            );
          })}
        </group>
      </group>
    </group>
  );
};

/**
 * 2. Crawler Lattice-Boom Service Crane (Cẩu bánh xích phục vụ hạ lồng cốt thép / ống Tremie)
 */
export const CrawlerCrane: React.FC<
  CommonEquipProps & {
    hookLocalTarget?: [number, number, number]; // local hook block coordinates
  }
> = ({
  position = [-3.6, 0, -1.8],
  rotationY = 0.65,
  scale = 1,
  hookLocalTarget = [0, 2.2, 4.15],
  highQuality = true,
  clippingPlanes,
  onSelectPart,
}) => {
  // Boom foot at [0, 1.05, 0.75], leaning forward at ~29 deg from vertical -> tip near [0, 7.1, 4.15]
  const boomTip: [number, number, number] = [0, 7.05, 4.15];
  const cableLen = Math.max(0.4, boomTip[1] - hookLocalTarget[1]);
  const cableMidY = (boomTip[1] + hookLocalTarget[1]) * 0.5;

  return (
    <group
      position={position}
      rotation={[0, rotationY, 0]}
      scale={scale}
      onClick={(e) => {
        e.stopPropagation();
        onSelectPart({
          id: "crawler_crane",
          category: "Thiết bị",
          name: "Cẩu bánh xích cần dàn thép (Crawler Service Crane)",
          role: "Cẩu hạ lồng cốt thép, tổ hợp ống đổ bê tông Tremie và rút ống vách",
          specs: "Sức nâng 35–65 tấn, móc chính & móc phụ kiểm soát tốc độ hạ êm tránh va thành hố khoan",
        });
      }}
    >
      <CrawlerUndercarriage width={2.35} length={3.2} clippingPlanes={clippingPlanes} />
      <RigUpperHouse bodyKind="machineryYellow" highQuality={highQuality} clippingPlanes={clippingPlanes} />

      {/* Rear A-frame gantry */}
      {[-0.52, 0.52].map((gx, i) => (
        <mesh key={i} position={[gx, 2.05, -0.75]} rotation={[-0.22, 0, 0]} castShadow>
          <cylinderGeometry args={[0.045, 0.05, 1.9, 8]} />
          <meshStandardMaterial color="#334155" metalness={0.6} roughness={0.4} clippingPlanes={clippingPlanes} />
        </mesh>
      ))}

      {/* Inclined Lattice Boom */}
      <group position={[0, 1.02, 0.75]} rotation={[0.51, 0, 0]}>
        <LatticeTrussSection width={0.64} depth={0.64} length={6.95} bays={8} color="#d97706" clippingPlanes={clippingPlanes} />
      </group>

      {/* Boom tip sheave head */}
      <mesh position={boomTip} rotation={[0, 0, Math.PI / 2]} castShadow>
        <cylinderGeometry args={[0.2, 0.2, 0.36, 16]} />
        <meshStandardMaterial color="#1e293b" metalness={0.7} roughness={0.35} clippingPlanes={clippingPlanes} />
      </mesh>

      {/* Pendant guy cables from gantry to boom tip */}
      {[-0.28, 0.28].map((px, i) => (
        <mesh key={i} position={[px, 4.95, 1.7]} rotation={[1.05, 0, 0]}>
          <cylinderGeometry args={[0.014, 0.014, 5.4, 6]} />
          <meshStandardMaterial color="#64748b" metalness={0.8} roughness={0.3} clippingPlanes={clippingPlanes} />
        </mesh>
      ))}

      {/* Vertical Hoist Wire Ropes & Hook Block */}
      {[-0.07, 0.07].map((cx, i) => (
        <mesh key={i} position={[hookLocalTarget[0] + cx, cableMidY, boomTip[2]]}>
          <cylinderGeometry args={[0.014, 0.014, cableLen, 6]} />
          <meshStandardMaterial color="#94a3b8" metalness={0.85} roughness={0.25} clippingPlanes={clippingPlanes} />
        </mesh>
      ))}
      <group position={[hookLocalTarget[0], hookLocalTarget[1], boomTip[2]]}>
        <mesh castShadow>
          <boxGeometry args={[0.26, 0.32, 0.16]} />
          <meshStandardMaterial color="#f59e0b" roughness={0.4} metalness={0.5} clippingPlanes={clippingPlanes} />
        </mesh>
        <mesh position={[0, -0.24, 0]} rotation={[0, Math.PI / 2, 0]}>
          <torusGeometry args={[0.09, 0.028, 8, 16, Math.PI * 1.45]} />
          <meshStandardMaterial color="#1e293b" metalness={0.8} roughness={0.3} clippingPlanes={clippingPlanes} />
        </mesh>
      </group>
    </group>
  );
};

/**
 * 3. Ready-Mix Concrete Mixer Truck (Xe bồn trộn bê tông thương phẩm)
 * Rear discharge chute tip lies near local (0, 1.15, -2.55).
 */
export const ConcreteMixerTruck: React.FC<
  CommonEquipProps & {
    isPouring?: boolean;
  }
> = ({
  position = [2.95, 0, -0.2],
  rotationY = -Math.PI / 2,
  scale = 1,
  isPouring = true,
  isPlaying = false,
  speed = 1,
  highQuality = true,
  clippingPlanes,
  onSelectPart,
}) => {
  const drumRef = useRef<THREE.Group | null>(null);

  useFrame((_, delta) => {
    if (drumRef.current && (isPlaying || isPouring)) {
      drumRef.current.rotation.z += delta * speed * (isPlaying ? 1.8 : 0.55);
    }
  });

  return (
    <group
      position={position}
      rotation={[0, rotationY, 0]}
      scale={scale}
      onClick={(e) => {
        e.stopPropagation();
        onSelectPart({
          id: "concrete_mixer_truck",
          category: "Thiết bị",
          name: "Xe bồn trộn bê tông thương phẩm (Ready-Mix Concrete Truck)",
          role: "Cấp bê tông tươi độ sụt cao liên tục vào phễu ống Tremie",
          specs: "Dung tích bồn 7–10 m³, bê tông cọc nhồi độ sụt 18 ± 2 cm, hàm lượng xi măng ≥ 350 kg/m³",
        });
      }}
    >
      {/* Chassis frame rails */}
      <mesh position={[0, 0.52, 0.1]} castShadow>
        <boxGeometry args={[1.05, 0.18, 4.5]} />
        <meshStandardMaterial color="#1e293b" roughness={0.6} metalness={0.5} clippingPlanes={clippingPlanes} />
      </mesh>

      {/* 3 Axles (6 wheels with hubs) */}
      {[1.65, -1.05, -1.78].map((wz, aIdx) => (
        <group key={aIdx} position={[0, 0.36, wz]}>
          {[-0.78, 0.78].map((wx, sIdx) => (
            <group key={sIdx} position={[wx, 0, 0]}>
              <mesh rotation={[0, 0, Math.PI / 2]} castShadow>
                <cylinderGeometry args={[0.36, 0.36, aIdx === 0 ? 0.24 : 0.36, 18]} />
                <meshStandardMaterial color="#1f242a" roughness={0.88} metalness={0.15} clippingPlanes={clippingPlanes} />
              </mesh>
              <mesh rotation={[0, 0, Math.PI / 2]}>
                <cylinderGeometry args={[0.19, 0.19, aIdx === 0 ? 0.26 : 0.38, 12]} />
                <meshStandardMaterial color="#cbd5e1" roughness={0.35} metalness={0.75} clippingPlanes={clippingPlanes} />
              </mesh>
            </group>
          ))}
        </group>
      ))}

      {/* Front Cab */}
      <group position={[0, 1.18, 1.75]}>
        <mesh castShadow receiveShadow>
          <boxGeometry args={[1.68, 1.24, 1.25]} />
          <meshStandardMaterial color="#f8fafc" roughness={0.32} metalness={0.25} clippingPlanes={clippingPlanes} />
        </mesh>
        {/* Blue TLU stripe */}
        <mesh position={[0, -0.26, 0.02]}>
          <boxGeometry args={[1.7, 0.28, 1.23]} />
          <meshStandardMaterial
            {...getPbrMaterialProps("tluBlueSteel", clippingPlanes, { repeat: [1, 1], highQuality })}
          />
        </mesh>
        {/* Windshield */}
        <mesh position={[0, 0.2, 0.63]}>
          <boxGeometry args={[1.48, 0.56, 0.03]} />
          <meshStandardMaterial color="#7dd3fc" roughness={0.1} metalness={0.8} opacity={0.8} transparent clippingPlanes={clippingPlanes} />
        </mesh>
        {/* Front bumper & headlights */}
        <mesh position={[0, -0.58, 0.65]} castShadow>
          <boxGeometry args={[1.74, 0.22, 0.14]} />
          <meshStandardMaterial color="#334155" roughness={0.5} metalness={0.5} clippingPlanes={clippingPlanes} />
        </mesh>
      </group>

      {/* Water tank behind cab */}
      <mesh position={[0, 1.05, 0.86]} rotation={[0, 0, Math.PI / 2]} castShadow>
        <cylinderGeometry args={[0.24, 0.24, 1.2, 14]} />
        <meshStandardMaterial color="#0284c7" roughness={0.35} metalness={0.5} clippingPlanes={clippingPlanes} />
      </mesh>

      {/* Tilted Rotating Mixing Drum (axis along Z tilted 14 deg) */}
      <group position={[0, 1.48, -0.68]} rotation={[-0.24 + Math.PI / 2, 0, 0]}>
        <group ref={drumRef}>
          {/* Middle main belly */}
          <mesh castShadow receiveShadow>
            <cylinderGeometry args={[0.82, 0.78, 1.45, 22]} />
            <meshStandardMaterial color="#f1f5f9" roughness={0.38} metalness={0.25} clippingPlanes={clippingPlanes} />
          </mesh>
          {/* Blue spiral accent ring */}
          <mesh position={[0, 0.1, 0]} rotation={[0.28, 0, 0]}>
            <torusGeometry args={[0.805, 0.055, 8, 24]} />
            <meshStandardMaterial color="#0b4f8a" roughness={0.35} metalness={0.4} clippingPlanes={clippingPlanes} />
          </mesh>
          {/* Front cone towards cab */}
          <mesh position={[0, 1.05, 0]} castShadow>
            <cylinderGeometry args={[0.42, 0.78, 0.68, 22]} />
            <meshStandardMaterial color="#e2e8f0" roughness={0.4} metalness={0.25} clippingPlanes={clippingPlanes} />
          </mesh>
          {/* Rear discharge cone */}
          <mesh position={[0, -1.12, 0]} castShadow>
            <cylinderGeometry args={[0.82, 0.36, 0.82, 22]} />
            <meshStandardMaterial
              {...getPbrMaterialProps("machineryYellow", clippingPlanes, { repeat: [1, 1], highQuality })}
            />
          </mesh>
        </group>
      </group>

      {/* Rear Charge Hopper & Discharge Chute */}
      <mesh position={[0, 1.98, -2.02]} castShadow>
        <cylinderGeometry args={[0.38, 0.22, 0.42, 14]} />
        <meshStandardMaterial color="#eab308" roughness={0.4} metalness={0.4} clippingPlanes={clippingPlanes} />
      </mesh>
      <group position={[0, 1.42, -2.35]} rotation={[0.42, 0, 0]}>
        <mesh castShadow>
          <boxGeometry args={[0.28, 0.14, 1.15]} />
          <meshStandardMaterial color="#64748b" roughness={0.45} metalness={0.6} clippingPlanes={clippingPlanes} />
        </mesh>
        {isPouring && (
          <mesh position={[0, 0.06, 0]}>
            <boxGeometry args={[0.2, 0.08, 1.12]} />
            <meshStandardMaterial
              {...getPbrMaterialProps("pouredConcrete", clippingPlanes, { repeat: [1, 1], highQuality })}
            />
          </mesh>
        )}
      </group>
    </group>
  );
};

/**
 * 4. PVD Stitcher Mandrel Rig (Máy cắm bấc thấm đứng PVD)
 */
export const PVDMandrelRig: React.FC<CommonEquipProps> = ({
  position = [-3.4, 0, -0.4],
  rotationY = 0,
  scale = 1,
  isPlaying = false,
  speed = 1,
  highQuality = true,
  clippingPlanes,
  onSelectPart,
}) => {
  const mandrelRef = useRef<THREE.Mesh | null>(null);
  const tRef = useRef(0);

  useFrame((_, delta) => {
    if (isPlaying) tRef.current += delta * speed;
    if (mandrelRef.current) {
      const stroke = isPlaying ? (Math.sin(tRef.current * 1.6) * 0.5 + 0.5) * 3.4 : 1.4;
      mandrelRef.current.position.y = 2.6 - stroke;
    }
  });

  return (
    <group
      position={position}
      rotation={[0, rotationY, 0]}
      scale={scale}
      onClick={(e) => {
        e.stopPropagation();
        onSelectPart({
          id: "pvd_mandrel_rig",
          category: "Thiết bị",
          name: "Máy cắm bấc thấm trục thoi (PVD Stitcher Mandrel Rig)",
          role: "Ấn ống thoi thép dẫn dải bấc thấm PVD xuyên qua tầng bùn sét yếu xuống độ sâu thiết kế",
          specs: "Trục thoi tiết diện hình thoi/chữ nhật giảm xáo trộn vùng smear zone, tốc độ cắm 0.4–0.8 m/s",
        });
      }}
    >
      <CrawlerUndercarriage width={2.0} length={2.7} clippingPlanes={clippingPlanes} />
      <RigUpperHouse bodyKind="machineryYellow" highQuality={highQuality} clippingPlanes={clippingPlanes} />

      {/* Tall vertical leader mast in front */}
      <group position={[0, 0.35, 1.75]}>
        <LatticeTrussSection width={0.44} depth={0.42} length={6.6} bays={9} color="#eab308" clippingPlanes={clippingPlanes} />
        {/* Side PVD band-drain tape reel spool */}
        <group position={[0.52, 1.35, 0]} rotation={[0, 0, Math.PI / 2]}>
          <mesh castShadow>
            <cylinderGeometry args={[0.42, 0.42, 0.18, 20]} />
            <meshStandardMaterial color="#f8fafc" roughness={0.5} clippingPlanes={clippingPlanes} />
          </mesh>
          <mesh>
            <cylinderGeometry args={[0.45, 0.45, 0.03, 20]} />
            <meshStandardMaterial color="#0284c7" roughness={0.4} metalness={0.5} clippingPlanes={clippingPlanes} />
          </mesh>
        </group>

        {/* Reciprocating Steel Mandrel Tube */}
        <mesh ref={mandrelRef} position={[0, 1.6, 0.28]} castShadow>
          <boxGeometry args={[0.14, 5.8, 0.07]} />
          <meshStandardMaterial color="#cbd5e1" metalness={0.85} roughness={0.22} clippingPlanes={clippingPlanes} />
        </mesh>
      </group>

      {/* Boom stay struts */}
      {[-0.38, 0.38].map((sx, i) => (
        <mesh key={i} position={[sx, 2.2, 0.85]} rotation={[0.52, 0, 0]} castShadow>
          <cylinderGeometry args={[0.045, 0.05, 2.4, 8]} />
          <meshStandardMaterial color="#334155" metalness={0.6} roughness={0.4} clippingPlanes={clippingPlanes} />
        </mesh>
      ))}
    </group>
  );
};

/**
 * 5. Deep Soil Mixing (Multi-Shaft DSM) & High-Pressure Jet Grouting Rig
 */
export const SoilMixingAndJetRig: React.FC<
  CommonEquipProps & {
    mode: "dsm" | "jet";
    jetPhases?: 1 | 2 | 3;
    sprayRadius?: number;
    activeJet?: boolean;
  }
> = ({
  position = [0, 0, -1.9],
  rotationY = 0,
  scale = 1,
  mode,
  jetPhases = 2,
  sprayRadius = 0.65,
  activeJet = true,
  isPlaying = false,
  speed = 1,
  highQuality = true,
  clippingPlanes,
  onSelectPart,
}) => {
  const shaftLeftRef = useRef<THREE.Group | null>(null);
  const shaftRightRef = useRef<THREE.Group | null>(null);
  const jetMonitorRef = useRef<THREE.Group | null>(null);
  const tRef = useRef(0);

  useFrame((_, delta) => {
    const dt = isPlaying ? delta * speed : delta * 0.35;
    tRef.current += dt;
    if (shaftLeftRef.current) shaftLeftRef.current.rotation.y += dt * 2.5;
    if (shaftRightRef.current) shaftRightRef.current.rotation.y -= dt * 2.5;
    if (jetMonitorRef.current) {
      jetMonitorRef.current.rotation.y += dt * 5.2;
      if (isPlaying) {
        jetMonitorRef.current.position.y = -2.1 + Math.sin(tRef.current * 0.9) * 1.1;
      }
    }
  });

  const mastZ = 1.9;

  return (
    <group
      position={position}
      rotation={[0, rotationY, 0]}
      scale={scale}
      onClick={(e) => {
        e.stopPropagation();
        onSelectPart(
          mode === "dsm"
            ? {
                id: "dsm_rig",
                category: "Thiết bị",
                name: "Máy khoan trộn sâu đa trục (Deep Soil Mixing - CDM/DSM Rig)",
                role: "Cắt tơi đất yếu bằng cánh trộn cơ học kết hợp bơm trộn vữa xi măng tại chỗ",
                specs: "Cần khoan đôi/ba trục quay ngược chiều, tạo hàng cọc xi măng đất giao nhau đồng đều",
              }
            : {
                id: "jet_grout_rig",
                category: "Thiết bị",
                name: `Máy khoan phụt cao áp Jet Grouting (${jetPhases} pha)`,
                role: "Phá vỡ cấu trúc đất bằng tia vữa/khí/nước vận tốc rất lớn (>200 m/s) tạo trụ đường kính lớn",
                specs:
                  jetPhases === 1
                    ? "1 pha (Single): Tia vữa xi măng đơn 20–40 MPa"
                    : jetPhases === 2
                    ? "2 pha (Double): Tia vữa bọc khí nén 0.7–1.5 MPa tăng bán kính cắt"
                    : "3 pha (Triple): Tia nước cao áp bọc khí cắt đất trên + vòi bơm vữa lấp đầy dưới",
              }
        );
      }}
    >
      <CrawlerUndercarriage width={2.1} length={2.85} clippingPlanes={clippingPlanes} />
      <RigUpperHouse
        bodyKind={mode === "dsm" ? "machineryYellow" : "tluBlueSteel"}
        highQuality={highQuality}
        clippingPlanes={clippingPlanes}
      />

      {/* Mast */}
      <group position={[0, 0.35, mastZ - 0.32]}>
        <LatticeTrussSection
          width={0.54}
          depth={0.44}
          length={6.5}
          bays={8}
          color={mode === "dsm" ? "#ea580c" : "#0284c7"}
          clippingPlanes={clippingPlanes}
        />
      </group>

      {mode === "dsm" ? (
        <group position={[0, 0, mastZ]}>
          {/* Twin-shaft gearbox head */}
          <mesh position={[0, 3.2, -0.05]} castShadow>
            <boxGeometry args={[1.08, 0.55, 0.48]} />
            <meshStandardMaterial color="#c2410c" roughness={0.4} metalness={0.5} clippingPlanes={clippingPlanes} />
          </mesh>
          {/* Twin counter-rotating mixing paddle augers */}
          {([-0.28, 0.28] as const).map((sx, idx) => (
            <group key={idx} ref={idx === 0 ? shaftLeftRef : shaftRightRef} position={[sx, -0.6, 0]}>
              <mesh position={[0, 1.1, 0]} castShadow>
                <cylinderGeometry args={[0.055, 0.055, 5.8, 10]} />
                <meshStandardMaterial color="#64748b" metalness={0.8} roughness={0.3} clippingPlanes={clippingPlanes} />
              </mesh>
              {/* Overlapping horizontal mixing paddles */}
              {[-1.7, -1.25, -0.8, -0.35, 0.1, 0.55].map((py, pIdx) => (
                <mesh key={pIdx} position={[0, py, 0]} rotation={[0.18, (pIdx * Math.PI) / 3, 0]}>
                  <boxGeometry args={[0.58, 0.055, 0.11]} />
                  <meshStandardMaterial color="#cbd5e1" metalness={0.85} roughness={0.25} clippingPlanes={clippingPlanes} />
                </mesh>
              ))}
            </group>
          ))}
        </group>
      ) : (
        <group position={[0, 0, mastZ]}>
          {/* High-speed Jet rotary swivel */}
          <mesh position={[0, 3.3, -0.05]} castShadow>
            <boxGeometry args={[0.65, 0.58, 0.48]} />
            <meshStandardMaterial color="#0369a1" roughness={0.38} metalness={0.55} clippingPlanes={clippingPlanes} />
          </mesh>
          <group ref={jetMonitorRef} position={[0, -2.1, 0]}>
            {/* Drill rod & Jet monitor tip */}
            <mesh position={[0, 2.8, 0]} castShadow>
              <cylinderGeometry args={[0.055, 0.055, 5.8, 12]} />
              <meshStandardMaterial color="#e2e8f0" metalness={0.88} roughness={0.2} clippingPlanes={clippingPlanes} />
            </mesh>
            <mesh position={[0, -0.1, 0]}>
              <cylinderGeometry args={[0.085, 0.075, 0.36, 12]} />
              <meshStandardMaterial color="#f59e0b" metalness={0.7} roughness={0.3} clippingPlanes={clippingPlanes} />
            </mesh>
            {/* Animated High-Velocity Radial Jet Spray Cones */}
            {activeJet && (
              <group position={[0, -0.1, 0]}>
                {[0, Math.PI].map((ang, jIdx) => (
                  <group key={jIdx} rotation={[0, ang, 0]}>
                    {/* Inner grout/water core jet */}
                    <mesh position={[sprayRadius * 0.52, 0, 0]} rotation={[0, 0, Math.PI / 2]}>
                      <coneGeometry args={[0.14, sprayRadius, 14, 1, true]} />
                      <meshStandardMaterial
                        color="#e0f2fe"
                        emissive="#38bdf8"
                        emissiveIntensity={0.45}
                        transparent
                        opacity={0.78}
                        clippingPlanes={clippingPlanes}
                        side={THREE.DoubleSide}
                      />
                    </mesh>
                    {/* Air shroud for 2-phase / 3-phase */}
                    {jetPhases >= 2 && (
                      <mesh position={[sprayRadius * 0.55, 0, 0]} rotation={[0, 0, Math.PI / 2]}>
                        <coneGeometry args={[0.24, sprayRadius * 1.06, 14, 1, true]} />
                        <meshStandardMaterial
                          color="#bae6fd"
                          transparent
                          opacity={0.32}
                          clippingPlanes={clippingPlanes}
                          side={THREE.DoubleSide}
                        />
                      </mesh>
                    )}
                    {/* Lower separate grout fill nozzle for 3-phase */}
                    {jetPhases === 3 && (
                      <mesh position={[sprayRadius * 0.45, -0.34, 0]} rotation={[0, 0, Math.PI / 2]}>
                        <coneGeometry args={[0.13, sprayRadius * 0.85, 12, 1, true]} />
                        <meshStandardMaterial
                          color="#cbd5e1"
                          transparent
                          opacity={0.72}
                          clippingPlanes={clippingPlanes}
                          side={THREE.DoubleSide}
                        />
                      </mesh>
                    )}
                  </group>
                ))}
              </group>
            )}
          </group>
        </group>
      )}
    </group>
  );
};

/**
 * 6. Precast Pile Driver (Diesel Hammer / Vibro Hammer) & Hydraulic Static Pile Press Frame
 */
export const PileDriverAndStaticPress: React.FC<
  CommonEquipProps & {
    mode: "diesel_hammer" | "static_press" | "vibro_hammer";
  }
> = ({
  position = [0, 0, 0],
  rotationY = 0,
  scale = 1,
  mode,
  isPlaying = false,
  speed = 1,
  highQuality = true,
  clippingPlanes,
  onSelectPart,
}) => {
  const ramRef = useRef<THREE.Group | null>(null);
  const puffRef = useRef<THREE.Mesh | null>(null);
  const tRef = useRef(0);

  useFrame((_, delta) => {
    if (isPlaying) tRef.current += delta * speed;
    const t = tRef.current;
    if (mode === "diesel_hammer" && ramRef.current) {
      const cyc = (t * 1.8) % 1;
      const yLift = cyc < 0.72 ? (cyc / 0.72) * 0.85 : Math.max(0, 1 - (cyc - 0.72) / 0.12) * 0.85;
      ramRef.current.position.y = 3.25 + yLift;
      if (puffRef.current) {
        const impact = cyc >= 0.78 && cyc <= 0.96 ? 1 - Math.abs(cyc - 0.87) / 0.09 : 0;
        puffRef.current.scale.setScalar(1 + impact * 0.85);
        (puffRef.current.material as THREE.MeshStandardMaterial).opacity = impact * 0.55;
      }
    } else if (mode === "static_press" && ramRef.current) {
      ramRef.current.position.y = 1.15 - (isPlaying ? (Math.sin(t * 1.1) * 0.5 + 0.5) * 0.45 : 0.2);
    } else if (mode === "vibro_hammer" && ramRef.current) {
      ramRef.current.position.y = 2.95 + (isPlaying ? Math.sin(t * 28) * 0.035 : 0);
    }
  });

  if (mode === "static_press") {
    return (
      <group
        position={position}
        rotation={[0, rotationY, 0]}
        scale={scale}
        onClick={(e) => {
          e.stopPropagation();
          onSelectPart({
            id: "static_pile_press",
            category: "Thiết bị",
            name: "Máy ép cọc tĩnh thủy lực tải trọng đối trọng (Hydraulic Static Pile Press)",
            role: "Ép cọc BTCT đúc sẵn xuống nền êm không gây tiếng ồn, không chấn động nhà lân cận",
            specs: "Lực ép Pép = (1.75–2.0)·Ptk; Tải đối trọng gang/bê tông xếp đối xứng > 1.15 Pépmax",
          });
        }}
      >
        {/* Long bottom longitudinal steel skids */}
        {[-1.55, 1.55].map((sx, i) => (
          <mesh key={i} position={[sx, 0.14, 0]} castShadow receiveShadow>
            <boxGeometry args={[0.36, 0.24, 4.6]} />
            <meshStandardMaterial
              {...getPbrMaterialProps("tluBlueSteel", clippingPlanes, { repeat: [1, 3], highQuality })}
            />
          </mesh>
        ))}
        {/* Main reaction cross-beams */}
        {[-1.35, 1.35].map((bz, i) => (
          <mesh key={i} position={[0, 0.38, bz]} castShadow>
            <boxGeometry args={[3.9, 0.28, 0.42]} />
            <meshStandardMaterial
              {...getPbrMaterialProps("machineryYellow", clippingPlanes, { repeat: [2, 1], highQuality })}
            />
          </mesh>
        ))}

        {/* Stacked Cast-Iron / Concrete Counterweight Blocks on Left & Right wings */}
        {[-1.45, 1.45].map((wx, wIdx) => (
          <group key={wIdx} position={[wx, 0.54, 0]}>
            {[0, 1, 2, 3].map((tier) =>
              [-0.85, 0, 0.85].map((bz, bIdx) => (
                <mesh key={`${tier}_${bIdx}`} position={[0, tier * 0.27 + 0.13, bz]} castShadow receiveShadow>
                  <boxGeometry args={[0.95, 0.24, 0.78]} />
                  <meshStandardMaterial
                    color={(tier + bIdx) % 2 === 0 ? "#7c3f2c" : "#64748b"}
                    roughness={0.72}
                    metalness={0.35}
                    clippingPlanes={clippingPlanes}
                  />
                </mesh>
              ))
            )}
          </group>
        ))}

        {/* Central 4-column Hydraulic Press Tower */}
        {[
          [-0.55, -0.45],
          [0.55, -0.45],
          [-0.55, 0.45],
          [0.55, 0.45],
        ].map(([cx, cz], idx) => (
          <mesh key={idx} position={[cx, 1.55, cz]} castShadow>
            <cylinderGeometry args={[0.055, 0.055, 2.7, 10]} />
            <meshStandardMaterial color="#e2e8f0" metalness={0.85} roughness={0.2} clippingPlanes={clippingPlanes} />
          </mesh>
        ))}
        {/* Top reaction crown beam */}
        <mesh position={[0, 2.88, 0]} castShadow>
          <boxGeometry args={[1.38, 0.26, 1.12]} />
          <meshStandardMaterial
            {...getPbrMaterialProps("tluBlueSteel", clippingPlanes, { repeat: [1, 1], highQuality })}
          />
        </mesh>
        {/* Twin hydraulic press cylinders */}
        {[-0.36, 0.36].map((hx, idx) => (
          <mesh key={idx} position={[hx, 2.25, 0]} castShadow>
            <cylinderGeometry args={[0.11, 0.11, 1.1, 14]} />
            <meshStandardMaterial color="#d97706" roughness={0.35} metalness={0.55} clippingPlanes={clippingPlanes} />
          </mesh>
        ))}
        {/* Moving Hydraulic Clamping Box (Bàn kẹp cọc thủy lực) */}
        <group ref={ramRef} position={[0, 1.05, 0]}>
          <mesh castShadow>
            <boxGeometry args={[1.06, 0.46, 0.92]} />
            <meshStandardMaterial
              {...getPbrMaterialProps("machineryYellow", clippingPlanes, { repeat: [1, 1], highQuality })}
            />
          </mesh>
          {/* Chrome piston rods */}
          {[-0.36, 0.36].map((hx, idx) => (
            <mesh key={idx} position={[hx, 0.65, 0]}>
              <cylinderGeometry args={[0.065, 0.065, 0.95, 12]} />
              <meshStandardMaterial color="#f8fafc" metalness={0.92} roughness={0.12} clippingPlanes={clippingPlanes} />
            </mesh>
          ))}
        </group>

        {/* Operator Hydraulic Control Console & Pressure Gauge */}
        <group position={[0.92, 1.72, 1.35]}>
          <mesh castShadow>
            <boxGeometry args={[0.45, 0.55, 0.38]} />
            <meshStandardMaterial color="#1e293b" roughness={0.45} clippingPlanes={clippingPlanes} />
          </mesh>
          <mesh position={[0, 0.34, 0.12]}>
            <cylinderGeometry args={[0.09, 0.09, 0.04, 16]} />
            <meshStandardMaterial color="#f8fafc" roughness={0.2} clippingPlanes={clippingPlanes} />
          </mesh>
        </group>
      </group>
    );
  }

  // Tracked Pile Driver with Diesel Hammer or High-Frequency Vibro Hammer (pile axis at local (0, y, 0))
  return (
    <group
      position={position}
      rotation={[0, rotationY, 0]}
      scale={scale}
      onClick={(e) => {
        e.stopPropagation();
        onSelectPart(
          mode === "diesel_hammer"
            ? {
                id: "diesel_pile_hammer",
                category: "Thiết bị",
                name: "Giá búa đóng cọc ống dẫn Diesel (Tubular Diesel Pile Hammer)",
                role: "Tạo xung lực va đập năng lượng lớn hạ cọc BTCT hoặc cọc thép xuyên qua tầng cát chặt",
                specs: "Kiểm soát độ chối thiết kế e (mm/nhát) ở 3 loạt 10 nhát cuối; có đệm gỗ/nhựa bảo vệ đầu cọc",
              }
            : {
                id: "vibro_pile_hammer",
                category: "Thiết bị",
                name: "Búa rung thủy lực tần số cao (Hydraulic Vibratory Hammer)",
                role: "Tạo lực kích rung dọc trục hóa lỏng tạm thời ma sát thành để hạ/nhổ cọc thép, cừ Larsen, ống vách",
                specs: "Tần số 25–42 Hz, kẹp ngàm thủy lực áp suất cao giảm thời gian hạ cọc trong đất rời",
              }
        );
      }}
    >
      <group position={[0, 0, -2.0]}>
        <CrawlerUndercarriage width={2.2} length={3.0} clippingPlanes={clippingPlanes} />
        <RigUpperHouse bodyKind="machineryYellow" highQuality={highQuality} clippingPlanes={clippingPlanes} />
        {[-0.42, 0.42].map((sx, i) => (
          <mesh key={i} position={[sx, 2.35, 0.8]} rotation={[0.42, 0, 0]} castShadow>
            <cylinderGeometry args={[0.055, 0.06, 2.8, 8]} />
            <meshStandardMaterial color="#334155" metalness={0.6} roughness={0.4} clippingPlanes={clippingPlanes} />
          </mesh>
        ))}
      </group>

      {/* Leader Mast right behind pile at z = -0.38 */}
      <group position={[0, 0.32, -0.42]}>
        <LatticeTrussSection width={0.5} depth={0.44} length={6.8} bays={9} color="#e59a0c" clippingPlanes={clippingPlanes} />
      </group>

      {mode === "diesel_hammer" ? (
        <group>
          {/* Diesel Hammer lower cylinder & helmet anvil */}
          <mesh position={[0, 2.45, 0]} castShadow>
            <cylinderGeometry args={[0.21, 0.23, 1.35, 16]} />
            <meshStandardMaterial color="#334155" metalness={0.7} roughness={0.35} clippingPlanes={clippingPlanes} />
          </mesh>
          {/* Pile Cushion Helmet */}
          <mesh position={[0, 1.65, 0]} castShadow>
            <cylinderGeometry args={[0.27, 0.27, 0.28, 16]} />
            <meshStandardMaterial color="#d97706" metalness={0.5} roughness={0.4} clippingPlanes={clippingPlanes} />
          </mesh>
          {/* Reciprocating Piston Ram */}
          <group ref={ramRef} position={[0, 3.45, 0]}>
            <mesh castShadow>
              <cylinderGeometry args={[0.16, 0.16, 1.15, 16]} />
              <meshStandardMaterial color="#e2e8f0" metalness={0.9} roughness={0.18} clippingPlanes={clippingPlanes} />
            </mesh>
          </group>
          {/* Impact exhaust compression puff */}
          <mesh ref={puffRef} position={[0, 1.82, 0]} rotation={[Math.PI / 2, 0, 0]}>
            <torusGeometry args={[0.32, 0.065, 8, 18]} />
            <meshStandardMaterial color="#cbd5e1" transparent opacity={0} clippingPlanes={clippingPlanes} />
          </mesh>
        </group>
      ) : (
        <group ref={ramRef} position={[0, 2.95, 0]}>
          {/* Vibratory hammer eccentric gearbox & jaw clamp */}
          <mesh position={[0, 0.35, 0]} castShadow>
            <boxGeometry args={[0.62, 0.68, 0.44]} />
            <meshStandardMaterial
              {...getPbrMaterialProps("tluBlueSteel", clippingPlanes, { repeat: [1, 1], highQuality })}
            />
          </mesh>
          <mesh position={[0, -0.18, 0]} castShadow>
            <boxGeometry args={[0.42, 0.34, 0.36]} />
            <meshStandardMaterial color="#f59e0b" roughness={0.4} metalness={0.55} clippingPlanes={clippingPlanes} />
          </mesh>
        </group>
      )}
    </group>
  );
};

/**
 * 7. Colloidal Grout Mixing & High-Pressure Injection Pump Station (Trạm trộn & Bơm vữa khoan phụt)
 */
export const GroutMixingStation: React.FC<
  CommonEquipProps & {
    hoseTargetWorldOffset?: [number, number, number];
  }
> = ({
  position = [-4.2, 0.02, -2.2],
  rotationY = 0,
  scale = 1,
  hoseTargetWorldOffset = [2.4, 0.15, 1.6],
  highQuality = true,
  clippingPlanes,
  onSelectPart,
}) => {
  const hoseCurve = useMemo(() => {
    const p0 = new THREE.Vector3(0.75, 0.45, 0.3);
    const p3 = new THREE.Vector3(...hoseTargetWorldOffset);
    const mid = p0.clone().lerp(p3, 0.5);
    mid.y = Math.min(p0.y, p3.y) + 0.12;
    const curve = new THREE.QuadraticBezierCurve3(p0, mid, p3);
    return new THREE.TubeGeometry(curve, 20, 0.035, 8, false);
  }, [hoseTargetWorldOffset]);

  useEffect(() => {
    return () => hoseCurve.dispose();
  }, [hoseCurve]);

  return (
    <group
      position={position}
      rotation={[0, rotationY, 0]}
      scale={scale}
      onClick={(e) => {
        e.stopPropagation();
        onSelectPart({
          id: "grout_mixing_plant",
          category: "Thiết bị",
          name: "Trạm trộn vữa cao tốc & Máy bơm phụt vữa áp lực cao",
          role: "Chế tạo dung dịch vữa xi măng - sét ổn định và bơm ép qua đồng hồ kiểm soát áp lực - lưu lượng",
          specs: "Tỷ lệ N/X = 3:1 đến 0.5:1; Áp lực bơm kiểm soát nghiêm ngặt tránh nứt thủy lực tầng phủ",
        });
      }}
    >
      {/* Steel skid platform */}
      <mesh position={[0, 0.08, 0]} castShadow receiveShadow>
        <boxGeometry args={[2.1, 0.14, 1.3]} />
        <meshStandardMaterial color="#334155" roughness={0.6} metalness={0.5} clippingPlanes={clippingPlanes} />
      </mesh>
      {/* High-shear mixer tank */}
      <mesh position={[-0.55, 0.72, -0.15]} castShadow>
        <cylinderGeometry args={[0.38, 0.36, 1.08, 18]} />
        <meshStandardMaterial
          {...getPbrMaterialProps("tluBlueSteel", clippingPlanes, { repeat: [1, 1], highQuality })}
        />
      </mesh>
      {/* Agitator holding tank */}
      <mesh position={[0.22, 0.54, -0.15]} castShadow>
        <cylinderGeometry args={[0.42, 0.42, 0.76, 18]} />
        <meshStandardMaterial color="#0284c7" roughness={0.4} metalness={0.45} clippingPlanes={clippingPlanes} />
      </mesh>
      {/* High-pressure piston grout pump + gauge */}
      <mesh position={[0.65, 0.42, 0.32]} castShadow>
        <boxGeometry args={[0.58, 0.48, 0.42]} />
        <meshStandardMaterial
          {...getPbrMaterialProps("machineryYellow", clippingPlanes, { repeat: [1, 1], highQuality })}
        />
      </mesh>
      <mesh position={[0.65, 0.78, 0.32]}>
        <cylinderGeometry args={[0.08, 0.08, 0.04, 14]} />
        <meshStandardMaterial color="#f8fafc" roughness={0.2} clippingPlanes={clippingPlanes} />
      </mesh>
      {/* Flexible high-pressure grout hose */}
      <mesh geometry={hoseCurve} castShadow>
        <meshStandardMaterial color="#1e293b" roughness={0.65} clippingPlanes={clippingPlanes} />
      </mesh>
    </group>
  );
};

/**
 * 8. Articulated Hydraulic Excavator / Diaphragm Wall Clamshell Grab
 */
export const HydraulicExcavator: React.FC<
  CommonEquipProps & {
    bucketType?: "backhoe" | "clamshell";
    digCycle?: boolean;
  }
> = ({
  position = [3.3, 0, -0.5],
  rotationY = -Math.PI * 0.6,
  scale = 0.88,
  bucketType = "backhoe",
  digCycle = true,
  isPlaying = false,
  speed = 1,
  highQuality = true,
  clippingPlanes,
  onSelectPart,
}) => {
  const armRef = useRef<THREE.Group | null>(null);
  const tRef = useRef(0);

  useFrame((_, delta) => {
    if (isPlaying && digCycle) tRef.current += delta * speed;
    if (armRef.current && digCycle) {
      armRef.current.rotation.x = isPlaying ? Math.sin(tRef.current * 1.4) * 0.18 : 0.06;
    }
  });

  return (
    <group
      position={position}
      rotation={[0, rotationY, 0]}
      scale={scale}
      onClick={(e) => {
        e.stopPropagation();
        onSelectPart(
          bucketType === "clamshell"
            ? {
                id: "clamshell_grab_rig",
                category: "Thiết bị",
                name: "Máy đào gầu ngoạm tường hào trong đất (Diaphragm Wall Clamshell Grab)",
                role: "Đào hào thẳng đứng dưới sự bảo vệ của dung dịch Bentonite thi công tường Barrette / màn chống thấm",
                specs: "Chiều dày gầu 0.6–1.2 m, kiểm soát độ thẳng đứng vách hào ≤ 1/200–1/300",
              }
            : {
                id: "hydraulic_excavator",
                category: "Thiết bị",
                name: "Máy đào gầu nghịch thủy lực (Hydraulic Backhoe Excavator)",
                role: "Đào đất phân tầng theo từng cao trình thanh chống, tránh đào vượt quá chiều sâu thiết kế",
                specs: "Đào phân lớp đối xứng kết hợp lắp dựng kịp thời dầm bo và thanh chống ngang",
              }
        );
      }}
    >
      <CrawlerUndercarriage width={2.05} length={2.75} clippingPlanes={clippingPlanes} />
      <RigUpperHouse bodyKind="machineryYellow" highQuality={highQuality} clippingPlanes={clippingPlanes} />

      {/* Articulated Boom + Stick + Bucket */}
      <group ref={armRef} position={[-0.1, 1.05, 0.85]}>
        {/* Lower main boom */}
        <mesh position={[0, 1.05, 0.95]} rotation={[0.72, 0, 0]} castShadow>
          <boxGeometry args={[0.26, 2.45, 0.34]} />
          <meshStandardMaterial
            {...getPbrMaterialProps("machineryYellow", clippingPlanes, { repeat: [1, 2], highQuality })}
          />
        </mesh>
        {/* Hydraulic boom cylinder */}
        <mesh position={[0, 0.72, 0.58]} rotation={[0.62, 0, 0]}>
          <cylinderGeometry args={[0.065, 0.07, 1.4, 10]} />
          <meshStandardMaterial color="#e2e8f0" metalness={0.88} roughness={0.2} clippingPlanes={clippingPlanes} />
        </mesh>
        {/* Dipper stick */}
        <mesh position={[0, 1.15, 2.35]} rotation={[2.15, 0, 0]} castShadow>
          <boxGeometry args={[0.2, 2.05, 0.26]} />
          <meshStandardMaterial
            {...getPbrMaterialProps("machineryYellow", clippingPlanes, { repeat: [1, 2], highQuality })}
          />
        </mesh>

        {bucketType === "clamshell" ? (
          <group position={[0, -0.35, 2.95]}>
            {/* Vertical guide frame & twin clamshell jaws */}
            <mesh position={[0, 0.55, 0]} castShadow>
              <boxGeometry args={[0.42, 1.35, 0.72]} />
              <meshStandardMaterial color="#0f766e" roughness={0.45} metalness={0.5} clippingPlanes={clippingPlanes} />
            </mesh>
            {[-0.26, 0.26].map((jz, idx) => (
              <mesh key={idx} position={[0, -0.35, jz]} rotation={[idx === 0 ? 0.24 : -0.24, 0, 0]} castShadow>
                <boxGeometry args={[0.46, 0.65, 0.28]} />
                <meshStandardMaterial color="#334155" metalness={0.7} roughness={0.4} clippingPlanes={clippingPlanes} />
              </mesh>
            ))}
          </group>
        ) : (
          <group position={[0, 0.15, 2.95]} rotation={[0.55, 0, 0]}>
            {/* Hollow open curved steel backhoe bucket with cheek plates & 5 digging teeth */}
            <mesh position={[0, 0, -0.24]} castShadow>
              <boxGeometry args={[0.72, 0.48, 0.07]} />
              <meshStandardMaterial color="#1e293b" metalness={0.72} roughness={0.40} clippingPlanes={clippingPlanes} />
            </mesh>
            <mesh position={[0, -0.22, 0.04]} castShadow>
              <boxGeometry args={[0.72, 0.07, 0.56]} />
              <meshStandardMaterial color="#1e293b" metalness={0.72} roughness={0.40} clippingPlanes={clippingPlanes} />
            </mesh>
            {[-0.33, 0.33].map((cx, sIdx) => (
              <mesh key={sIdx} position={[cx, 0, 0.0]} castShadow>
                <boxGeometry args={[0.06, 0.46, 0.52]} />
                <meshStandardMaterial color="#334155" metalness={0.68} roughness={0.42} clippingPlanes={clippingPlanes} />
              </mesh>
            ))}
            {[-0.26, -0.13, 0.0, 0.13, 0.26].map((tx, idx) => (
              <mesh key={idx} position={[tx, -0.24, 0.35]} rotation={[1.25, 0, 0]}>
                <coneGeometry args={[0.032, 0.15, 6]} />
                <meshStandardMaterial color="#f59e0b" metalness={0.85} roughness={0.22} clippingPlanes={clippingPlanes} />
              </mesh>
            ))}
          </group>
        )}
      </group>
    </group>
  );
};

/**
 * 9. Heavy Tandem / Single-Drum Vibratory Compactor Roller (Xe lu rung bánh thép đầm chặt nền)
 */
export const VibratoryRoller: React.FC<CommonEquipProps> = ({
  position = [-3.6, 0.02, -0.8],
  rotationY = 0.2,
  scale = 0.9,
  isPlaying = false,
  speed = 1,
  highQuality = true,
  clippingPlanes,
  onSelectPart,
}) => {
  const groupRef = useRef<THREE.Group | null>(null);
  const tRef = useRef(0);

  useFrame((_, delta) => {
    if (isPlaying) tRef.current += delta * speed;
    if (groupRef.current && isPlaying) {
      groupRef.current.position.z = position[2] + Math.sin(tRef.current * 0.9) * 0.75;
    }
  });

  return (
    <group
      ref={groupRef}
      position={position}
      rotation={[0, rotationY, 0]}
      scale={scale}
      onClick={(e) => {
        e.stopPropagation();
        onSelectPart({
          id: "vibratory_roller",
          category: "Thiết bị",
          name: "Xe lu rung bánh thép trọng tải lớn (Vibratory Soil Compactor)",
          role: "Đầm chặt nền đất đắp / đệm cát theo từng lớp 25–30 cm đạt hệ số đầm chặt K ≥ 0.95–0.98",
          specs: "Khống chế độ ẩm đầm nén gần độ ẩm tốt nhất wopt (Thí nghiệm Proctor tiêu chuẩn/cải tiến)",
        });
      }}
    >
      {/* Heavy polished steel vibratory front drum + eccentric hub caps & scrapers */}
      <mesh position={[0, 0.56, 1.10]} rotation={[0, 0, Math.PI / 2]} castShadow>
        <cylinderGeometry args={[0.56, 0.56, 1.72, 32]} />
        <meshStandardMaterial color="#94a3b8" metalness={0.86} roughness={0.22} clippingPlanes={clippingPlanes} />
      </mesh>
      <mesh position={[0, 0.56, 1.10]} rotation={[0, 0, Math.PI / 2]}>
        <cylinderGeometry args={[0.24, 0.24, 1.84, 16]} />
        <meshStandardMaterial color="#1e293b" metalness={0.65} roughness={0.4} clippingPlanes={clippingPlanes} />
      </mesh>
      {/* Articulated front yoke arms & front/rear mud scraper bars */}
      {[-0.92, 0.92].map((yx, idx) => (
        <mesh key={idx} position={[yx, 0.58, 0.72]} castShadow>
          <boxGeometry args={[0.12, 0.26, 1.05]} />
          <meshStandardMaterial {...getPbrMaterialProps("machineryYellow", clippingPlanes, { repeat: [1, 1], highQuality })} />
        </mesh>
      ))}
      <mesh position={[0, 0.62, 0.24]} castShadow>
        <boxGeometry args={[1.94, 0.24, 0.28]} />
        <meshStandardMaterial {...getPbrMaterialProps("machineryYellow", clippingPlanes, { repeat: [1, 1], highQuality })} />
      </mesh>
      <mesh position={[0, 0.42, 1.70]}>
        <boxGeometry args={[1.76, 0.10, 0.08]} />
        <meshStandardMaterial color="#1e293b" roughness={0.7} clippingPlanes={clippingPlanes} />
      </mesh>
      {/* Articulated waist pivot & dual hydraulic steering rams */}
      <mesh position={[0, 0.68, 0.0]} castShadow>
        <cylinderGeometry args={[0.16, 0.16, 0.48, 16]} />
        <meshStandardMaterial color="#334155" metalness={0.75} roughness={0.35} clippingPlanes={clippingPlanes} />
      </mesh>
      {[-0.32, 0.32].map((sx, idx) => (
        <mesh key={idx} position={[sx, 0.68, 0.0]} rotation={[Math.PI / 2, 0, 0]}>
          <cylinderGeometry args={[0.045, 0.045, 0.65, 10]} />
          <meshStandardMaterial color="#e2e8f0" metalness={0.92} roughness={0.14} clippingPlanes={clippingPlanes} />
        </mesh>
      ))}
      {/* Rear sculpted engine hood, exhaust stack, mudguards & ROPS cab frame */}
      <mesh position={[0, 0.92, -0.78]} castShadow>
        <boxGeometry args={[1.38, 0.78, 1.48]} />
        <meshStandardMaterial {...getPbrMaterialProps("machineryYellow", clippingPlanes, { repeat: [1, 1], highQuality })} />
      </mesh>
      <mesh position={[0.35, 1.48, -1.05]} castShadow>
        <cylinderGeometry args={[0.055, 0.06, 0.56, 12]} />
        <meshStandardMaterial color="#475569" metalness={0.85} roughness={0.28} clippingPlanes={clippingPlanes} />
      </mesh>
      <group position={[0, 1.56, -0.25]}>
        <mesh position={[0, -0.35, 0]} castShadow>
          <boxGeometry args={[1.18, 0.24, 0.88]} />
          <meshStandardMaterial color="#1e293b" roughness={0.5} clippingPlanes={clippingPlanes} />
        </mesh>
        {[-0.52, 0.52].map((px) =>
          [-0.38, 0.38].map((pz) => (
            <mesh key={`${px}_${pz}`} position={[px, 0.12, pz]}>
              <boxGeometry args={[0.06, 0.82, 0.06]} />
              <meshStandardMaterial color="#1e293b" metalness={0.6} roughness={0.4} clippingPlanes={clippingPlanes} />
            </mesh>
          ))
        )}
        <mesh position={[0, 0.54, 0]} castShadow>
          <boxGeometry args={[1.26, 0.08, 1.02]} />
          <meshStandardMaterial {...getPbrMaterialProps("machineryYellow", clippingPlanes, { repeat: [1, 1], highQuality })} />
        </mesh>
      </group>
      {/* Rear lugged tractor tires with painted rims & hubs */}
      {[-0.74, 0.74].map((wx, idx) => (
        <group key={idx} position={[wx, 0.54, -0.92]}>
          <mesh rotation={[0, 0, Math.PI / 2]} castShadow>
            <cylinderGeometry args={[0.54, 0.54, 0.42, 24]} />
            <meshStandardMaterial color="#1f242a" roughness={0.88} clippingPlanes={clippingPlanes} />
          </mesh>
          <mesh rotation={[0, 0, Math.PI / 2]}>
            <cylinderGeometry args={[0.30, 0.30, 0.44, 18]} />
            <meshStandardMaterial color="#d97706" roughness={0.4} metalness={0.5} clippingPlanes={clippingPlanes} />
          </mesh>
          <mesh rotation={[0, 0, Math.PI / 2]}>
            <cylinderGeometry args={[0.13, 0.13, 0.48, 12]} />
            <meshStandardMaterial color="#334155" roughness={0.45} metalness={0.7} clippingPlanes={clippingPlanes} />
          </mesh>
        </group>
      ))}
    </group>
  );
};

/**
 * 10. Vibroflot Deep Compaction Poker Rig (Đầu đầm chấn động sâu Vibroflot & tia nước xói)
 */
export const VibroflotProbeRig: React.FC<
  CommonEquipProps & {
    probeDepth?: number;
    waterJetActive?: boolean;
  }
> = ({
  position = [0, 0, 0.5],
  rotationY = 0,
  scale = 1,
  probeDepth = 4.6,
  waterJetActive = true,
  isPlaying = false,
  speed = 1,
  highQuality = true,
  clippingPlanes,
  onSelectPart,
}) => {
  const probeRef = useRef<THREE.Group | null>(null);
  const jetRingRef = useRef<THREE.Mesh | null>(null);
  const tRef = useRef(0);

  useFrame((_, delta) => {
    if (isPlaying) tRef.current += delta * speed;
    const t = tRef.current;
    if (probeRef.current) {
      const vibX = isPlaying ? Math.sin(t * 36) * 0.045 : 0;
      const vibZ = isPlaying ? Math.cos(t * 36) * 0.045 : 0;
      const bobY = isPlaying ? Math.sin(t * 1.1) * 0.65 : 0;
      probeRef.current.position.set(vibX, -probeDepth * 0.5 + 0.85 + bobY, vibZ);
    }
    if (jetRingRef.current) {
      jetRingRef.current.scale.setScalar(1 + (isPlaying ? Math.sin(t * 12) * 0.14 : 0));
    }
  });

  return (
    <group
      position={position}
      rotation={[0, rotationY, 0]}
      scale={scale}
      onClick={(e) => {
        e.stopPropagation();
        onSelectPart({
          id: "vibroflot_poker",
          category: "Thiết bị",
          name: "Đầu rung chấn động sâu Vibroflot & Ống nối giảm chấn",
          role: "Tạo rung động lệch tâm theo phương ngang kết hợp tia nước làm lỏng cục bộ và xếp khít hạt cát rời",
          specs: "Động cơ điện/thủy lực 120–180 kW trong đầu rung; tần số 30–50 Hz; xói nước 0,4–0,8 MPa",
        });
      }}
    >
      {/* Suspension boom / spreader frame above hole */}
      <mesh position={[0, 4.95, -1.35]} rotation={[0.45, 0, 0]} castShadow>
        <boxGeometry args={[0.38, 0.42, 4.4]} />
        <meshStandardMaterial color="#ea580c" roughness={0.34} metalness={0.35} clippingPlanes={clippingPlanes} />
      </mesh>
      <mesh position={[0, 5.8, 0.0]} castShadow>
        <boxGeometry args={[0.72, 0.36, 0.72]} />
        <meshStandardMaterial color="#1e293b" metalness={0.7} roughness={0.35} clippingPlanes={clippingPlanes} />
      </mesh>
      {/* Hoist cables + high-pressure water hose */}
      <mesh position={[-0.14, 3.65, 0]} castShadow>
        <cylinderGeometry args={[0.025, 0.025, 4.4, 8]} />
        <meshStandardMaterial color="#64748b" metalness={0.85} roughness={0.28} clippingPlanes={clippingPlanes} />
      </mesh>
      <mesh position={[0.24, 3.25, 0]} castShadow>
        <cylinderGeometry args={[0.055, 0.055, 5.2, 10]} />
        <meshStandardMaterial color="#0284c7" roughness={0.45} clippingPlanes={clippingPlanes} />
      </mesh>

      {/* Vibroflot Poker Torpedo */}
      <group ref={probeRef} position={[0, -probeDepth * 0.5 + 0.85, 0]}>
        {/* Upper follower extension tube */}
        <mesh position={[0, probeDepth * 0.38, 0]} castShadow>
          <cylinderGeometry args={[0.2, 0.2, probeDepth * 0.7, 16]} />
          <meshStandardMaterial {...getPbrMaterialProps("tluBlueSteel", clippingPlanes, { highQuality })} />
        </mesh>
        {/* Vibrator body housing */}
        <mesh position={[0, -0.45, 0]} castShadow>
          <cylinderGeometry args={[0.29, 0.28, 2.35, 20]} />
          <meshStandardMaterial {...getPbrMaterialProps("machineryYellow", clippingPlanes, { highQuality })} />
        </mesh>
        {/* Longitudinal stabilizing fins */}
        {[0, Math.PI / 2, Math.PI, (3 * Math.PI) / 2].map((ang, i) => (
          <mesh key={i} position={[Math.cos(ang) * 0.29, -0.75, Math.sin(ang) * 0.29]} rotation={[0, -ang, 0]}>
            <boxGeometry args={[0.08, 1.45, 0.04]} />
            <meshStandardMaterial color="#b91c1c" metalness={0.5} roughness={0.4} clippingPlanes={clippingPlanes} />
          </mesh>
        ))}
        {/* Conical nose + active cyan water jetting fan */}
        <mesh position={[0, -1.88, 0]} castShadow>
          <coneGeometry args={[0.27, 0.55, 16]} />
          <meshStandardMaterial color="#334155" metalness={0.82} roughness={0.28} clippingPlanes={clippingPlanes} />
        </mesh>
        {waterJetActive && (
          <mesh ref={jetRingRef} position={[0, -1.75, 0]}>
            <cylinderGeometry args={[0.85, 0.35, 0.42, 20]} />
            <meshStandardMaterial
              color="#38bdf8"
              emissive="#0284c7"
              emissiveIntensity={0.4}
              transparent
              opacity={0.58}
              clippingPlanes={clippingPlanes}
            />
          </mesh>
        )}
      </group>
    </group>
  );
};

/**
 * 11. Water-Ring Vacuum Pump Station & Separator Manifold (Trạm bơm hút chân không & Bình tách khí-nước)
 */
export const VacuumPumpStation: React.FC<
  CommonEquipProps & {
    vacuumKpa?: number;
  }
> = ({ position = [-4.8, 0.04, -1.2], rotationY = 0, highQuality = true, vacuumKpa = 75, clippingPlanes, onSelectPart }) => {
  return (
    <group
      position={position}
      rotation={[0, rotationY, 0]}
      onClick={(e) => {
        e.stopPropagation();
        onSelectPart({
          id: "vacuum_pump_station",
          category: "Thiết bị",
          name: "Trạm bơm chân không vòng nước & Bình tách khí–nước",
          role: "Tạo chênh áp suất âm 70–85 kPa dưới màng kín khí kéo nước lỗ rỗng qua hệ ống lọc và PVD",
          specs: `Áp suất cài đặt: -${vacuumKpa.toFixed(0)} kPa | Công suất tiêu chuẩn 1 máy bơm 7.5–15 kW / 1.000 m² bãi`,
        });
      }}
    >
      {/* Skid base */}
      <mesh position={[0, 0.12, 0]} castShadow receiveShadow>
        <boxGeometry args={[2.5, 0.2, 1.55]} />
        <meshStandardMaterial color="#1e293b" metalness={0.65} roughness={0.45} clippingPlanes={clippingPlanes} />
      </mesh>
      {/* Vertical air/water vacuum separator tank */}
      <mesh position={[-0.65, 1.05, 0.15]} castShadow>
        <cylinderGeometry args={[0.42, 0.42, 1.7, 20]} />
        <meshStandardMaterial {...getPbrMaterialProps("tluBlueSteel", clippingPlanes, { highQuality })} />
      </mesh>
      <mesh position={[-0.65, 1.95, 0.15]}>
        <cylinderGeometry args={[0.45, 0.45, 0.12, 20]} />
        <meshStandardMaterial color="#dc2626" roughness={0.4} clippingPlanes={clippingPlanes} />
      </mesh>
      {/* Water-ring electric vacuum pump & cooling reservoir */}
      <mesh position={[0.45, 0.65, 0.15]} rotation={[0, 0, Math.PI / 2]} castShadow>
        <cylinderGeometry args={[0.32, 0.34, 1.15, 18]} />
        <meshStandardMaterial color="#0284c7" metalness={0.55} roughness={0.32} clippingPlanes={clippingPlanes} />
      </mesh>
      <mesh position={[0.55, 0.55, -0.45]} castShadow>
        <boxGeometry args={[0.95, 0.68, 0.48]} />
        <meshStandardMaterial color="#f59e0b" roughness={0.42} clippingPlanes={clippingPlanes} />
      </mesh>
      {/* Vacuum gauge box */}
      <mesh position={[-0.1, 1.48, 0.56]}>
        <cylinderGeometry args={[0.14, 0.14, 0.08, 16]} />
        <meshStandardMaterial
          color="#f8fafc"
          emissive={vacuumKpa >= 65 ? "#22c55e" : "#ef4444"}
          emissiveIntensity={0.35}
          clippingPlanes={clippingPlanes}
        />
      </mesh>
      {/* Collector suction pipe stretching toward membrane */}
      <mesh position={[1.45, 0.32, 0.3]} rotation={[0, 0, Math.PI / 2]} castShadow>
        <cylinderGeometry args={[0.09, 0.09, 1.85, 12]} />
        <meshStandardMaterial color="#0369a1" roughness={0.38} clippingPlanes={clippingPlanes} />
      </mesh>
    </group>
  );
};

/**
 * 12. Diaphragm Wall / Bentonite Trench Grab Bucket Rig (Gầu ngoạm thủy lực thi công tường Barrette / Tường hào)
 */
export const DiaphragmGrabRig: React.FC<
  CommonEquipProps & {
    grabY?: number;
    jawOpen?: number;
  }
> = ({
  position = [-2.2, 0, -2.1],
  rotationY = 0,
  scale = 0.92,
  grabY = -1.6,
  jawOpen = 0.35,
  isPlaying = false,
  speed = 1,
  highQuality = true,
  clippingPlanes,
  onSelectPart,
}) => {
  const grabRef = useRef<THREE.Group | null>(null);
  const tRef = useRef(0);

  useFrame((_, delta) => {
    if (isPlaying) tRef.current += delta * speed;
    if (grabRef.current) {
      grabRef.current.position.y = grabY + (isPlaying ? Math.sin(tRef.current * 1.4) * 1.45 : 0);
    }
  });

  return (
    <group
      position={position}
      rotation={[0, rotationY, 0]}
      scale={scale}
      onClick={(e) => {
        e.stopPropagation();
        onSelectPart({
          id: "diaphragm_grab_rig",
          category: "Thiết bị",
          name: "Máy đào Gầu ngoạm thủy lực tường Barrette / Tường hào Bentonite",
          role: "Đào panel tường vây sâu trong dung dịch giữ thành bentonite với độ thẳng đứng ≤ 1/300–1/500",
          specs: "Chiều rộng gầu tiêu chuẩn 0,6–1,2 m × dài 2,5–2,8 m; kết hợp dẫn hướng & đo nghiêng Koden",
        });
      }}
    >
      <CrawlerUndercarriage width={2.3} length={3.2} clippingPlanes={clippingPlanes} />
      {/* Upper counterweight & winch house */}
      <mesh position={[0, 1.05, -0.35]} castShadow>
        <boxGeometry args={[2.0, 1.05, 2.55]} />
        <meshStandardMaterial color="#ea580c" roughness={0.34} metalness={0.35} clippingPlanes={clippingPlanes} />
      </mesh>
      <mesh position={[0.72, 1.25, 0.55]} castShadow>
        <boxGeometry args={[0.7, 1.1, 0.95]} />
        <meshStandardMaterial color="#1e293b" transparent opacity={0.85} clippingPlanes={clippingPlanes} />
      </mesh>
      <mesh position={[0, 1.15, -1.68]} castShadow>
        <boxGeometry args={[2.05, 0.85, 0.65]} />
        <meshStandardMaterial color="#334155" metalness={0.6} roughness={0.45} clippingPlanes={clippingPlanes} />
      </mesh>
      {/* Lattice crane boom */}
      <group position={[0, 1.15, 0.72]} rotation={[0.233, 0, 0]}>
        <LatticeTrussSection
          width={0.64}
          depth={0.64}
          length={6.65}
          bays={9}
          color="#ea580c"
          clippingPlanes={clippingPlanes}
        />
      </group>
      {/* Suspended hydraulic rectangular grab guide & dual clam-shell jaws above trench */}
      <group ref={grabRef} position={[0, grabY, 2.25]}>
        <mesh position={[0, 1.85, 0]} castShadow>
          <boxGeometry args={[0.52, 2.6, 1.25]} />
          <meshStandardMaterial {...getPbrMaterialProps("machineryYellow", clippingPlanes, { highQuality })} />
        </mesh>
        {/* Two opposing articulated grab jaws */}
        {[-1, 1].map((side) => (
          <mesh
            key={side}
            position={[0, -0.25, side * (0.42 + jawOpen * 0.25)]}
            rotation={[side * jawOpen, 0, 0]}
            castShadow
          >
            <boxGeometry args={[0.68, 1.15, 0.58]} />
            <meshStandardMaterial color="#1f2937" metalness={0.78} roughness={0.35} clippingPlanes={clippingPlanes} />
          </mesh>
        ))}
      </group>
    </group>
  );
};

/**
 * 13. Inclined Ground Anchor Rotary Drill Rig & Hydraulic Hollow-Ram Stress Jack (Máy khoan neo xiên & Kích rỗng tâm)
 */
export const InclinedAnchorDrillAndJackRig: React.FC<
  CommonEquipProps & {
    angleDeg?: number;
  }
> = ({
  position = [0.2, -1.2, 0.0],
  rotationY = 0,
  angleDeg = 22,
  isPlaying = false,
  speed = 1,
  highQuality = true,
  clippingPlanes,
  onSelectPart,
}) => {
  const rodRef = useRef<THREE.Mesh | null>(null);
  useFrame((_, delta) => {
    if (rodRef.current && isPlaying) rodRef.current.rotation.y += delta * 6 * speed;
  });
  const rad = (angleDeg * Math.PI) / 180;

  return (
    <group
      position={position}
      rotation={[0, rotationY, 0]}
      onClick={(e) => {
        e.stopPropagation();
        onSelectPart({
          id: "anchor_drill_rig",
          category: "Thiết bị",
          name: "Máy khoan neo trong đất cần xiên thủy lực",
          role: "Khoan lỗ đường kính ≥ 80–150 mm góc 15°–30° xuyên qua tường vây kèm ống chống tạm giữ thành",
          specs: "Thử nghiệm 100% các neo bằng kích thủy lực lỗ rỗng tâm tới 125% tải trọng thiết kế",
        });
      }}
    >
      <CrawlerUndercarriage width={1.45} length={2.1} trackWidth={0.32} trackHeight={0.36} clippingPlanes={clippingPlanes} />
      <mesh position={[0, 0.72, 0]} castShadow>
        <boxGeometry args={[1.25, 0.65, 1.75]} />
        <meshStandardMaterial {...getPbrMaterialProps("machineryYellow", clippingPlanes, { highQuality })} />
      </mesh>
      {/* Articulated inclined drill feed mast pointing into left/back wall */}
      <group position={[-0.45, 0.95, 0]} rotation={[0, 0, Math.PI / 2 - rad]}>
        <mesh position={[0, 0.9, 0]} castShadow>
          <boxGeometry args={[0.28, 3.6, 0.34]} />
          <meshStandardMaterial color="#ea580c" roughness={0.34} metalness={0.35} clippingPlanes={clippingPlanes} />
        </mesh>
        <mesh ref={rodRef} position={[0, 0.4, 0]} castShadow>
          <cylinderGeometry args={[0.065, 0.065, 4.4, 12]} />
          <meshStandardMaterial color="#94a3b8" metalness={0.85} roughness={0.28} clippingPlanes={clippingPlanes} />
        </mesh>
      </group>
    </group>
  );
};
