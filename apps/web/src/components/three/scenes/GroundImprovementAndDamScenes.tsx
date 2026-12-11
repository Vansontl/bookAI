import React, { useEffect, useMemo, useRef } from "react";
import * as THREE from "three";
import { useFrame } from "@react-three/fiber";
import { getPbrMaterialProps } from "../textures";
import {
  EngineeringLabelPin,
  GeologicalBlock,
  LoadArrow3D,
  SiteSurfaceContext,
} from "../SiteEnvironment";
import {
  CrawlerCrane,
  GroutMixingStation,
  HydraulicExcavator,
  PVDMandrelRig,
  SoilMixingAndJetRig,
  VibratoryRoller,
} from "../EquipmentModels";
import type { GeotechSceneProps } from "../types";

/**
 * CHAPTER 1: 3-Phase Soil Microstructure Pod + Comparative Shallow vs Deep Foundations & Boussinesq Stress Bulbs
 */
export const Ch1ThreePhaseAndFoundationsScene: React.FC<GeotechSceneProps> = ({
  stageIndex,
  beforeMode,
  highQuality,
  showSoil,
  showStructure,
  showLabels,
  params,
  clippingPlanes,
  onSelectPart,
}) => {
  const e = params.void_ratio ?? 1.15;
  const wPct = params.moisture_pct ?? 38;
  const fType = Math.round(params.foundation_type ?? 4);

  // Geotechnical phase relationships (Gs = 2.68)
  const Gs = 2.68;
  const vsFrac = 1 / (1 + e);
  const sr = Math.min(1, ((wPct / 100) * Gs) / Math.max(0.2, e));
  const vwFrac = (e / (1 + e)) * sr;
  const vaFrac = Math.max(0, 1 - vsFrac - vwFrac);

  // Deterministic 3D mineral grains packed according to void_ratio `e`
  const grains = useMemo(() => {
    const list: { pos: [number, number, number]; r: number; rot: [number, number, number]; tint: string }[] = [];
    const palette = ["#c29b6b", "#a88358", "#d4b48c", "#8f7356", "#b89368"];
    const layers = 6;
    const perLayer = 7;
    const expandY = 0.72 + (e - 0.35) * 0.42;
    let idx = 0;
    for (let ly = 0; ly < layers; ly++) {
      const yBase = 0.38 + ly * 0.24 * expandY;
      if (yBase > 2.42) break;
      for (let k = 0; k < perLayer; k++) {
        const ang = (k / perLayer) * Math.PI * 2 + ly * 0.55;
        const rad = k === 0 ? 0.04 : (0.34 + ((k % 2) * 0.24)) * Math.min(1.08, 0.82 + e * 0.14);
        if (rad > 0.72) continue;
        const r = 0.125 + ((idx * 17) % 7) * 0.011;
        list.push({
          pos: [Math.cos(ang) * rad, yBase + ((k % 3) - 1) * 0.035, Math.sin(ang) * rad],
          r,
          rot: [idx * 0.7, idx * 1.1, idx * 0.4],
          tint: palette[idx % palette.length],
        });
        idx++;
      }
    }
    return list;
  }, [e]);

  const cellHeight = 2.25;
  const waterColH = Math.max(0.05, cellHeight * (vsFrac * 0.35 + vwFrac * 0.95) * sr);

  return (
    <group>
      <GeologicalBlock
        cutoutMode="front_wide"
        showSoil={showSoil}
        showLabels={showLabels}
        highQuality={highQuality}
        clippingPlanes={clippingPlanes}
        onSelectPart={onSelectPart}
        soilSpecsOverride={{
          1: {
            specs: `Hệ số rỗng e = ${e.toFixed(2)}, độ ẩm tự nhiên w = ${wPct.toFixed(0)}%, độ bão hòa Sr = ${(sr * 100).toFixed(0)}%`,
          },
        }}
      />
      <SiteSurfaceContext
        showCabin={false}
        showStockpile={false}
        tripodPos={[5.4, 0.02, -2.1]}
        highQuality={highQuality}
        clippingPlanes={clippingPlanes}
        onSelectPart={onSelectPart}
      />

      {/* LEFT POD: Interactive 3-Phase Soil Laboratory Core Specimen & Phase Bar */}
      <group
        position={[-5.0, 0.03, 0.15]}
        onClick={(eObj) => {
          eObj.stopPropagation();
          onSelectPart({
            id: "three_phase_pod",
            category: "Địa tầng",
            name: "Mô hình cấu tạo 3 pha của đất (Hạt rắn - Nước lỗ rỗng - Khí)",
            role: "Minh họa quan hệ thể tích & khối lượng giữa khung hạt khoáng vật, nước và không khí",
            specs: `e = ${e.toFixed(2)} | w = ${wPct}% | Sr = ${(sr * 100).toFixed(1)}% | Vs=${(vsFrac * 100).toFixed(0)}%, Vw=${(vwFrac * 100).toFixed(0)}%, Va=${(vaFrac * 100).toFixed(0)}%`,
          });
        }}
      >
        {/* Steel laboratory base & top platen */}
        <mesh position={[0, 0.11, 0]} castShadow>
          <cylinderGeometry args={[1.05, 1.12, 0.22, 28]} />
          <meshStandardMaterial color="#334155" metalness={0.75} roughness={0.28} clippingPlanes={clippingPlanes} />
        </mesh>
        <mesh position={[0, 2.54, 0]} castShadow>
          <torusGeometry args={[0.92, 0.06, 10, 28]} />
          <meshStandardMaterial color="#475569" metalness={0.8} roughness={0.25} clippingPlanes={clippingPlanes} />
        </mesh>
        {[0, (Math.PI * 2) / 3, (Math.PI * 4) / 3].map((a, i) => (
          <mesh key={i} position={[Math.cos(a) * 0.96, 1.32, Math.sin(a) * 0.96]}>
            <cylinderGeometry args={[0.022, 0.022, 2.45, 8]} />
            <meshStandardMaterial color="#cbd5e1" metalness={0.9} roughness={0.18} clippingPlanes={clippingPlanes} />
          </mesh>
        ))}

        {/* Mineral solid grains */}
        {grains.map((g, idx) => (
          <mesh key={idx} position={g.pos} rotation={g.rot} castShadow>
            <dodecahedronGeometry args={[g.r, 0]} />
            <meshStandardMaterial color={g.tint} roughness={0.82} metalness={0.05} clippingPlanes={clippingPlanes} />
          </mesh>
        ))}

        {/* Rising pore-water meniscus inside voids */}
        <mesh position={[0, 0.22 + waterColH * 0.5, 0]}>
          <cylinderGeometry args={[0.86, 0.86, waterColH, 24]} />
          <meshStandardMaterial
            color="#0ea5e9"
            roughness={0.15}
            metalness={0.1}
            transparent
            opacity={0.44}
            clippingPlanes={clippingPlanes}
          />
        </mesh>

        {/* Outer transparent acrylic triaxial cell cylinder */}
        <mesh position={[0, 1.34, 0]}>
          <cylinderGeometry args={[0.9, 0.9, cellHeight, 28, 1, true]} />
          <meshStandardMaterial
            color="#e0f2fe"
            roughness={0.08}
            metalness={0.25}
            transparent
            opacity={0.22}
            side={THREE.DoubleSide}
            clippingPlanes={clippingPlanes}
          />
        </mesh>

        {/* Live 3-Phase Volumetric Column Bar beside specimen */}
        <group position={[1.32, 0.22, 0]}>
          {/* Solid phase Vs */}
          <mesh position={[0, (cellHeight * vsFrac) * 0.5, 0]} castShadow>
            <boxGeometry args={[0.38, Math.max(0.04, cellHeight * vsFrac), 0.38]} />
            <meshStandardMaterial color="#b48456" roughness={0.8} clippingPlanes={clippingPlanes} />
          </mesh>
          {/* Water phase Vw */}
          {vwFrac > 0.01 && (
            <mesh position={[0, cellHeight * vsFrac + (cellHeight * vwFrac) * 0.5, 0]}>
              <boxGeometry args={[0.38, cellHeight * vwFrac, 0.38]} />
              <meshStandardMaterial color="#0284c7" transparent opacity={0.82} roughness={0.2} clippingPlanes={clippingPlanes} />
            </mesh>
          )}
          {/* Air phase Va */}
          {vaFrac > 0.01 && (
            <mesh position={[0, cellHeight * (vsFrac + vwFrac) + (cellHeight * vaFrac) * 0.5, 0]}>
              <boxGeometry args={[0.38, cellHeight * vaFrac, 0.38]} />
              <meshStandardMaterial color="#e2e8f0" transparent opacity={0.48} roughness={0.3} clippingPlanes={clippingPlanes} />
            </mesh>
          )}
        </group>

        <EngineeringLabelPin
          pos={[0, 2.88, 0]}
          text={`Ống mẫu 3 pha (e=${e.toFixed(2)}, Sr=${(sr * 100).toFixed(0)}%)`}
          show={showLabels}
          tone="highlight"
        />
      </group>

      {/* RIGHT/CENTER: Comparative Shallow & Deep Foundations */}
      {showStructure && !beforeMode && (
        <group>
          {/* 1. Isolated Stepped Spread Footing (Móng đơn BTCT) */}
          <group
            position={[-1.95, 0, 0.35]}
            onClick={(ev) => {
              ev.stopPropagation();
              onSelectPart({
                id: "footing_isolated",
                category: "Kết cấu",
                name: "1. Móng đơn BTCT dưới cột (Isolated Spread Footing)",
                role: "Truyền tải trọng cột tập trung xuống tầng đất nông có sức chịu tải khá tốt",
                specs: "Độ sâu chôn móng Df = 1.2–2.5 m; Bê tông lót dày 100 mm; Vùng bóng ứng suất nông (2B)",
              });
            }}
          >
            {/* Blinding pad */}
            <mesh position={[0, -0.52, 0]}>
              <boxGeometry args={[1.88, 0.09, 1.88]} />
              <meshStandardMaterial color="#94a3b8" roughness={0.9} clippingPlanes={clippingPlanes} />
            </mesh>
            {/* Stepped concrete base & upper step */}
            <mesh position={[0, -0.32, 0]} castShadow receiveShadow>
              <boxGeometry args={[1.72, 0.3, 1.72]} />
              <meshStandardMaterial
                {...getPbrMaterialProps("pouredConcrete", clippingPlanes, {
                  repeat: [1, 1],
                  highQuality,
                  emissive: fType === 1 ? "#0284c7" : "#000000",
                  emissiveIntensity: fType === 1 ? 0.18 : 0,
                })}
              />
            </mesh>
            <mesh position={[0, -0.05, 0]} castShadow>
              <boxGeometry args={[1.18, 0.24, 1.18]} />
              <meshStandardMaterial
                {...getPbrMaterialProps("pouredConcrete", clippingPlanes, { repeat: [1, 1], highQuality })}
              />
            </mesh>
            {/* Column pedestal & starter rebars */}
            <mesh position={[0, 0.52, 0]} castShadow>
              <boxGeometry args={[0.48, 0.92, 0.48]} />
              <meshStandardMaterial
                {...getPbrMaterialProps("pouredConcrete", clippingPlanes, { repeat: [1, 1], highQuality })}
              />
            </mesh>
            {[-0.14, 0.14].map((rx) =>
              [-0.14, 0.14].map((rz) => (
                <mesh key={`${rx}_${rz}`} position={[rx, 1.16, rz]}>
                  <cylinderGeometry args={[0.018, 0.018, 0.42, 8]} />
                  <meshStandardMaterial color="#334155" metalness={0.8} roughness={0.3} clippingPlanes={clippingPlanes} />
                </mesh>
              ))
            )}
            <LoadArrow3D from={[0, 1.95, 0]} to={[0, 1.05, 0]} color={fType === 1 ? "#ef4444" : "#f97316"} clippingPlanes={clippingPlanes} />
            {/* Boussinesq Stress Bulb Isobars */}
            {(stageIndex >= 2 || fType === 1) && (
              <group position={[0, -0.55, 0]}>
                <mesh position={[0, -0.75, 0]} scale={[0.95, 1.25, 0.95]}>
                  <sphereGeometry args={[0.68, 18, 14]} />
                  <meshStandardMaterial color="#ef4444" transparent opacity={fType === 1 ? 0.34 : 0.16} clippingPlanes={clippingPlanes} />
                </mesh>
                <mesh position={[0, -1.25, 0]} scale={[1.15, 1.55, 1.15]}>
                  <sphereGeometry args={[0.92, 18, 14]} />
                  <meshStandardMaterial color="#f59e0b" transparent opacity={fType === 1 ? 0.22 : 0.1} clippingPlanes={clippingPlanes} />
                </mesh>
              </group>
            )}
            <EngineeringLabelPin pos={[0, 2.15, 0]} text="1. Móng đơn" show={showLabels} tone={fType === 1 ? "highlight" : "default"} />
          </group>

          {/* 2. Continuous Ribbed Strip Footing (Móng băng có sườn) */}
          <group
            position={[0.35, 0, -0.15]}
            onClick={(ev) => {
              ev.stopPropagation();
              onSelectPart({
                id: "footing_strip",
                category: "Kết cấu",
                name: "2. Móng băng BTCT có dầm sườn (Continuous Strip Footing)",
                role: "Phân bố tải trọng hàng cột/tường chịu lực và giảm độ lún lệch dọc trục",
                specs: "R = qult / Fs (Bảng 1.5); Dầm móng sườn chữ T tăng độ cứng uốn dọc",
              });
            }}
          >
            <mesh position={[0, -0.35, 0]} castShadow receiveShadow>
              <boxGeometry args={[1.45, 0.26, 4.4]} />
              <meshStandardMaterial
                {...getPbrMaterialProps("pouredConcrete", clippingPlanes, {
                  repeat: [1, 3],
                  highQuality,
                  emissive: fType === 2 ? "#0284c7" : "#000000",
                  emissiveIntensity: fType === 2 ? 0.18 : 0,
                })}
              />
            </mesh>
            {/* Central longitudinal rib beam */}
            <mesh position={[0, -0.02, 0]} castShadow>
              <boxGeometry args={[0.58, 0.44, 4.32]} />
              <meshStandardMaterial
                {...getPbrMaterialProps("pouredConcrete", clippingPlanes, { repeat: [1, 3], highQuality })}
              />
            </mesh>
            {/* 3 columns along strip */}
            {[-1.55, 0, 1.55].map((cz, i) => (
              <group key={i} position={[0, 0.56, cz]}>
                <mesh castShadow>
                  <boxGeometry args={[0.42, 0.78, 0.42]} />
                  <meshStandardMaterial
                    {...getPbrMaterialProps("pouredConcrete", clippingPlanes, { repeat: [1, 1], highQuality })}
                  />
                </mesh>
                {fType === 2 && (
                  <LoadArrow3D from={[0, 1.15, 0]} to={[0, 0.45, 0]} color="#ef4444" clippingPlanes={clippingPlanes} />
                )}
              </group>
            ))}
            {fType === 2 && (
              <mesh position={[0, -1.55, 0]} rotation={[Math.PI / 2, 0, 0]} scale={[1.15, 1, 1.45]}>
                <cylinderGeometry args={[0.85, 0.85, 4.1, 18]} />
                <meshStandardMaterial color="#f97316" transparent opacity={0.26} clippingPlanes={clippingPlanes} />
              </mesh>
            )}
            <EngineeringLabelPin pos={[0, 1.65, 0]} text="2. Móng băng" show={showLabels} tone={fType === 2 ? "highlight" : "default"} />
          </group>

          {/* 3. Reinforced Concrete Mat / Raft Foundation (Móng bè BTCT + lưới thép) */}
          <group
            position={[2.55, 0, -1.25]}
            onClick={(ev) => {
              ev.stopPropagation();
              onSelectPart({
                id: "footing_mat",
                category: "Kết cấu",
                name: "3. Móng bè BTCT toàn khối (Mat / Raft Foundation)",
                role: "Mở rộng tối đa diện tích truyền tải trên nền đất yếu vừa hoặc nhà có tầng hầm chống thấm",
                specs: "Bản BTCT dày 0.6–1.5 m bố trí lưới thép 2 lớp chống uốn hai phương & chọc thủng",
              });
            }}
          >
            <mesh position={[0, -0.22, 0]} castShadow receiveShadow>
              <boxGeometry args={[2.15, 0.44, 2.35]} />
              <meshStandardMaterial
                {...getPbrMaterialProps("pouredConcrete", clippingPlanes, {
                  repeat: [2, 2],
                  highQuality,
                  emissive: fType === 3 ? "#0284c7" : "#000000",
                  emissiveIntensity: fType === 3 ? 0.18 : 0,
                })}
              />
            </mesh>
            {/* Exposed top rebar mesh strip on front corner */}
            {[-0.8, -0.4, 0, 0.4, 0.8].map((rx, idx) => (
              <mesh key={idx} position={[rx, 0.02, 0.72]} rotation={[Math.PI / 2, 0, 0]}>
                <cylinderGeometry args={[0.015, 0.015, 0.82, 6]} />
                <meshStandardMaterial color="#7f1d1d" metalness={0.75} roughness={0.35} clippingPlanes={clippingPlanes} />
              </mesh>
            ))}
            {[-0.65, 0.65].map((cx) =>
              [-0.65, 0.65].map((cz) => (
                <mesh key={`${cx}_${cz}`} position={[cx, 0.42, cz]} castShadow>
                  <boxGeometry args={[0.36, 0.84, 0.36]} />
                  <meshStandardMaterial
                    {...getPbrMaterialProps("pouredConcrete", clippingPlanes, { repeat: [1, 1], highQuality })}
                  />
                </mesh>
              ))
            )}
            <EngineeringLabelPin pos={[0, 1.35, 0]} text="3. Móng bè" show={showLabels} tone={fType === 3 ? "highlight" : "default"} />
          </group>

          {/* 4. Deep Pile Foundation (Móng cọc đài thấp xuyên tầng bùn yếu xuống đá gốc) */}
          <group
            position={[4.05, 0, 1.55]}
            onClick={(ev) => {
              ev.stopPropagation();
              onSelectPart({
                id: "footing_pile_group",
                category: "Kết cấu",
                name: "4. Móng cọc đài thấp BTCT (Deep Pile Foundation)",
                role: "Truyền tải trọng công trình xuyên qua tầng bùn sét yếu xuống tầng đá gốc chịu lực cao",
                specs: "Sức chịu tải cực hạn Qu = qp·Ap + Σ(qs·As); Độ lún rất nhỏ, độ tin cậy cao",
              });
            }}
          >
            {/* Pile Cap */}
            <mesh position={[0, -0.25, 0]} castShadow receiveShadow>
              <boxGeometry args={[2.25, 0.68, 2.25]} />
              <meshStandardMaterial
                {...getPbrMaterialProps("pouredConcrete", clippingPlanes, {
                  repeat: [1.5, 1.5],
                  highQuality,
                  emissive: fType === 4 ? "#0284c7" : "#000000",
                  emissiveIntensity: fType === 4 ? 0.2 : 0,
                })}
              />
            </mesh>
            {/* Central heavy bridge/building pier column */}
            <mesh position={[0, 0.65, 0]} castShadow>
              <boxGeometry args={[0.76, 1.15, 0.76]} />
              <meshStandardMaterial
                {...getPbrMaterialProps("pouredConcrete", clippingPlanes, { repeat: [1, 1], highQuality })}
              />
            </mesh>
            <LoadArrow3D from={[0, 2.25, 0]} to={[0, 1.26, 0]} color="#dc2626" headRadius={0.16} shaftRadius={0.06} clippingPlanes={clippingPlanes} />

            {/* 4 Deep RC Piles exposed in the front geological cutaway reaching bedrock (-5.85m) */}
            {[-0.68, 0.68].map((dx) =>
              [-0.68, 0.68].map((dz) => (
                <group key={`${dx}_${dz}`} position={[dx, -3.15, dz]}>
                  <mesh castShadow>
                    <cylinderGeometry args={[0.22, 0.22, 5.4, 18]} />
                    <meshStandardMaterial
                      {...getPbrMaterialProps("pouredConcrete", clippingPlanes, { repeat: [1, 4], highQuality })}
                    />
                  </mesh>
                  {/* Conical pile tip socketed into bedrock */}
                  <mesh position={[0, -2.82, 0]} rotation={[Math.PI, 0, 0]}>
                    <coneGeometry args={[0.22, 0.26, 18]} />
                    <meshStandardMaterial color="#475569" metalness={0.6} roughness={0.4} clippingPlanes={clippingPlanes} />
                  </mesh>
                </group>
              ))
            )}

            {/* Shaft friction qs arrows & Toe end-bearing qp arrows when highlighted or Step 3 */}
            {(fType === 4 || stageIndex >= 3) && (
              <group>
                {/* Skin friction qs arrows along front piles */}
                {[-0.68, 0.68].map((px, i) => (
                  <group key={i}>
                    <LoadArrow3D
                      from={[px - 0.34, -3.9, 0.68]}
                      to={[px - 0.34, -2.8, 0.68]}
                      color="#f59e0b"
                      shaftRadius={0.03}
                      headRadius={0.08}
                      clippingPlanes={clippingPlanes}
                    />
                    {/* End-bearing qp reaction arrow in bedrock */}
                    <LoadArrow3D
                      from={[px, -6.55, 0.68]}
                      to={[px, -5.88, 0.68]}
                      color="#10b981"
                      shaftRadius={0.045}
                      headRadius={0.12}
                      clippingPlanes={clippingPlanes}
                    />
                  </group>
                ))}
                <EngineeringLabelPin pos={[1.35, -3.4, 0.8]} text="Ma sát bên qs" show={showLabels} />
                <EngineeringLabelPin pos={[0, -6.4, 1.0]} text="Sức chống mũi qp (Đá gốc)" show={showLabels} tone="telemetry" />
              </group>
            )}

            <EngineeringLabelPin pos={[0, 2.45, 0]} text="4. Móng cọc sâu" show={showLabels} tone={fType === 4 ? "highlight" : "default"} />
          </group>
        </group>
      )}
    </group>
  );
};

/**
 * CHAPTER 2A: Compaction (Surface / Dynamic Heavy Tamper / Vibro), Sand Cushion Replacement & Sand / Bamboo Piles
 */
export const Ch2OtherSoftGroundMethodsScene: React.FC<GeotechSceneProps> = ({
  isPlaying,
  speed,
  beforeMode,
  highQuality,
  showSoil,
  showEquipment,
  showStructure,
  showLabels,
  params,
  clippingPlanes,
  onSelectPart,
}) => {
  const tech = Math.round(params.tech_index ?? 2); // 1:Mặt, 2:Nện, 3:Rung, 4:Thế nền, 5:Cọc cát, 6:Cọc tre/tràm
  const tamperRef = useRef<THREE.Group | null>(null);
  const wave1Ref = useRef<THREE.Mesh | null>(null);
  const tRef = useRef(0);

  useFrame((_, delta) => {
    if (isPlaying) tRef.current += delta * speed;
    const t = tRef.current;
    if (tamperRef.current) {
      if (tech === 2 && isPlaying) {
        const cyc = (t * 0.75) % 1;
        const h = cyc < 0.72 ? (cyc / 0.72) * 3.8 : Math.max(0, 1 - (cyc - 0.72) / 0.14) * 3.8;
        tamperRef.current.position.y = 0.25 + h;
        if (wave1Ref.current) {
          const pulse = cyc >= 0.78 ? (cyc - 0.78) / 0.22 : 0;
          wave1Ref.current.scale.setScalar(0.5 + pulse * 2.2);
          (wave1Ref.current.material as THREE.MeshStandardMaterial).opacity = pulse > 0 ? (1 - pulse) * 0.7 : 0;
        }
      } else {
        tamperRef.current.position.y = tech === 2 ? 2.4 : 1.5;
      }
    }
  });

  return (
    <group>
      <GeologicalBlock
        cutoutMode="trench_replace"
        showSoil={showSoil}
        showLabels={showLabels}
        highQuality={highQuality}
        clippingPlanes={clippingPlanes}
        onSelectPart={onSelectPart}
      />
      <SiteSurfaceContext
        highQuality={highQuality}
        clippingPlanes={clippingPlanes}
        onSelectPart={onSelectPart}
      />

      {!beforeMode && (
        <>
          {/* ZONE 1 (x = -4.5): Surface Compaction Lifts & Vibratory Roller */}
          {showStructure && (
            <mesh
              position={[-4.4, 0.16, -0.2]}
              receiveShadow
              onClick={(e) => {
                e.stopPropagation();
                onSelectPart({
                  id: "surface_compaction_pad",
                  category: "Kết cấu",
                  name: "1. Đầm chặt mặt theo từng lớp (Surface Layer Compaction)",
                  role: "Tăng dung trọng khô γd của đất đắp / lớp mặt tới K ≥ 0.95–0.98 ở độ ẩm tối ưu wopt",
                  specs: "Chiều dày rải mỗi lớp 25–30 cm; Kiểm tra độ chặt hiện trường bằng phễu rót cát / dao vòng",
                });
              }}
            >
              <boxGeometry args={[2.5, 0.3, 3.8]} />
              <meshStandardMaterial
                {...getPbrMaterialProps("siltySand", clippingPlanes, {
                  repeat: [2, 2],
                  highQuality,
                  emissive: tech === 1 ? "#f59e0b" : "#000000",
                  emissiveIntensity: tech === 1 ? 0.18 : 0,
                })}
              />
            </mesh>
          )}
          {showEquipment && (
            <VibratoryRoller
              position={[-4.4, 0.31, -0.3]}
              isPlaying={isPlaying && tech === 1}
              speed={speed}
              highQuality={highQuality}
              clippingPlanes={clippingPlanes}
              onSelectPart={onSelectPart}
            />
          )}
          <EngineeringLabelPin pos={[-4.4, 2.3, -0.3]} text="1. Lu rung đầm mặt" show={showLabels} tone={tech === 1 ? "highlight" : "default"} />

          {/* ZONE 2 & 3 (x = -1.6): Heavy Dynamic Compaction Tamper / Deep Vibroflotation */}
          {showEquipment && (
            <group>
              <CrawlerCrane
                position={[-2.2, 0, -2.0]}
                rotationY={0.18}
                hookLocalTarget={[0, 3.6, 4.15]}
                highQuality={highQuality}
                clippingPlanes={clippingPlanes}
                onSelectPart={onSelectPart}
              />
              {tech === 3 ? (
                /* Vibroflotation deep vibrator probe */
                <group
                  position={[-1.45, -0.8, 0.9]}
                  onClick={(e) => {
                    e.stopPropagation();
                    onSelectPart({
                      id: "vibroflot_probe",
                      category: "Thiết bị",
                      name: "3. Đầm dùi chấn động sâu có xối nước (Vibroflotation)",
                      role: "Rung ngang làm sắp xếp chặt hạt đất rời bão hòa kết hợp nhồi thêm cát sỏi",
                      specs: "Hiệu quả cao với cát rời đến trung bình sâu 6–18 m (hàm lượng hạt mịn < 15–20%)",
                    });
                  }}
                >
                  <mesh position={[0, 1.2, 0]} castShadow>
                    <cylinderGeometry args={[0.19, 0.17, 3.8, 16]} />
                    <meshStandardMaterial color="#0284c7" metalness={0.65} roughness={0.3} clippingPlanes={clippingPlanes} />
                  </mesh>
                  <mesh position={[0, -0.85, 0]} rotation={[Math.PI, 0, 0]}>
                    <coneGeometry args={[0.19, 0.42, 16]} />
                    <meshStandardMaterial color="#f59e0b" metalness={0.75} roughness={0.25} clippingPlanes={clippingPlanes} />
                  </mesh>
                </group>
              ) : (
                /* Heavy Circular Dynamic Compaction Tamper (15–30t) */
                <group
                  ref={tamperRef}
                  position={[-1.45, 2.2, 0.9]}
                  onClick={(e) => {
                    e.stopPropagation();
                    onSelectPart({
                      id: "heavy_tamper",
                      category: "Thiết bị",
                      name: "2. Quả đầm nện sâu trọng lượng lớn (Dynamic Compaction Tamper)",
                      role: "Thả rơi tự do quả đầm 10–40 tấn từ độ cao 10–25 m tạo sóng xung kích đầm chặt đất sâu",
                      specs: "Chiều sâu cải tạo D ≈ (0.5–0.7)·√(W·H); Cần giữ khoảng cách an toàn chấn động công trình",
                    });
                  }}
                >
                  <mesh castShadow>
                    <cylinderGeometry args={[0.68, 0.72, 0.62, 22]} />
                    <meshStandardMaterial
                      {...getPbrMaterialProps("rebarDarkSteel", clippingPlanes, { repeat: [1, 1], highQuality })}
                    />
                  </mesh>
                </group>
              )}
            </group>
          )}
          {showStructure && (
            <group position={[-1.45, 0, 0.9]}>
              {/* Tamping impact craters */}
              {[
                [0, 0],
                [-0.85, 0.75],
                [0.75, 0.75],
              ].map(([cx, cz], idx) => (
                <mesh key={idx} position={[cx, -0.08, cz]}>
                  <cylinderGeometry args={[0.55, 0.42, 0.24, 18]} />
                  <meshStandardMaterial color="#57493c" roughness={0.9} clippingPlanes={clippingPlanes} />
                </mesh>
              ))}
              {/* Radial compaction wave ring */}
              <mesh ref={wave1Ref} position={[0, -1.1, 0]} rotation={[Math.PI / 2, 0, 0]}>
                <torusGeometry args={[0.85, 0.055, 8, 24]} />
                <meshStandardMaterial
                  color="#f59e0b"
                  emissive="#f59e0b"
                  emissiveIntensity={0.5}
                  transparent
                  opacity={tech === 2 ? 0.5 : 0.15}
                  clippingPlanes={clippingPlanes}
                />
              </mesh>
            </group>
          )}
          <EngineeringLabelPin
            pos={[-1.45, 3.25, 0.9]}
            text={tech === 3 ? "3. Đầm chấn động sâu" : "2. Đầm nện sâu (W·H)"}
            show={showLabels}
            tone={tech === 2 || tech === 3 ? "highlight" : "default"}
          />

          {/* ZONE 4 (x = +0.8): Excavated Sand / Crushed-Stone Replacement Cushion */}
          {showStructure && (
            <group
              position={[0.8, -1.05, 0.1]}
              onClick={(e) => {
                e.stopPropagation();
                onSelectPart({
                  id: "sand_replacement_cushion",
                  category: "Kết cấu",
                  name: "4. Đệm cát / Đá dăm thế nền (Soil Replacement Cushion)",
                  role: "Đào bỏ hoàn toàn hoặc một phần đất yếu dưới đáy móng thay bằng cát hạt trung - to đầm chặt",
                  specs: "Áp dụng kinh tế khi chiều dày đất yếu mỏng (< 2–3 m); Phân bố giảm áp lực lên tầng yếu dưới đáy đệm",
                });
              }}
            >
              {/* White geotextile liner */}
              <mesh position={[0, -0.82, 0]}>
                <boxGeometry args={[2.95, 0.06, 3.85]} />
                <meshStandardMaterial color="#f1f5f9" roughness={0.6} clippingPlanes={clippingPlanes} />
              </mesh>
              {/* Compacted clean sand-gravel cushion */}
              <mesh position={[0, 0.12, 0]} castShadow receiveShadow>
                <boxGeometry args={[2.85, 1.82, 3.75]} />
                <meshStandardMaterial
                  {...getPbrMaterialProps("coarseGravel", clippingPlanes, {
                    repeat: [2, 2],
                    highQuality,
                    tint: "#f3cf8a",
                    emissive: tech === 4 ? "#d97706" : "#000000",
                    emissiveIntensity: tech === 4 ? 0.2 : 0,
                  })}
                />
              </mesh>
              <EngineeringLabelPin pos={[0, 1.45, 0.8]} text="4. Đệm cát thế nền" show={showLabels} tone={tech === 4 ? "highlight" : "default"} />
            </group>
          )}

          {/* ZONE 5 & 6 (x = +3.9): Sand Compaction Piles & Traditional Bamboo/Melaleuca Piles */}
          {showStructure && (
            <group position={[3.9, 0, 1.8]}>
              {/* Sand Compaction Piles (Left cluster of Zone 5) */}
              {[-0.85, -0.15].map((sx) =>
                [-0.7, 0.2, 1.1].map((sz) => (
                  <mesh
                    key={`scp_${sx}_${sz}`}
                    position={[sx, -2.05, sz]}
                    castShadow
                    onClick={(e) => {
                      e.stopPropagation();
                      onSelectPart({
                        id: "sand_compaction_pile",
                        category: "Kết cấu",
                        name: "5. Cọc cát đầm chặt (Sand Compaction Pile - SCP)",
                        role: "Nén chặt đất xung quanh (giảm hệ số rỗng e) kiêm vai trò giếng cát thoát nước cố kết",
                        specs: "Đường kính D = 400–600 mm, bố trí mạng lưới tam giác đều hoặc ô vuông",
                      });
                    }}
                  >
                    <cylinderGeometry args={[0.22, 0.22, 3.9, 16]} />
                    <meshStandardMaterial
                      {...getPbrMaterialProps("siltySand", clippingPlanes, {
                        repeat: [1, 3],
                        highQuality,
                        tint: "#fcd34d",
                        emissive: tech === 5 ? "#d97706" : "#000000",
                        emissiveIntensity: tech === 5 ? 0.22 : 0,
                      })}
                    />
                  </mesh>
                ))
              )}

              {/* Bamboo / Melaleuca Piles (Cọc tre / cọc tràm đóng dưới MNN - Right dense grid) */}
              <group
                position={[0.85, 0, 0.2]}
                onClick={(e) => {
                  e.stopPropagation();
                  onSelectPart({
                    id: "bamboo_melaleuca_piles",
                    category: "Kết cấu",
                    name: "6. Mạng cọc tre / Cọc tràm gia cố nền đất yếu bão hòa",
                    role: "Gia cường ma sát & độ chặt cục bộ nền bùn sét cho công trình tải trọng nhỏ - trung bình",
                    specs: "Mật độ 16–25 cọc/m², dài 3.5–5.0 m; Đỉnh cọc BẮT BUỘC ngập dưới mực nước ngầm để không bị mục",
                  });
                }}
              >
                {/* Leveling sand pad above groundwater */}
                <mesh position={[0, -0.95, 0]}>
                  <boxGeometry args={[1.35, 0.28, 2.05]} />
                  <meshStandardMaterial color="#eab308" roughness={0.85} clippingPlanes={clippingPlanes} />
                </mesh>
                {[-0.45, -0.15, 0.15, 0.45].map((bx) =>
                  [-0.75, -0.25, 0.25, 0.75].map((bz) => (
                    <mesh key={`bm_${bx}_${bz}`} position={[bx, -2.75, bz]} castShadow>
                      <cylinderGeometry args={[0.048, 0.032, 3.35, 8]} />
                      <meshStandardMaterial
                        color={tech === 6 ? "#a3a847" : "#7c6f46"}
                        roughness={0.78}
                        clippingPlanes={clippingPlanes}
                      />
                    </mesh>
                  ))
                )}
              </group>

              <EngineeringLabelPin
                pos={[-0.5, 0.55, 0.4]}
                text="5. Cọc cát đầm chặt"
                show={showLabels}
                tone={tech === 5 ? "highlight" : "default"}
              />
              <EngineeringLabelPin
                pos={[0.95, -0.45, 1.3]}
                text="6. Cọc tre / tràm (Dưới MNN)"
                show={showLabels}
                tone={tech === 6 ? "highlight" : "default"}
              />
            </group>
          )}
        </>
      )}
    </group>
  );
};

/**
 * CHAPTER 2B: PVD Vertical Band Drains + Sand Blanket + Preloading Surcharge & Vacuum Consolidation
 */
export const Ch2PvdPreloadingVacuumScene: React.FC<GeotechSceneProps> = ({
  stageIndex,
  isPlaying,
  speed,
  beforeMode,
  highQuality,
  showSoil,
  showEquipment,
  showStructure,
  showLabels,
  params,
  clippingPlanes,
  onSelectPart,
}) => {
  const spacing = params.spacing_m ?? 1.1; // 0.8 .. 1.6 m
  const vacuumKpa = params.vacuum_kpa ?? 75; // 0 .. 85 kPa
  const surchargeM = params.surcharge_m ?? 2.5; // 0 .. 6.0 m

  const flowGroupRef = useRef<THREE.Group | null>(null);
  const tRef = useRef(0);

  useFrame((_, delta) => {
    const dt = isPlaying ? delta * speed : delta * 0.4;
    tRef.current += dt;
    if (flowGroupRef.current) {
      flowGroupRef.current.children.forEach((child, idx) => {
        const cyc = (tRef.current * 0.85 + idx * 0.19) % 1;
        child.position.y = -3.8 + cyc * 3.95;
      });
    }
  });

  // Dynamic PVD grid coordinates responsive to spacing_m
  const pvdCoords = useMemo(() => {
    const step = Math.max(0.65, spacing * 0.95);
    const xs: number[] = [];
    const zs: number[] = [];
    for (let x = -4.2; x <= 4.25; x += step) xs.push(Number(x.toFixed(2)));
    for (let z = -1.6; z <= 3.1; z += step) zs.push(Number(z.toFixed(2)));
    return { xs, zs };
  }, [spacing]);

  // Visual consolidation settlement bowl in stages 4–5
  const settlementBowl =
    !beforeMode && stageIndex >= 4
      ? Math.min(0.52, ((surchargeM * 18 + vacuumKpa) / 220) * (stageIndex >= 5 ? 0.48 : 0.3))
      : 0;

  // Embankment scaled height (partially unloaded at Step 5)
  const rawEmbH = Math.max(0, surchargeM * 0.42);
  const embH = stageIndex === 5 ? rawEmbH * 0.38 : rawEmbH;

  return (
    <group>
      <GeologicalBlock
        cutoutMode="front_wide"
        settlementCenterDepression={settlementBowl}
        showSoil={showSoil}
        showLabels={showLabels}
        highQuality={highQuality}
        clippingPlanes={clippingPlanes}
        onSelectPart={onSelectPart}
      />
      <SiteSurfaceContext
        showStockpile={false}
        tripodPos={[5.6, 0.02, -1.9]}
        highQuality={highQuality}
        clippingPlanes={clippingPlanes}
        onSelectPart={onSelectPart}
      />

      {!beforeMode && (
        <group>
          {showStructure && (
            <>
              {/* Step 1+: Geotextile separation sheet */}
              {stageIndex >= 1 && (
                <mesh
                  position={[0, 0.03 - settlementBowl * 0.5, 0.35]}
                  receiveShadow
                  onClick={(e) => {
                    e.stopPropagation();
                    onSelectPart({
                      id: "geotextile_layer",
                      category: "Kết cấu",
                      name: "Lớp vải địa kỹ thuật phân cách & gia cường",
                      role: "Ngăn bùn sét yếu xâm nhập làm tắc tầng đệm cát và tăng ổn định trượt chân khối đắp",
                      specs: "Cường độ chịu kéo 25–100 kN/m, trải chồng mí ≥ 30–50 cm hoặc khâu nối",
                    });
                  }}
                >
                  <boxGeometry args={[10.2, 0.05, 6.4]} />
                  <meshStandardMaterial color="#e2e8f0" roughness={0.65} clippingPlanes={clippingPlanes} />
                </mesh>
              )}

              {/* Step 2+: Clean Sand Horizontal Drainage Blanket */}
              {stageIndex >= 2 && (
                <mesh
                  position={[0, 0.28 - settlementBowl * 0.5, 0.35]}
                  castShadow
                  receiveShadow
                  onClick={(e) => {
                    e.stopPropagation();
                    onSelectPart({
                      id: "sand_drainage_blanket",
                      category: "Kết cấu",
                      name: "Tầng đệm cát sạch thoát nước ngang (Sand Drainage Blanket)",
                      role: "Thu nhận nước lỗ rỗng từ đầu bấc thấm PVD dẫn ra rãnh biên hoặc máy bơm chân không",
                      specs: "Chiều dày 0.5–0.8 m, cát hạt trung - thô sạch (hàm lượng bùn sét < 3–5%, k ≥ 1×10⁻³ cm/s)",
                    });
                  }}
                >
                  <boxGeometry args={[9.9, 0.46, 6.1]} />
                  <meshStandardMaterial
                    {...getPbrMaterialProps("siltySand", clippingPlanes, {
                      repeat: [4, 3],
                      highQuality,
                      tint: "#facc15",
                    })}
                  />
                </mesh>
              )}

              {/* Step 3+: Parameter-Responsive Grid of Vertical PVD Band Drains */}
              {stageIndex >= 3 && (
                <group
                  onClick={(e) => {
                    e.stopPropagation();
                    onSelectPart({
                      id: "pvd_grid",
                      category: "Kết cấu",
                      name: "Mạng lưới bấc thấm đứng PVD (Prefabricated Vertical Drains)",
                      role: "Chuyển dòng thấm cố kết đứng đường dài sang thấm hướng kính đường ngắn theo lời giải Barron",
                      specs: `Tiết diện 100×4 mm; Bước lưới hiện tại S = ${spacing.toFixed(2)} m; Đầu bấc neo gập trong đệm cát 20–25 cm`,
                    });
                  }}
                >
                  {pvdCoords.xs.map((x) =>
                    pvdCoords.zs.map((z) => (
                      <group key={`${x}_${z}`} position={[x, -2.15, z]}>
                        {/* White filter jacket */}
                        <mesh castShadow>
                          <boxGeometry args={[0.13, 4.9, 0.032]} />
                          <meshStandardMaterial color="#f8fafc" roughness={0.5} clippingPlanes={clippingPlanes} />
                        </mesh>
                        {/* Corrugated blue polypropylene drainage core */}
                        <mesh>
                          <boxGeometry args={[0.075, 4.92, 0.04]} />
                          <meshStandardMaterial color="#0284c7" roughness={0.35} clippingPlanes={clippingPlanes} />
                        </mesh>
                      </group>
                    ))
                  )}
                  <EngineeringLabelPin
                    pos={[-3.4, -2.4, 3.05]}
                    text={`Lưới bấc thấm PVD (S=${spacing.toFixed(2)}m)`}
                    show={showLabels}
                  />
                </group>
              )}

              {/* Step 4+: Perforated Collector Pipes + Vacuum Membrane + Terraced Surcharge Embankment */}
              {stageIndex >= 4 && (
                <group>
                  {/* Perforated horizontal collector pipes inside sand blanket */}
                  {[-0.6, 1.2].map((pz, i) => (
                    <mesh key={i} position={[0, 0.36 - settlementBowl * 0.5, pz]} rotation={[0, 0, Math.PI / 2]}>
                      <cylinderGeometry args={[0.075, 0.075, 9.2, 12]} />
                      <meshStandardMaterial color="#0369a1" roughness={0.4} metalness={0.3} clippingPlanes={clippingPlanes} />
                    </mesh>
                  ))}

                  {/* Airtight Vacuum Geomembrane + Vacuum Pumps (when vacuum_kpa > 5) */}
                  {vacuumKpa > 5 && (
                    <group
                      onClick={(e) => {
                        e.stopPropagation();
                        onSelectPart({
                          id: "vacuum_membrane",
                          category: "Kết cấu",
                          name: "Màng kín khí PVC/HDPE & Hệ thống bơm hút chân không",
                          role: "Tạo áp suất âm đẳng hướng tăng ứng suất hữu hiệu mà không gây mất ổn định trượt mái dốc",
                          specs: `Áp suất chân không duy trì dưới màng: -${vacuumKpa.toFixed(0)} kPa; Mép màng chôn sâu vào rãnh bùn sét kín khí`,
                        });
                      }}
                    >
                      <mesh position={[0, 0.54 - settlementBowl * 0.5, 0.35]}>
                        <boxGeometry args={[9.5, 0.055, 5.8]} />
                        <meshStandardMaterial
                          color="#38bdf8"
                          roughness={0.22}
                          metalness={0.15}
                          transparent
                          opacity={0.58}
                          clippingPlanes={clippingPlanes}
                        />
                      </mesh>
                      {/* Vacuum Jet Pumps along edge */}
                      {[-2.4, 2.4].map((px, i) => (
                        <group key={i} position={[px, 0.72, -2.2]}>
                          <mesh castShadow>
                            <boxGeometry args={[0.68, 0.48, 0.5]} />
                            <meshStandardMaterial
                              {...getPbrMaterialProps("tluBlueSteel", clippingPlanes, { repeat: [1, 1], highQuality })}
                            />
                          </mesh>
                          <mesh position={[0, 0.34, 0]}>
                            <cylinderGeometry args={[0.09, 0.09, 0.24, 12]} />
                            <meshStandardMaterial color="#eab308" roughness={0.35} clippingPlanes={clippingPlanes} />
                          </mesh>
                        </group>
                      ))}
                    </group>
                  )}

                  {/* Terraced Trapezoidal Earth Surcharge Embankment (responsive to surcharge_m) */}
                  {embH > 0.05 && (
                    <group
                      position={[0, 0.55 - settlementBowl * 0.5, 0.35]}
                      onClick={(e) => {
                        e.stopPropagation();
                        onSelectPart({
                          id: "surcharge_embankment",
                          category: "Kết cấu",
                          name: "Khối đất đắp gia tải trước phân cơ (Terraced Surcharge Embankment)",
                          role: "Gia tăng ứng suất tổng Δσ thúc đẩy thoát nước lỗ rỗng đạt độ cố kết thiết kế U ≥ 90%",
                          specs: `Chiều cao đắp H = ${surchargeM.toFixed(1)} m (Δp ≈ ${(surchargeM * 18).toFixed(0)} kPa); Đắp từng lớp kiểm soát tốc độ lún ≤ 10–15 mm/ngày`,
                        });
                      }}
                    >
                      {/* Lower terrace lift */}
                      <mesh position={[0, embH * 0.28, 0]} castShadow receiveShadow>
                        <boxGeometry args={[8.6, embH * 0.56, 5.1]} />
                        <meshStandardMaterial
                          {...getPbrMaterialProps("topsoil", clippingPlanes, { repeat: [3, 2], highQuality })}
                        />
                      </mesh>
                      {/* Upper terrace lift */}
                      <mesh position={[0, embH * 0.76, 0]} castShadow receiveShadow>
                        <boxGeometry args={[6.9, embH * 0.48, 3.9]} />
                        <meshStandardMaterial
                          {...getPbrMaterialProps("siltySand", clippingPlanes, { repeat: [3, 2], highQuality })}
                        />
                      </mesh>
                    </group>
                  )}

                  {/* Animated Pore-Water Upward Drainage Particles along front PVD strips */}
                  <group ref={flowGroupRef}>
                    {pvdCoords.xs.slice(0, 6).map((x, idx) => (
                      <mesh key={idx} position={[x, -2.0, pvdCoords.zs[pvdCoords.zs.length - 1] ?? 1.8]}>
                        <sphereGeometry args={[0.075, 10, 10]} />
                        <meshStandardMaterial
                          color="#38bdf8"
                          emissive="#0284c7"
                          emissiveIntensity={0.6}
                          clippingPlanes={clippingPlanes}
                        />
                      </mesh>
                    ))}
                  </group>

                  {/* Settlement Plate & Standpipe Piezometer Monitoring Posts */}
                  {[-4.4, 4.4].map((sx, idx) => (
                    <group
                      key={idx}
                      position={[sx, 0.5, 2.2]}
                      onClick={(e) => {
                        e.stopPropagation();
                        onSelectPart({
                          id: `settlement_plate_${idx}`,
                          category: "Quan trắc",
                          name: "Bàn đo lún mặt & Cọc quan trắc chuyển vị ngang biên đắp",
                          role: "Theo dõi đường cong lún theo thời gian (Phương pháp Asaoka) để quyết định thời điểm dỡ tải",
                          specs: `Độ lún cố kết mô phỏng hiện tại: ${(settlementBowl * 100).toFixed(0)} cm`,
                        });
                      }}
                    >
                      <mesh position={[0, 0.55, 0]}>
                        <cylinderGeometry args={[0.028, 0.028, 1.5, 8]} />
                        <meshStandardMaterial color="#ef4444" roughness={0.4} clippingPlanes={clippingPlanes} />
                      </mesh>
                      <mesh position={[0, 1.3, 0]}>
                        <boxGeometry args={[0.24, 0.16, 0.04]} />
                        <meshStandardMaterial color="#fef08a" roughness={0.4} clippingPlanes={clippingPlanes} />
                      </mesh>
                    </group>
                  ))}

                  <EngineeringLabelPin
                    pos={[0, 0.9 + embH, 0.35]}
                    text={
                      stageIndex === 5
                        ? "Đã cố kết U≥90% & Dỡ tải thừa"
                        : `Gia tải ${surchargeM.toFixed(1)}m + Chân không -${vacuumKpa.toFixed(0)}kPa`
                    }
                    show={showLabels}
                    tone="highlight"
                  />
                </group>
              )}
            </>
          )}

          {/* PVD Mandrel Stitcher Rig active on site during stages 1–3 */}
          {showEquipment && stageIndex <= 3 && (
            <group>
              <PVDMandrelRig
                position={[-3.2, 0.48, -1.35]}
                isPlaying={isPlaying && stageIndex === 3}
                speed={speed}
                highQuality={highQuality}
                clippingPlanes={clippingPlanes}
                onSelectPart={onSelectPart}
              />
              <EngineeringLabelPin pos={[-3.2, 7.2, 0.4]} text="Máy cắm bấc thấm trục thoi" show={showLabels} />
            </group>
          )}
        </group>
      )}
    </group>
  );
};

/**
 * CHAPTER 2C: Side-by-Side Deep Soil Mixing (CDM Multi-Auger) vs High-Pressure Jet Grouting (1/2/3-Phase)
 */
export const Ch2SoilCementDsmVsJetScene: React.FC<GeotechSceneProps> = ({
  stageIndex,
  isPlaying,
  speed,
  beforeMode,
  highQuality,
  showSoil,
  showEquipment,
  showStructure,
  showLabels,
  params,
  clippingPlanes,
  onSelectPart,
}) => {
  const methodMode = Math.round(params.method_mode ?? 1); // 1:CDM, 2:Jet-S, 3:Jet-D, 4:Jet-T
  const diameter = params.diameter_m ?? 0.8; // 0.5 .. 2.5 m
  const jetPhases: 1 | 2 | 3 = methodMode === 4 ? 3 : methodMode === 3 ? 2 : 1;
  const jetRadius = Math.max(0.28, diameter * 0.48);
  const dsmRadius = Math.max(0.3, Math.min(0.58, diameter * 0.42));

  return (
    <group>
      <GeologicalBlock
        cutoutMode="front_wide"
        showSoil={showSoil}
        showLabels={showLabels}
        highQuality={highQuality}
        clippingPlanes={clippingPlanes}
        onSelectPart={onSelectPart}
      />
      <SiteSurfaceContext
        showStockpile={false}
        tripodPos={[5.6, 0.02, -1.9]}
        highQuality={highQuality}
        clippingPlanes={clippingPlanes}
        onSelectPart={onSelectPart}
      />

      {!beforeMode && (
        <group>
          {/* Rear Bulk Cement Silo & Grout Mixing Plant */}
          {showEquipment && (
            <group>
              <group
                position={[0, 0.02, -3.55]}
                onClick={(e) => {
                  e.stopPropagation();
                  onSelectPart({
                    id: "cement_silo",
                    category: "Thiết bị",
                    name: "Silo chứa xi măng rời & Trạm cân định lượng tự động",
                    role: "Cấp xi măng chính xác theo hàm lượng thiết kế (120–300 kg/m³ đất xử lý)",
                    specs: "Kết nối trực tiếp trạm trộn vữa cao tốc kiểm soát lưu lượng qua lưu lượng kế điện từ",
                  });
                }}
              >
                {[
                  [-0.45, -0.45],
                  [0.45, -0.45],
                  [-0.45, 0.45],
                  [0.45, 0.45],
                ].map(([lx, lz], idx) => (
                  <mesh key={idx} position={[lx, 0.7, lz]} castShadow>
                    <cylinderGeometry args={[0.05, 0.05, 1.4, 8]} />
                    <meshStandardMaterial color="#334155" metalness={0.7} roughness={0.4} clippingPlanes={clippingPlanes} />
                  </mesh>
                ))}
                <mesh position={[0, 1.45, 0]} rotation={[Math.PI, 0, 0]} castShadow>
                  <coneGeometry args={[0.72, 0.75, 20]} />
                  <meshStandardMaterial color="#cbd5e1" metalness={0.4} roughness={0.45} clippingPlanes={clippingPlanes} />
                </mesh>
                <mesh position={[0, 2.95, 0]} castShadow>
                  <cylinderGeometry args={[0.72, 0.72, 2.3, 20]} />
                  <meshStandardMaterial
                    {...getPbrMaterialProps("tluBlueSteel", clippingPlanes, { repeat: [2, 1], highQuality })}
                  />
                </mesh>
              </group>

              <GroutMixingStation
                position={[1.85, 0.02, -3.35]}
                hoseTargetWorldOffset={[0.65, 0.25, 1.4]}
                highQuality={highQuality}
                clippingPlanes={clippingPlanes}
                onSelectPart={onSelectPart}
              />
            </group>
          )}

          {/* LEFT SIDE: Deep Soil Mixing (CDM / DSM Overlapping Secant Columns) */}
          <group>
            {showEquipment && (
              <SoilMixingAndJetRig
                position={[-2.6, 0, -0.35]}
                mode="dsm"
                isPlaying={isPlaying && (methodMode === 1 || stageIndex >= 2)}
                speed={speed}
                highQuality={highQuality}
                clippingPlanes={clippingPlanes}
                onSelectPart={onSelectPart}
              />
            )}

            {showStructure && stageIndex >= 2 && (
              <group
                onClick={(e) => {
                  e.stopPropagation();
                  onSelectPart({
                    id: "dsm_secant_columns",
                    category: "Kết cấu",
                    name: "Hàng cọc xi măng đất khoan trộn sâu cơ học (CDM / DSM Columns)",
                    role: "Tạo trụ/tường xi măng đất giao nhau đều đặn giảm lún và tăng sức kháng cắt nền sét yếu",
                    specs: "Đường kính đơn 0.6–1.2 m, ít bùn thải trào lên mặt đất, cường độ nén 28 ngày qu = 0.8–2.5 MPa",
                  });
                }}
              >
                {/* Secant twin-column pairs exposed in front geological bench */}
                {[
                  [-3.55, 1.75],
                  [-3.12, 1.75],
                  [-2.35, 1.75],
                  [-1.92, 1.75],
                  [-2.82, 1.15],
                  [-2.38, 1.15],
                ].map(([cx, cz], idx) => {
                  const colH = stageIndex === 2 ? 2.4 : 4.8;
                  return (
                    <mesh key={idx} position={[cx, -colH * 0.5 - 0.1, cz]} castShadow receiveShadow>
                      <cylinderGeometry args={[dsmRadius, dsmRadius, colH, 20]} />
                      <meshStandardMaterial
                        {...getPbrMaterialProps("soilcrete", clippingPlanes, {
                          repeat: [1, 3],
                          highQuality,
                          emissive: methodMode === 1 ? "#ea580c" : "#000000",
                          emissiveIntensity: methodMode === 1 ? 0.16 : 0,
                        })}
                      />
                    </mesh>
                  );
                })}
              </group>
            )}
            <EngineeringLabelPin
              pos={[-2.6, 7.05, 1.55]}
              text="Khoan trộn sâu cơ học (CDM)"
              show={showLabels}
              tone={methodMode === 1 ? "highlight" : "default"}
            />
          </group>

          {/* RIGHT SIDE: High-Pressure Jet Grouting (1 / 2 / 3-Phase Large-Diameter Columns) */}
          <group>
            {showEquipment && (
              <SoilMixingAndJetRig
                position={[2.45, 0, -0.35]}
                mode="jet"
                jetPhases={jetPhases}
                sprayRadius={jetRadius}
                activeJet={stageIndex === 2 || stageIndex === 3}
                isPlaying={isPlaying}
                speed={speed}
                highQuality={highQuality}
                clippingPlanes={clippingPlanes}
                onSelectPart={onSelectPart}
              />
            )}

            {showStructure && stageIndex >= 3 && (
              <group
                onClick={(e) => {
                  e.stopPropagation();
                  onSelectPart({
                    id: "jet_grout_columns",
                    category: "Kết cấu",
                    name: `Trụ xi măng đất phụt cao áp Jet Grouting (${jetPhases} pha)`,
                    role: "Tạo trụ đường kính lớn ngay cả trong không gian hẹp, dưới đáy móng cũ hoặc bịt khe cọc",
                    specs: `Đường kính mô phỏng D = ${diameter.toFixed(2)} m; Áp lực tia cắt 20–45 MPa; Có dòng bùn thải hồi lưu miệng lỗ`,
                  });
                }}
              >
                {[
                  [1.45, 1.85],
                  [3.35, 1.85],
                  ...(stageIndex >= 4 ? [[2.45, 1.55]] : []),
                ].map(([cx, cz], idx) => (
                  <mesh key={idx} position={[cx, -2.55, cz]} castShadow receiveShadow>
                    <cylinderGeometry args={[jetRadius, jetRadius * 0.96, 4.9, 24]} />
                    <meshStandardMaterial
                      {...getPbrMaterialProps("soilcrete", clippingPlanes, {
                        repeat: [2, 3],
                        highQuality,
                        tint: "#d6dce2",
                        emissive: methodMode >= 2 ? "#0284c7" : "#000000",
                        emissiveIntensity: methodMode >= 2 ? 0.18 : 0,
                      })}
                    />
                  </mesh>
                ))}

                {/* Step 4 QC Core Sample Specimen on surface */}
                {stageIndex >= 4 && (
                  <group
                    position={[4.2, 0.28, 0.5]}
                    onClick={(e) => {
                      e.stopPropagation();
                      onSelectPart({
                        id: "soilcrete_core_sample",
                        category: "Quan trắc",
                        name: "Mẫu khoan lõi trụ xi măng đất (Core Drilling QC Sample)",
                        role: "Kiểm tra tính liên tục thân trụ và nén đơn trục xác định cường độ qu tuổi 28 ngày",
                        specs: "Tỷ lệ thu hồi lõi RCR ≥ 85–90%, cường độ đạt thiết kế theo loại đất nền",
                      });
                    }}
                  >
                    <mesh rotation={[0, 0, Math.PI / 2]} castShadow>
                      <cylinderGeometry args={[0.09, 0.09, 0.85, 14]} />
                      <meshStandardMaterial
                        {...getPbrMaterialProps("soilcrete", clippingPlanes, { repeat: [1, 1], highQuality })}
                      />
                    </mesh>
                  </group>
                )}
              </group>
            )}

            <EngineeringLabelPin
              pos={[2.45, 7.05, 1.55]}
              text={`Jet Grouting ${jetPhases} pha (D=${diameter.toFixed(1)}m)`}
              show={showLabels}
              tone={methodMode >= 2 ? "highlight" : "default"}
            />
          </group>
        </group>
      )}
    </group>
  );
};

/**
 * CHAPTER 3: Concrete Gravity Dam Grout Curtain + Seepage/Uplift + Enlarged Tube-à-Manchette & Double Packer Detail Pod
 */
export const Ch3GroutCurtainSleevePipeScene: React.FC<GeotechSceneProps> = ({
  stageIndex,
  isPlaying,
  speed,
  beforeMode,
  highQuality,
  showSoil,
  showEquipment,
  showStructure,
  showLabels,
  params,
  clippingPlanes,
  onSelectPart,
}) => {
  const curtainMode = Math.round(params.curtain_mode ?? 1); // 1:Đá nứt nẻ, 2:Ống măng séc, 3:Tường hào Bentonite
  const rawProgress = params.grout_progress ?? 100;
  const effectiveClosure =
    beforeMode || stageIndex === 1 ? 0 : stageIndex === 2 ? Math.min(35, rawProgress) : rawProgress;
  const closureRatio = effectiveClosure / 100;

  const seepageRef = useRef<THREE.Group | null>(null);
  const tRef = useRef(0);

  // Build trapezoidal concrete gravity dam geometry
  const damGeom = useMemo(() => {
    const shape = new THREE.Shape();
    shape.moveTo(-2.75, 0); // upstream heel
    shape.lineTo(-2.75, 3.1); // upstream vertical face
    shape.lineTo(-1.85, 3.1); // crest width
    shape.lineTo(0.55, 0.42); // downstream spillway slope
    shape.lineTo(1.85, 0.35); // stilling apron
    shape.lineTo(1.85, 0); // downstream toe
    shape.closePath();

    // Internal inspection & grouting gallery hole!
    const gallery = new THREE.Path();
    gallery.moveTo(-2.45, 0.32);
    gallery.lineTo(-2.0, 0.32);
    gallery.lineTo(-2.0, 0.88);
    gallery.absarc(-2.225, 0.88, 0.225, 0, Math.PI, false);
    gallery.closePath();
    shape.holes.push(gallery);

    const g = new THREE.ExtrudeGeometry(shape, {
      depth: 7.4,
      bevelEnabled: false,
    });
    g.translate(0, 0, -4.7);
    return g;
  }, []);

  useEffect(() => {
    return () => damGeom.dispose();
  }, [damGeom]);

  useFrame((_, delta) => {
    const flowVel = (1.35 - closureRatio * 0.92) * (isPlaying ? speed : 0.45);
    tRef.current += delta * flowVel;
    if (seepageRef.current) {
      seepageRef.current.children.forEach((child, idx) => {
        const u = (tRef.current * 0.42 + idx * 0.125) % 1;
        // Streamline from upstream (-4.5, -0.4) -> dip under curtain (-2.3, dipY) -> downstream (+1.9, -0.3)
        const x = -4.6 + u * 6.8;
        const dipDepth = 1.25 + closureRatio * 4.35;
        const bell = Math.exp(-Math.pow((x + 2.25) / 1.45, 2));
        const y = -0.55 - bell * dipDepth;
        child.position.set(x, y, 1.35 + (idx % 2) * 0.55);
      });
    }
  });

  return (
    <group>
      <GeologicalBlock
        cutoutMode="front_curtain"
        alluvialGravelLayer={true}
        groundwaterY={-0.65}
        showSoil={showSoil}
        showLabels={showLabels}
        highQuality={highQuality}
        clippingPlanes={clippingPlanes}
        onSelectPart={onSelectPart}
      />
      <SiteSurfaceContext
        variant="dam"
        highQuality={highQuality}
        clippingPlanes={clippingPlanes}
        onSelectPart={onSelectPart}
      />

      {showStructure && (
        <group>
          {/* Concrete Gravity Dam with Internal Grouting Gallery */}
          <mesh
            geometry={damGeom}
            castShadow
            receiveShadow
            onClick={(e) => {
              e.stopPropagation();
              onSelectPart({
                id: "gravity_dam_body",
                category: "Kết cấu",
                name: "Đập bê tông trọng lực & Hành lang khoan phụt thu nước",
                role: "Dâng nước thượng lưu H₁; Hành lang chân thượng lưu phục vụ khoan phụt màn chống thấm & giảm áp",
                specs: "Chiều dày màn yêu cầu T ≥ H₁ / Jcp; Bố trí lỗ thoát nước hạ lưu sau màn chống thấm",
              });
            }}
          >
            <meshStandardMaterial
              {...getPbrMaterialProps("pouredConcrete", clippingPlanes, { repeat: [0.35, 0.35], highQuality })}
            />
          </mesh>

          {/* Upstream Impounded Reservoir Water */}
          <mesh
            position={[-4.95, 1.25, -1.0]}
            onClick={(e) => {
              e.stopPropagation();
              onSelectPart({
                id: "upstream_reservoir",
                category: "Địa tầng",
                name: "Hồ chứa thượng lưu (Cột nước áp lực H₁)",
                role: "Tạo chênh lệch cột nước ΔH gây dòng thấm ngầm và áp lực đẩy ngược dưới đáy đập",
                specs: `Mức độ khép kín màn chống thấm hiện tại: ${effectiveClosure.toFixed(0)}%`,
              });
            }}
          >
            <boxGeometry args={[4.4, 2.45, 7.35]} />
            <meshStandardMaterial
              {...getPbrMaterialProps("waterSurface", clippingPlanes, { opacity: 0.62, repeat: [3, 3], highQuality })}
            />
          </mesh>

          {/* Downstream Tailwater */}
          <mesh position={[2.35, 0.16, -1.0]}>
            <boxGeometry args={[2.1, 0.3, 7.35]} />
            <meshStandardMaterial
              {...getPbrMaterialProps("waterSurface", clippingPlanes, { opacity: 0.5, repeat: [2, 2], highQuality })}
            />
          </mesh>

          {/* Uplift Pressure Diagram under Dam Base (Biểu đồ áp lực đẩy ngược) */}
          <group
            position={[0, 0.05, 2.75]}
            onClick={(e) => {
              e.stopPropagation();
              onSelectPart({
                id: "uplift_diagram",
                category: "Quan trắc",
                name: "Biểu đồ áp lực thấm đẩy ngược dưới đáy đập (Uplift Pressure)",
                role:
                  closureRatio > 0.4
                    ? "Màn chống thấm làm sụt giảm mạnh cột nước áp lực ngay sau trục màn, tăng ổn định trượt & lật đập"
                    : "TRƯỚC XỬ LÝ: Áp lực đẩy ngược phân bố tuyến tính rất lớn suốt chiều rộng đáy đập!",
                specs: "Kết hợp màn chống thấm thượng lưu + hàng giếng thoát nước giảm áp hạ lưu",
              });
            }}
          >
            {[-2.55, -2.05, -1.45, -0.85, -0.25, 0.35, 0.95].map((ux, idx) => {
              const fracDown = (ux + 2.65) / 4.2;
              const headBefore = 1.65 * (1 - fracDown * 0.82);
              const headAfter =
                ux < -2.2 ? headBefore : headBefore * (1 - closureRatio * 0.68);
              return (
                <LoadArrow3D
                  key={idx}
                  from={[ux, -headAfter - 0.15, 0]}
                  to={[ux, -0.02, 0]}
                  color={closureRatio > 0.5 ? "#10b981" : "#ef4444"}
                  shaftRadius={0.035}
                  headRadius={0.09}
                  clippingPlanes={clippingPlanes}
                />
              );
            })}
          </group>

          {/* Animated Seepage Streamline Particles */}
          <group ref={seepageRef}>
            {Array.from({ length: 9 }).map((_, idx) => (
              <mesh key={idx} position={[-3 + idx * 0.6, -1.2, 1.5]}>
                <sphereGeometry args={[0.09, 10, 10]} />
                <meshStandardMaterial
                  color={closureRatio < 0.3 ? "#fb7185" : "#38bdf8"}
                  emissive={closureRatio < 0.3 ? "#e11d48" : "#0284c7"}
                  emissiveIntensity={0.65}
                  clippingPlanes={clippingPlanes}
                />
              </mesh>
            ))}
          </group>

          {/* Downstream Sand-Boil / Piping Warning when untreated */}
          {closureRatio < 0.25 && (
            <group position={[2.15, 0.25, 1.45]}>
              <mesh>
                <coneGeometry args={[0.36, 0.28, 16]} />
                <meshStandardMaterial color="#d97706" roughness={0.8} clippingPlanes={clippingPlanes} />
              </mesh>
              <EngineeringLabelPin
                pos={[0, 0.55, 0]}
                text="Nguy cơ xói ngầm / Sủi mạch hạ lưu!"
                show={showLabels}
                tone="warning"
              />
            </group>
          )}

          {/* UNDERGROUND CUTOFF CURTAIN (Responsive to curtain_mode 1, 2, 3 & closureRatio) */}
          {closureRatio > 0.02 && (
            <group position={[-2.25, 0, 0]}>
              {curtainMode === 3 ? (
                /* Mode 3: Continuous Cement-Bentonite Diaphragm Cutoff Wall */
                <mesh
                  position={[0, -2.95 * Math.max(0.35, closureRatio), -0.9]}
                  castShadow
                  onClick={(e) => {
                    e.stopPropagation();
                    onSelectPart({
                      id: "bentonite_cutoff_trench",
                      category: "Kết cấu",
                      name: "Tường hào chống thấm Xi măng - Bentonite / Bê tông dẻo",
                      role: "Tường vây liên tục cắt qua toàn bộ tầng cuội sỏi bồi tích, ngàm vào đá gốc 0.5–1.0 m",
                      specs: "Chiều dày hào 0.6–1.2 m, hệ số thấm k ≤ 1×10⁻⁷ cm/s, biến dạng dẻo tương thích nền đập",
                    });
                  }}
                >
                  <boxGeometry args={[0.68, 5.9 * Math.max(0.35, closureRatio), 7.2]} />
                  <meshStandardMaterial
                    {...getPbrMaterialProps("bentoniteSlurry", clippingPlanes, {
                      repeat: [2, 3],
                      highQuality,
                      opacity: 0.94,
                    })}
                  />
                </mesh>
              ) : (
                /* Mode 1 (Fractured Rock Grout Curtain) or Mode 2 (Alluvial Sleeve-Pipe Grout Bulbs) */
                <group
                  onClick={(e) => {
                    e.stopPropagation();
                    onSelectPart(
                      curtainMode === 2
                        ? {
                            id: "sleeve_pipe_curtain",
                            category: "Kết cấu",
                            name: "Màn khoan phụt ống măng séc trong tầng cát cuội sỏi",
                            role: "Phụt vữa nhiều đợt kiểm soát từng phân đoạn 33–50 cm lấp kín lỗ rỗng cuội sỏi",
                            specs: "Áp lực phụt cát sỏi 0.2–0.5 MPa dưới tầng phản áp; Kiểm tra thấm hiện trường sau phụt",
                          }
                        : {
                            id: "rock_grout_curtain",
                            category: "Kết cấu",
                            name: "Màn khoan phụt xi măng lấp nhét khe nứt đá gốc",
                            role: "Bơm ép vữa xi măng vào mạng lưới khe nứt đá dưới chân thượng lưu giảm lượng thấm < 3–5 Lu",
                            specs: "Thi công theo nguyên tắc chia đôi khoảng cách (Hàng lỗ chính -> Lỗ phụ cấp I, cấp II); Thí nghiệm ép nước Lugeon",
                          }
                    );
                  }}
                >
                  {[-3.4, -2.2, -1.0, 0.2, 1.4, 2.5].map((cz, idx) => {
                    const depth = 5.8 * Math.max(0.3, closureRatio);
                    return (
                      <group key={idx} position={[idx % 2 === 0 ? -0.14 : 0.16, -depth * 0.5, cz]}>
                        <mesh rotation={[0, 0, curtainMode === 1 ? -0.08 : 0]} castShadow>
                          <cylinderGeometry args={[0.32, 0.28, depth, 16]} />
                          <meshStandardMaterial
                            color={curtainMode === 2 ? "#0d9488" : "#10b981"}
                            roughness={0.52}
                            metalness={0.12}
                            transparent
                            opacity={0.9}
                            clippingPlanes={clippingPlanes}
                          />
                        </mesh>
                        {/* Alluvial grout bulbs (Mode 2) or grouted rock fissure wings (Mode 1) */}
                        {curtainMode === 2
                          ? [-1.6, -0.4, 0.8].map((by, bIdx) => (
                              <mesh key={bIdx} position={[0, by * closureRatio, 0]} scale={[1.35, 0.85, 1.35]}>
                                <sphereGeometry args={[0.36, 14, 12]} />
                                <meshStandardMaterial color="#14b8a6" roughness={0.6} clippingPlanes={clippingPlanes} />
                              </mesh>
                            ))
                          : [-1.8, -0.5].map((fy, fIdx) => (
                              <mesh key={fIdx} position={[0, fy * closureRatio, 0]} rotation={[0, 0.4, 0.35]}>
                                <boxGeometry args={[1.35 * closureRatio, 0.07, 0.55]} />
                                <meshStandardMaterial color="#34d399" roughness={0.5} clippingPlanes={clippingPlanes} />
                              </mesh>
                            ))}
                      </group>
                    );
                  })}
                </group>
              )}
            </group>
          )}

          <EngineeringLabelPin pos={[-2.1, 3.55, 0]} text="Đập trọng lực & Hành lang phụt" show={showLabels} />
          {closureRatio > 0.05 && (
            <EngineeringLabelPin
              pos={[-2.25, -3.2, 2.8]}
              text={
                curtainMode === 3
                  ? "Tường hào chống thấm Bentonite"
                  : curtainMode === 2
                  ? `Màn ống măng séc (${effectiveClosure.toFixed(0)}%)`
                  : `Màn khoan phụt nền đá (${effectiveClosure.toFixed(0)}%)`
              }
              show={showLabels}
              tone="telemetry"
            />
          )}
        </group>
      )}

      {/* Equipment on Dam Berm / Cutoff Trench */}
      {showEquipment && !beforeMode && (
        <group>
          <GroutMixingStation
            position={[0.75, 0.38, -2.5]}
            hoseTargetWorldOffset={[-2.8, -0.02, 1.8]}
            highQuality={highQuality}
            clippingPlanes={clippingPlanes}
            onSelectPart={onSelectPart}
          />
          {curtainMode === 3 && (
            <HydraulicExcavator
              position={[-0.2, 0.38, 0.4]}
              rotationY={-Math.PI * 0.52}
              bucketType="clamshell"
              isPlaying={isPlaying}
              speed={speed}
              highQuality={highQuality}
              clippingPlanes={clippingPlanes}
              onSelectPart={onSelectPart}
            />
          )}
        </group>
      )}

      {/* RIGHT SIDE ENLARGED 5x CUTAWAY DETAIL POD: Ống măng séc (Sleeve Pipe) & Tampon kép (Double Packer) */}
      <group
        position={[5.15, 0.05, 0.85]}
        onClick={(e) => {
          e.stopPropagation();
          onSelectPart({
            id: "tam_double_packer_pod",
            category: "Thiết bị",
            name: "Chi tiết phóng đại 5×: Ống măng séc (Tube-à-Manchette) & Tampon kép",
            role: "2 nút cao su Tampon kép chèn kín khoang lỗ đục, ép vữa mở van măng séc cao su phá vỡ vữa áo thấm vào cuội sỏi",
            specs: "1. Vữa áo sét-xi măng giòn | 2. Ống đục lỗ | 3. Măng séc cao su van 1 chiều | 4. Tampon kép chèn kín từng đốt",
          });
        }}
      >
        {/* Pedestal stand */}
        <mesh position={[0, 0.1, 0]} castShadow>
          <cylinderGeometry args={[1.05, 1.12, 0.2, 24]} />
          <meshStandardMaterial color="#1e293b" metalness={0.7} roughness={0.35} clippingPlanes={clippingPlanes} />
        </mesh>
        {/* Half-cylindrical cutaway gravel borehole wall */}
        <mesh position={[0, 1.58, 0]} rotation={[0, Math.PI, 0]}>
          <cylinderGeometry args={[0.78, 0.78, 2.75, 22, 1, true, 0, Math.PI]} />
          <meshStandardMaterial
            {...getPbrMaterialProps("coarseGravel", clippingPlanes, { repeat: [2, 2], highQuality })}
          />
        </mesh>
        {/* Half-cylindrical brittle Sheath Grout (Vữa áo) */}
        <mesh position={[0, 1.58, 0]} rotation={[0, Math.PI, 0]}>
          <cylinderGeometry args={[0.52, 0.52, 2.72, 22, 1, true, 0, Math.PI]} />
          <meshStandardMaterial color="#cbd5e1" roughness={0.85} side={THREE.DoubleSide} clippingPlanes={clippingPlanes} />
        </mesh>
        {/* Perforated Sleeve Pipe (Ống măng séc) cutaway */}
        <mesh position={[0, 1.58, 0]} rotation={[0, Math.PI, 0]}>
          <cylinderGeometry args={[0.32, 0.32, 2.82, 20, 1, true, 0, Math.PI]} />
          <meshStandardMaterial color="#0284c7" metalness={0.45} roughness={0.35} side={THREE.DoubleSide} clippingPlanes={clippingPlanes} />
        </mesh>
        {/* 3 Rubber Valve Sleeves (Măng séc cao su) */}
        {[0.82, 1.58, 2.34].map((sy, sIdx) => (
          <mesh key={sIdx} position={[0, sy, 0]}>
            <cylinderGeometry args={[0.355, 0.355, 0.24, 20]} />
            <meshStandardMaterial
              color={sIdx === 1 ? "#0f766e" : "#18181b"}
              roughness={0.7}
              transparent
              opacity={sIdx === 1 ? 0.65 : 0.92}
              clippingPlanes={clippingPlanes}
            />
          </mesh>
        ))}
        {/* Internal Grout Injection Pipe + Double Inflatable Packers (Tampon kép) isolating middle sleeve */}
        <mesh position={[0, 1.75, 0]}>
          <cylinderGeometry args={[0.075, 0.075, 2.9, 12]} />
          <meshStandardMaterial color="#e2e8f0" metalness={0.88} roughness={0.2} clippingPlanes={clippingPlanes} />
        </mesh>
        {[1.22, 1.94].map((py, pIdx) => (
          <mesh key={pIdx} position={[0, py, 0]}>
            <cylinderGeometry args={[0.295, 0.295, 0.22, 18]} />
            <meshStandardMaterial color="#dc2626" roughness={0.55} clippingPlanes={clippingPlanes} />
          </mesh>
        ))}
        {/* Pressurized Grout Radial Fracture Jets out of middle sleeve */}
        {stageIndex >= 2 && !beforeMode && (
          <group position={[0, 1.58, 0]}>
            {[-0.85, 0, 0.85].map((ang, jIdx) => (
              <mesh key={jIdx} position={[Math.sin(ang) * 0.56, 0, Math.cos(ang) * 0.56]} rotation={[Math.PI / 2, 0, -ang]}>
                <coneGeometry args={[0.14, 0.62, 10]} />
                <meshStandardMaterial
                  color="#10b981"
                  emissive="#059669"
                  emissiveIntensity={0.45}
                  transparent
                  opacity={0.85}
                  clippingPlanes={clippingPlanes}
                />
              </mesh>
            ))}
          </group>
        )}

        <EngineeringLabelPin
          pos={[0, 3.18, 0]}
          text="Chi tiết 5×: Ống măng séc & Tampon kép"
          show={showLabels}
          tone="highlight"
        />
      </group>
    </group>
  );
};
