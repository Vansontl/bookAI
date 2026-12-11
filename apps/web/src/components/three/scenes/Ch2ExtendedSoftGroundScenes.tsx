import React, { useMemo, useRef } from "react";
import * as THREE from "three";
import { useFrame } from "@react-three/fiber";
import type { GeotechSceneProps } from "../types";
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
  VacuumPumpStation,
  VibratoryRoller,
  VibroflotProbeRig,
} from "../EquipmentModels";

/* ============================================================================
 * 1. CH.2 (Mục 2.1.4.1): ĐẦM NÉN BỀ MẶT (Lu tĩnh / Lu rung / Độ ẩm tối ưu Wopt)
 * ============================================================================ */
export const Ch2SurfaceCompactionScene: React.FC<GeotechSceneProps> = ({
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
  const passes = params.roller_passes ?? 6;
  const moisture = params.moisture_ratio ?? 1.0;
  const compFactor = Math.max(0.35, 1.0 - Math.abs(moisture - 1.0) * 1.1) * (passes / 10);
  const compactedDepth = beforeMode ? 0 : stageIndex >= 3 ? 0.38 * compFactor : stageIndex >= 2 ? 0.18 : 0.04;

  return (
    <group>
      <GeologicalBlock
        cutoutMode="front_wide"
        settlementCenterDepression={beforeMode ? 0 : compactedDepth * 1.4}
        showSoil={showSoil}
        showLabels={showLabels}
        highQuality={highQuality}
        clippingPlanes={clippingPlanes}
        onSelectPart={onSelectPart}
      />
      <SiteSurfaceContext highQuality={highQuality} clippingPlanes={clippingPlanes} onSelectPart={onSelectPart} />

      {!beforeMode && showStructure && (
        <>
          {/* Layered embankment lifts (25-30cm each) being compacted */}
          {[0, 1, 2].map((lift) => {
            const visible = lift === 0 || stageIndex >= lift + 1;
            if (!visible) return null;
            const yPos = 0.14 + lift * 0.25 - compactedDepth * 0.4;
            return (
              <mesh
                key={lift}
                position={[-0.2, yPos, -0.3]}
                castShadow
                receiveShadow
                onClick={(e) => {
                  e.stopPropagation();
                  onSelectPart({
                    id: `surface_lift_${lift + 1}`,
                    category: "Kết cấu",
                    name: `Lớp đất đắp đầm nén số ${lift + 1} (dày 25–30 cm)`,
                    role: "Rải mỏng từng lớp và đầm chặt tuần tự đạt K ≥ 0,95",
                    specs: `Số lượt lu: ${passes} lượt | Tỷ lệ ẩm W/Wopt: ${moisture.toFixed(2)} | Độ chặt K ≈ ${(0.84 + compFactor * 0.14).toFixed(2)}`,
                  });
                }}
              >
                <boxGeometry args={[7.2 - lift * 0.45, 0.24, 5.2 - lift * 0.35]} />
                <meshStandardMaterial
                  {...getPbrMaterialProps(lift % 2 === 0 ? "siltySand" : "topsoil", clippingPlanes, {
                    repeat: [3, 3],
                    highQuality,
                  })}
                />
              </mesh>
            );
          })}

          {/* Sheepsfoot / Smooth compactor drum test pit K check marker */}
          {stageIndex >= 4 && (
            <group position={[3.1, 0.72, 1.3]}>
              <mesh castShadow>
                <cylinderGeometry args={[0.2, 0.2, 0.45, 16]} />
                <meshStandardMaterial color="#10b981" roughness={0.4} clippingPlanes={clippingPlanes} />
              </mesh>
            </group>
          )}
        </>
      )}

      {!beforeMode && showEquipment && (
        <>
          <VibratoryRoller
            position={[0.4, 0.28 + Math.min(2, stageIndex - 1) * 0.24, -0.2]}
            isPlaying={isPlaying || stageIndex >= 2}
            speed={speed}
            highQuality={highQuality}
            clippingPlanes={clippingPlanes}
            onSelectPart={onSelectPart}
          />
          {stageIndex === 1 && (
            <mesh position={[-3.4, 0.42, 1.1]} castShadow>
              <cylinderGeometry args={[0.38, 0.38, 1.45, 16]} />
              <meshStandardMaterial color="#0ea5e9" roughness={0.35} clippingPlanes={clippingPlanes} />
            </mesh>
          )}
        </>
      )}

      {showLabels && (
        <>
          <EngineeringLabelPin
            pos={[0.5, 2.5, -0.3]}
            text={`Lu rung đầm lớp 25–30cm (${passes} lượt)`}
            tone="highlight"
            show={showLabels}
          />
          <EngineeringLabelPin
            pos={[3.1, 1.35, 1.3]}
            text={`K ≈ ${(0.84 + compFactor * 0.14).toFixed(2)} (W/Wopt=${moisture.toFixed(1)})`}
            tone="telemetry"
            show={showLabels && !beforeMode}
          />
        </>
      )}
    </group>
  );
};

/* ============================================================================
 * 2. CH.2 (Mục 2.1.4.2): ĐẦM NỆN SÂU (Heavy Dynamic Compaction 10-40T)
 * ============================================================================ */
export const Ch2DynamicCompactionScene: React.FC<GeotechSceneProps> = ({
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
  const dropH = params.drop_height_m ?? 16;
  const weightT = params.tamper_weight_t ?? 15;
  const inflDepth = Math.min(5.6, Math.max(2.0, 0.55 * Math.sqrt(weightT * dropH) * 0.35));
  const tamperRef = useRef<THREE.Group | null>(null);
  const w1Ref = useRef<THREE.Mesh | null>(null);
  const w2Ref = useRef<THREE.Mesh | null>(null);
  const tRef = useRef(0);

  useFrame((_, delta) => {
    if (isPlaying) tRef.current += delta * speed;
    const t = tRef.current;
    const cyc = (t * 0.72) % 1;
    const liftY = isPlaying
      ? cyc < 0.72
        ? (cyc / 0.72) * (1.8 + (dropH / 25) * 2.6)
        : Math.max(0, 1 - (cyc - 0.72) / 0.14) * (1.8 + (dropH / 25) * 2.6)
      : stageIndex >= 2
      ? 3.1
      : 0.45;
    if (tamperRef.current) tamperRef.current.position.y = 0.25 + liftY;
    const pulse = isPlaying ? (cyc >= 0.78 ? (cyc - 0.78) / 0.22 : 0) : stageIndex >= 2 ? 0.55 : 0;
    if (w1Ref.current) {
      w1Ref.current.scale.setScalar(0.5 + pulse * 1.5);
      (w1Ref.current.material as THREE.MeshStandardMaterial).opacity = pulse > 0 ? (1 - pulse * 0.6) * 0.65 : 0;
    }
    if (w2Ref.current) {
      w2Ref.current.scale.setScalar(0.75 + pulse * 1.9);
      (w2Ref.current.material as THREE.MeshStandardMaterial).opacity = pulse > 0 ? (1 - pulse * 0.6) * 0.45 : 0;
    }
  });

  return (
    <group>
      <GeologicalBlock
        cutoutMode="front_wide"
        settlementCenterDepression={beforeMode ? 0 : stageIndex >= 2 ? 0.45 : 0}
        showSoil={showSoil}
        showLabels={showLabels}
        highQuality={highQuality}
        clippingPlanes={clippingPlanes}
        onSelectPart={onSelectPart}
      />
      <SiteSurfaceContext highQuality={highQuality} clippingPlanes={clippingPlanes} onSelectPart={onSelectPart} />

      {!beforeMode && showEquipment && (
        <>
          <CrawlerCrane
            position={[-3.3, 0.02, -0.4]}
            rotationY={1.55}
            scale={1.0}
            hookLocalTarget={[0, 4.9, 3.85]}
            highQuality={highQuality}
            clippingPlanes={clippingPlanes}
            onSelectPart={onSelectPart}
          />
          {stageIndex >= 4 && (
            <VibratoryRoller
              position={[3.4, 0.02, -0.9]}
              isPlaying={isPlaying}
              speed={speed}
              highQuality={highQuality}
              clippingPlanes={clippingPlanes}
              onSelectPart={onSelectPart}
            />
          )}
        </>
      )}

      {!beforeMode && showStructure && (
        <>
          {/* Sand drainage blanket + secondary grid craters */}
          <mesh position={[0, 0.1, 0]} receiveShadow>
            <boxGeometry args={[10.2, 0.2, 6.2]} />
            <meshStandardMaterial {...getPbrMaterialProps("siltySand", clippingPlanes, { repeat: [4, 3], highQuality })} />
          </mesh>
          {[-2.2, 0.55, 3.2].map((hx, idx) => (
            <mesh key={idx} position={[hx, 0.04, 1.35]} receiveShadow>
              <cylinderGeometry args={[0.92, 0.55, 0.25, 16]} />
              <meshStandardMaterial color="#4a3828" roughness={0.95} clippingPlanes={clippingPlanes} />
            </mesh>
          ))}

          {/* Dropping 10-40T Hexagonal Steel Tamper */}
          <group
            ref={tamperRef}
            position={[0.55, 3.1, 0.25]}
            onClick={(e) => {
              e.stopPropagation();
              onSelectPart({
                id: "dynamic_tamper",
                category: "Thiết bị",
                name: `Quả tạ thép đầm nện sâu (${weightT} tấn – thả cao ${dropH} m)`,
                role: "Truyền năng lượng xung kích nén chặt đất rời bão hòa/đắp xuống độ sâu lớn",
                specs: `Năng lượng nhát W·h = ${(weightT * dropH * 9.81).toFixed(0)} kN·m | Chiều sâu ảnh hưởng ≈ ${(inflDepth * 2.2).toFixed(1)} m`,
              });
            }}
          >
            <mesh castShadow>
              <cylinderGeometry args={[0.85, 0.92, 1.05, 8]} />
              <meshStandardMaterial {...getPbrMaterialProps("rebarDarkSteel", clippingPlanes, { highQuality })} />
            </mesh>
            <mesh position={[0, 0.72, 0]}>
              <torusGeometry args={[0.24, 0.055, 8, 16]} />
              <meshStandardMaterial color="#ea580c" metalness={0.6} roughness={0.3} clippingPlanes={clippingPlanes} />
            </mesh>
          </group>

          {/* Subsurface shock compaction wave rings */}
          <mesh ref={w1Ref} position={[0.55, -1.65, 1.45]} rotation={[Math.PI / 2, 0, 0]}>
            <torusGeometry args={[1.25, 0.06, 10, 28]} />
            <meshStandardMaterial color="#f59e0b" emissive="#ea580c" emissiveIntensity={0.45} transparent opacity={0.6} clippingPlanes={clippingPlanes} />
          </mesh>
          <mesh ref={w2Ref} position={[0.55, -inflDepth * 0.75, 1.45]} rotation={[Math.PI / 2, 0, 0]}>
            <torusGeometry args={[1.9, 0.055, 10, 28]} />
            <meshStandardMaterial color="#f97316" emissive="#dc2626" emissiveIntensity={0.35} transparent opacity={0.4} clippingPlanes={clippingPlanes} />
          </mesh>
        </>
      )}

      {showLabels && (
        <>
          <EngineeringLabelPin pos={[0.55, 4.4, 0.25]} text={`Quả đầm ${weightT}T (Cao ${dropH}m)`} tone="highlight" show={showLabels} />
          <EngineeringLabelPin pos={[0.55, -2.5, 1.55]} text="Sóng xung nén chặt (H ≈ 5–20 m)" tone="highlight" show={showLabels && !beforeMode} />
        </>
      )}
    </group>
  );
};

/* ============================================================================
 * 3. CH.2 (Mục 2.1.4.3): ĐẦM CHẤN ĐỘNG SÂU (Vibro-Compaction / Vibroflotation)
 * ============================================================================ */
export const Ch2VibroCompactionScene: React.FC<GeotechSceneProps> = ({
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
  const spacing = params.grid_spacing_m ?? 2.2;
  const depth = Math.min(6.4, (params.depth_m ?? 12) * 0.48);

  return (
    <group>
      <GeologicalBlock
        cutoutMode="front_borehole"
        groundwaterY={-0.65}
        showSoil={showSoil}
        showLabels={showLabels}
        highQuality={highQuality}
        clippingPlanes={clippingPlanes}
        onSelectPart={onSelectPart}
      />
      <SiteSurfaceContext highQuality={highQuality} clippingPlanes={clippingPlanes} onSelectPart={onSelectPart} />

      {!beforeMode && showEquipment && (
        <>
          <CrawlerCrane
            position={[-3.2, 0.02, -1.8]}
            rotationY={0.85}
            scale={0.95}
            hookLocalTarget={[0, 4.2, 3.8]}
            highQuality={highQuality}
            clippingPlanes={clippingPlanes}
            onSelectPart={onSelectPart}
          />
          <VibroflotProbeRig
            position={[0.0, 0.0, 0.4]}
            probeDepth={depth}
            waterJetActive={stageIndex <= 3}
            isPlaying={isPlaying}
            speed={speed}
            highQuality={highQuality}
            clippingPlanes={clippingPlanes}
            onSelectPart={onSelectPart}
          />
        </>
      )}

      {!beforeMode && showStructure && (
        <>
          {/* Compacted densified sand radial bulb cylinders */}
          {[-spacing, 0, spacing].map((px, idx) => (
            <mesh key={idx} position={[px, -depth * 0.5, 0.4]} castShadow receiveShadow>
              <cylinderGeometry args={[0.72, 0.66, depth, 22]} />
              <meshStandardMaterial
                {...getPbrMaterialProps("coarseGravel", clippingPlanes, { repeat: [2, 3], highQuality })}
                transparent
                opacity={stageIndex >= 3 || idx === 0 ? 0.85 : 0.35}
              />
            </mesh>
          ))}
          {/* Surface backfill crater cone & wheel loader sand replenishment mound */}
          {stageIndex >= 3 && (
            <mesh position={[0, 0.05, 0.4]}>
              <coneGeometry args={[1.15, 0.55, 20]} />
              <meshStandardMaterial {...getPbrMaterialProps("siltySand", clippingPlanes, { highQuality })} />
            </mesh>
          )}
        </>
      )}

      {showLabels && (
        <>
          <EngineeringLabelPin pos={[0, 2.3, 0.4]} text="Đầu đầm rung Vibroflot + Tia nước" tone="default" show={showLabels} />
          <EngineeringLabelPin pos={[0, -3.4, 0.9]} text={`Vùng cát lèn chặt (S=${spacing.toFixed(1)}m)`} tone="highlight" show={showLabels && !beforeMode} />
        </>
      )}
    </group>
  );
};

/* ============================================================================
 * 4. CH.2 (Mục 2.2): THẾ NỀN BẰNG LỚP ĐỆM CÁT / ĐÁ DĂM & VẢI ĐỊA KỸ THUẬT
 * ============================================================================ */
export const Ch2SoilReplacementCushionScene: React.FC<GeotechSceneProps> = ({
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
  const hc = Math.min(2.6, Math.max(0.8, (params.cushion_thick_m ?? 2.0) * 0.85));
  const useGeo = Math.round(params.use_geotextile ?? 1) === 1;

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
      <SiteSurfaceContext highQuality={highQuality} clippingPlanes={clippingPlanes} onSelectPart={onSelectPart} />

      {!beforeMode && showStructure && (
        <>
          {/* White geotextile separator lining excavation pocket */}
          {useGeo && stageIndex >= 2 && (
            <mesh
              position={[0.8, -hc + 0.04, 0.0]}
              onClick={(e) => {
                e.stopPropagation();
                onSelectPart({
                  id: "geotextile_sep",
                  category: "Kết cấu",
                  name: "Lớp vải địa kỹ thuật phân cách & gia cường",
                  role: "Chống bùn sét yếu xói lẫn vào lớp đệm và tăng sức chịu kéo đáy đệm",
                  specs: "Chồng mép nối ≥ 30–50 cm hoặc may kín; rải cát bảo vệ tối thiểu 30 cm trước khi lu",
                });
              }}
            >
              <boxGeometry args={[3.95, 0.07, 4.9]} />
              <meshStandardMaterial color="#f1f5f9" roughness={0.85} clippingPlanes={clippingPlanes} />
            </mesh>
          )}

          {/* Compacted Sand-Gravel Replacement Cushion lifts */}
          {stageIndex >= 3 && (
            <mesh
              position={[0.8, -hc * 0.5 + 0.04, 0.0]}
              receiveShadow
              onClick={(e) => {
                e.stopPropagation();
                onSelectPart({
                  id: "replacement_cushion",
                  category: "Kết cấu",
                  name: "Lớp đệm cát sỏi / cấp phối đá dăm đầm chặt thế nền",
                  role: "Thay thế tầng đất yếu mặt, phân tán góc 30–45° giảm ứng suất truyền xuống tầng bùn yếu",
                  specs: `Chiều dày thiết kế: ${(params.cushion_thick_m ?? 2.0).toFixed(1)} m | Đầm từng lớp 25–30 cm đạt K ≥ 0,95`,
                });
              }}
            >
              <boxGeometry args={[3.8, hc, 4.75]} />
              <meshStandardMaterial {...getPbrMaterialProps("coarseGravel", clippingPlanes, { repeat: [3, 2], highQuality })} />
            </mesh>
          )}

          {/* Shallow pad footing + load transfer arrows built atop completed cushion at Stage 4 */}
          {stageIndex >= 4 && (
            <group position={[0.8, 0.12, 0.0]}>
              <mesh position={[0, 0.18, 0]} castShadow>
                <boxGeometry args={[1.85, 0.36, 1.85]} />
                <meshStandardMaterial {...getPbrMaterialProps("pouredConcrete", clippingPlanes, { highQuality })} />
              </mesh>
              <mesh position={[0, 0.95, 0]} castShadow>
                <boxGeometry args={[0.55, 1.4, 0.55]} />
                <meshStandardMaterial {...getPbrMaterialProps("pouredConcrete", clippingPlanes, { highQuality })} />
              </mesh>
              <LoadArrow3D from={[-0.45, 0.0, 2.45]} to={[-1.05, -1.65, 2.45]} color="#ef4444" clippingPlanes={clippingPlanes} />
              <LoadArrow3D from={[0.45, 0.0, 2.45]} to={[1.05, -1.65, 2.45]} color="#ef4444" clippingPlanes={clippingPlanes} />
            </group>
          )}
        </>
      )}

      {!beforeMode && showEquipment && (
        <>
          {stageIndex <= 2 ? (
            <HydraulicExcavator
              position={[-2.9, 0.02, -0.3]}
              rotationY={1.4}
              isPlaying={isPlaying}
              speed={speed}
              highQuality={highQuality}
              clippingPlanes={clippingPlanes}
              onSelectPart={onSelectPart}
            />
          ) : (
            <VibratoryRoller
              position={[0.8, 0.08, -0.6]}
              isPlaying={isPlaying}
              speed={speed}
              highQuality={highQuality}
              clippingPlanes={clippingPlanes}
              onSelectPart={onSelectPart}
            />
          )}
        </>
      )}

      {showLabels && (
        <>
          <EngineeringLabelPin pos={[0.8, -hc * 0.4, 2.4]} text={`Đệm thế nền (hc=${(params.cushion_thick_m ?? 2).toFixed(1)}m)`} tone="highlight" show={showLabels && !beforeMode} />
          <EngineeringLabelPin pos={[0.8, -hc + 0.15, 2.4]} text="Vải địa phân cách" tone="default" show={showLabels && useGeo && stageIndex >= 2} />
        </>
      )}
    </group>
  );
};

/* ============================================================================
 * 5. CH.2 (Mục 2.3.2): CỐ KẾT CHÂN KHÔNG (Vacuum Pump + Màng HDPE + Rãnh khóa bùn)
 * ============================================================================ */
export const Ch2VacuumConsolidationScene: React.FC<GeotechSceneProps> = ({
  stageIndex,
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
  const vacKpa = params.vacuum_kpa ?? 78;
  const spacing = params.pvd_spacing_m ?? 1.0;
  const bowl = beforeMode ? 0 : stageIndex >= 3 ? (vacKpa / 85) * 0.42 : 0;

  return (
    <group>
      <GeologicalBlock
        cutoutMode="front_wide"
        settlementCenterDepression={bowl}
        showSoil={showSoil}
        showLabels={showLabels}
        highQuality={highQuality}
        clippingPlanes={clippingPlanes}
        onSelectPart={onSelectPart}
      />
      <SiteSurfaceContext highQuality={highQuality} clippingPlanes={clippingPlanes} onSelectPart={onSelectPart} />

      {!beforeMode && showEquipment && (
        <>
          {stageIndex === 1 && (
            <PVDMandrelRig position={[-3.4, 0.02, -0.5]} scale={0.9} highQuality={highQuality} clippingPlanes={clippingPlanes} onSelectPart={onSelectPart} />
          )}
          <VacuumPumpStation
            position={[-4.8, 0.02, -0.8]}
            vacuumKpa={vacKpa}
            highQuality={highQuality}
            clippingPlanes={clippingPlanes}
            onSelectPart={onSelectPart}
          />
        </>
      )}

      {!beforeMode && showStructure && (
        <>
          {/* Vertical PVD grid */}
          {[-2.1, -1.05, 0, 1.05, 2.1, 3.15].map((px, i) => (
            <mesh key={i} position={[px * spacing * 0.9, -2.55, 1.5]} castShadow>
              <boxGeometry args={[0.12, 5.1, 0.04]} />
              <meshStandardMaterial color="#0284c7" roughness={0.4} clippingPlanes={clippingPlanes} />
            </mesh>
          ))}
          {/* Sand drainage blanket + Horizontal corrugated perforated vacuum drain manifold */}
          <mesh position={[0.6, 0.14 - bowl * 0.7, 0.2]} receiveShadow>
            <boxGeometry args={[7.4, 0.28, 5.6]} />
            <meshStandardMaterial {...getPbrMaterialProps("siltySand", clippingPlanes, { repeat: [4, 3], highQuality })} />
          </mesh>
          {[-1.2, 0.6, 2.4].map((px, idx) => (
            <mesh key={idx} position={[px, 0.34 - bowl * 0.7, 0.2]} rotation={[Math.PI / 2, 0, 0]} castShadow>
              <cylinderGeometry args={[0.075, 0.075, 5.1, 14]} />
              <meshStandardMaterial color="#0ea5e9" roughness={0.35} clippingPlanes={clippingPlanes} />
            </mesh>
          ))}

          {/* Perimeter mud cutoff seal trench (Rãnh bùn bentonite khóa mép màng) */}
          {stageIndex >= 2 && (
            <mesh position={[0.6, -0.35, 3.1]} receiveShadow>
              <boxGeometry args={[7.8, 0.78, 0.45]} />
              <meshStandardMaterial {...getPbrMaterialProps("bentoniteSlurry", clippingPlanes, { highQuality })} />
            </mesh>
          )}

          {/* Glossy translucent HDPE/PVC multi-layer airtight membrane */}
          {stageIndex >= 2 && (
            <mesh
              position={[0.6, 0.38 - bowl * 0.9, 0.2]}
              receiveShadow
              onClick={(e) => {
                e.stopPropagation();
                onSelectPart({
                  id: "hdpe_airtight_membrane",
                  category: "Kết cấu",
                  name: "Hệ 2–3 lớp màng kín khí PVC/HDPE ngàm rãnh bùn bịt biên",
                  role: "Ngăn hoàn toàn không khí lọt vào, giữ ổn định áp suất chân không 70–85 kPa",
                  specs: `Áp suất chân không đang hút: -${vacKpa.toFixed(0)} kPa (Ép lún hướng tâm, tránh trượt trồi biên)`,
                });
              }}
            >
              <boxGeometry args={[7.65, 0.08, 5.85]} />
              <meshStandardMaterial color="#0369a1" metalness={0.2} roughness={0.18} transparent opacity={0.78} clippingPlanes={clippingPlanes} />
            </mesh>
          )}

          {/* Radial suction inward arrows */}
          {stageIndex >= 3 && (
            <>
              <LoadArrow3D from={[4.4, 0.65, 1.5]} to={[3.2, 0.45, 1.5]} color="#38bdf8" clippingPlanes={clippingPlanes} />
              <LoadArrow3D from={[-2.9, 0.65, 1.5]} to={[-1.7, 0.45, 1.5]} color="#38bdf8" clippingPlanes={clippingPlanes} />
            </>
          )}
        </>
      )}

      {showLabels && (
        <>
          <EngineeringLabelPin pos={[-4.8, 2.3, -0.8]} text={`Trạm bơm chân không (-${vacKpa} kPa)`} tone="default" show={showLabels} />
          <EngineeringLabelPin pos={[0.8, 0.85, 0.8]} text="Màng kín khí HDPE & Ống lọc ngang" tone="default" show={showLabels && stageIndex >= 2} />
        </>
      )}
    </group>
  );
};

/* ============================================================================
 * 6. CH.2 (Mục 2.4): CỌC CÁT ĐẦM CHẶT (Closed Casing Pipe & Compacted Sand Columns)
 * ============================================================================ */
export const Ch2SandPilesScene: React.FC<GeotechSceneProps> = ({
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
  const rad = ((params.pile_diam_cm ?? 50) / 100) * 0.65;
  const sp = params.spacing_m ?? 1.6;
  const casingRef = useRef<THREE.Mesh | null>(null);
  const tRef = useRef(0);

  useFrame((_, delta) => {
    if (isPlaying) tRef.current += delta * speed;
    if (casingRef.current && isPlaying) {
      casingRef.current.position.y = -0.8 + Math.sin(tRef.current * 1.4) * 1.35;
    }
  });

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
      <SiteSurfaceContext highQuality={highQuality} clippingPlanes={clippingPlanes} onSelectPart={onSelectPart} />

      {!beforeMode && showEquipment && (
        <>
          <CrawlerCrane
            position={[-3.3, 0.02, -1.6]}
            rotationY={0.75}
            scale={0.96}
            hookLocalTarget={[0, 4.4, 3.6]}
            highQuality={highQuality}
            clippingPlanes={clippingPlanes}
            onSelectPart={onSelectPart}
          />
          {/* Steel casing pipe actively installing sand column #3 */}
          <mesh
            ref={casingRef}
            position={[0.6, -0.8, 1.65]}
            castShadow
            onClick={(e) => {
              e.stopPropagation();
              onSelectPart({
                id: "sand_pile_casing",
                category: "Thiết bị",
                name: "Ống vách tạo lỗ cọc cát (ĐK 30–80 cm) có van mũi kín",
                role: "Bảo vệ thành không sập bùn khi hạ, sau đó nhồi cát sạch và đầm rung rút dần ống lên",
                specs: "Hệ số nhồi cát thường đạt 1,15–1,3 lần thể tích hình học lý thuyết",
              });
            }}
          >
            <cylinderGeometry args={[rad * 1.15, rad * 1.15, 5.4, 18]} />
            <meshStandardMaterial color="#b45309" metalness={0.75} roughness={0.35} clippingPlanes={clippingPlanes} />
          </mesh>
        </>
      )}

      {!beforeMode && showStructure && (
        <>
          {/* Compacted Sand Pile Array */}
          {[-sp * 1.5, -sp * 0.5, sp * 0.5, sp * 1.5].map((px, idx) => (
            <mesh
              key={idx}
              position={[px + 0.4, -2.55, 1.55]}
              castShadow
              receiveShadow
              onClick={(e) => {
                e.stopPropagation();
                onSelectPart({
                  id: "sand_pile_col",
                  category: "Kết cấu",
                  name: `Cọc cát hạt trung–thô đầm chặt (D=${params.pile_diam_cm ?? 50} cm)`,
                  role: "Vừa gánh bớt ứng suất công trình vừa làm giếng đứng rút ngắn đường thoát nước cố kết",
                  specs: `Khoảng cách S = ${sp.toFixed(1)} m | Cát sạch hạt 0,2–2,0 mm, hàm lượng bùn < 3%`,
                });
              }}
            >
              <cylinderGeometry args={[rad, rad, 5.1, 18]} />
              <meshStandardMaterial {...getPbrMaterialProps("siltySand", clippingPlanes, { repeat: [2, 3], highQuality })} />
            </mesh>
          ))}

          {/* Surface Sand Cushion at Stage 4 */}
          {stageIndex >= 4 && (
            <mesh position={[0.4, 0.16, 1.0]} receiveShadow>
              <boxGeometry args={[7.0, 0.3, 4.2]} />
              <meshStandardMaterial {...getPbrMaterialProps("siltySand", clippingPlanes, { repeat: [3, 2], highQuality })} />
            </mesh>
          )}
        </>
      )}

      {showLabels && (
        <>
          <EngineeringLabelPin pos={[0.6, 2.0, 1.65]} text="Ống vách nhồi cát đầm chặt" tone="highlight" show={showLabels} />
          <EngineeringLabelPin pos={[-1.4, -2.6, 1.8]} text={`Trụ cọc cát D${params.pile_diam_cm ?? 50}cm`} tone="highlight" show={showLabels && !beforeMode} />
        </>
      )}
    </group>
  );
};

/* ============================================================================
 * 7. CH.2 (Mục 2.5): CỌC TRE, CỌC GỖ & CỌC TRÀM (Ngập vĩnh viễn dưới MNN)
 * ============================================================================ */
export const Ch2BambooMelaleucaPilesScene: React.FC<GeotechSceneProps> = ({
  stageIndex,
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
  const isMelaleuca = Math.round(params.pile_variant ?? 1) === 2;
  const density = params.density_per_m2 ?? 25;
  const rowsCols = density >= 32 ? 5 : 4;

  const coords = useMemo(() => {
    const arr: [number, number][] = [];
    for (let ix = 0; ix < rowsCols; ix++) {
      for (let iz = 0; iz < rowsCols; iz++) {
        arr.push([-1.2 + ix * (2.6 / (rowsCols - 1)), 0.1 + iz * (2.6 / (rowsCols - 1))]);
      }
    }
    return arr;
  }, [rowsCols]);

  return (
    <group>
      <GeologicalBlock
        cutoutMode="trench_replace"
        groundwaterY={-1.0}
        showSoil={showSoil}
        showLabels={showLabels}
        highQuality={highQuality}
        clippingPlanes={clippingPlanes}
        onSelectPart={onSelectPart}
      />
      <SiteSurfaceContext highQuality={highQuality} clippingPlanes={clippingPlanes} onSelectPart={onSelectPart} />

      {!beforeMode && showEquipment && stageIndex <= 2 && (
        <HydraulicExcavator position={[-3.2, 0.02, -0.3]} rotationY={1.45} scale={0.85} highQuality={highQuality} clippingPlanes={clippingPlanes} onSelectPart={onSelectPart} />
      )}

      {!beforeMode && showStructure && (
        <>
          {/* Staggered bamboo/melaleuca cluster strictly submerged BELOW groundwater table (-1.0m) */}
          {coords.map(([bx, bz], i) => (
            <mesh
              key={i}
              position={[0.75 + bx * 0.85, -2.55, bz * 0.72]}
              castShadow
              onClick={(e) => {
                e.stopPropagation();
                onSelectPart({
                  id: "bamboo_melaleuca_pile",
                  category: "Kết cấu",
                  name: isMelaleuca ? "Cọc tràm tươi ĐBSCL (ngập dưới MNN)" : "Cọc tre già đặc ruột (ngập dưới MNN)",
                  role: "Nén chặt đất sét bão hòa nông 2–4 m bằng cụm cọc mật độ dày đóng từ ngoài vào tâm",
                  specs: `Mật độ ${density} cọc/m² | Cao trình đỉnh cọc nằm dưới Mực nước ngầm tối thiểu (-1,0 m) để tuổi thọ ≥ 50 năm`,
                });
              }}
            >
              <cylinderGeometry args={[0.075, 0.055, 2.85, 10]} />
              <meshStandardMaterial color={isMelaleuca ? "#78350f" : "#65a30d"} roughness={0.78} clippingPlanes={clippingPlanes} />
            </mesh>
          ))}

          {/* 25-50cm Sand Cushion + Strip concrete footing */}
          {stageIndex >= 3 && (
            <mesh position={[0.75, -0.96, 0.95]} receiveShadow>
              <boxGeometry args={[3.4, 0.34, 3.2]} />
              <meshStandardMaterial {...getPbrMaterialProps("siltySand", clippingPlanes, { highQuality })} />
            </mesh>
          )}
          {stageIndex >= 4 && (
            <group position={[0.75, -0.4, 0.95]}>
              <mesh castShadow>
                <boxGeometry args={[2.3, 0.6, 2.4]} />
                <meshStandardMaterial {...getPbrMaterialProps("pouredConcrete", clippingPlanes, { highQuality })} />
              </mesh>
              <mesh position={[0, 0.9, 0]} castShadow>
                <boxGeometry args={[0.55, 1.5, 2.2]} />
                <meshStandardMaterial {...getPbrMaterialProps("pouredConcrete", clippingPlanes, { highQuality })} />
              </mesh>
            </group>
          )}
        </>
      )}

      {showLabels && (
        <>
          <EngineeringLabelPin pos={[0.75, -1.9, 2.0]} text={`${isMelaleuca ? "Cọc tràm" : "Cọc tre"} (${density} cọc/m² < MNN)`} tone="telemetry" show={showLabels && !beforeMode} />
          <EngineeringLabelPin pos={[0.75, -0.82, 2.15]} text="Đệm cát 20–50 cm trên đầu cọc" tone="highlight" show={showLabels && stageIndex >= 3} />
        </>
      )}
    </group>
  );
};

/* ============================================================================
 * 8. CH.2 (Mục 2.6.2): KHOAN TRỘN SÂU CDM / DSM (Soil-Cement Mechanical Mixing)
 * ============================================================================ */
export const Ch2DsmDeepSoilMixingScene: React.FC<GeotechSceneProps> = ({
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
  const overlapWall = Math.round(params.overlap_walls ?? 2) === 2;
  const colSpacing = overlapWall ? 0.68 : 1.35;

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
      <SiteSurfaceContext highQuality={highQuality} clippingPlanes={clippingPlanes} onSelectPart={onSelectPart} />

      {!beforeMode && showEquipment && (
        <>
          <SoilMixingAndJetRig
            mode="dsm"
            position={[-0.2, 0.02, -1.5]}
            isPlaying={isPlaying}
            speed={speed}
            highQuality={highQuality}
            clippingPlanes={clippingPlanes}
            onSelectPart={onSelectPart}
          />
          <GroutMixingStation
            position={[-4.6, 0.02, -1.4]}
            highQuality={highQuality}
            clippingPlanes={clippingPlanes}
            onSelectPart={onSelectPart}
          />
        </>
      )}

      {!beforeMode && showStructure && (
        <>
          {/* Tangent/Overlapping Soil-Cement Columns formed in-situ */}
          {[-2, -1, 0, 1, 2, 3].map((i) => {
            const built = stageIndex >= 3 || (stageIndex >= 2 && i <= 0);
            if (!built) return null;
            return (
              <mesh
                key={i}
                position={[-0.4 + i * colSpacing, -3.15, 1.55]}
                castShadow
                receiveShadow
                onClick={(e) => {
                  e.stopPropagation();
                  onSelectPart({
                    id: "dsm_soilcrete_wall",
                    category: "Kết cấu",
                    name: overlapWall ? "Hàng cọc xi măng đất giao cắt CDM" : "Cọc đơn xi măng đất CDM",
                    role: "Gia tăng môđun biến dạng & cường độ chống cắt nền đất yếu mà không lấy đất lên khỏi hố",
                    specs: `Hàm lượng xi măng: ${params.cement_kg_m3 ?? 280} kg/m³ đất | Không gây bùn trào nhiều như Jet Grouting`,
                  });
                }}
              >
                <cylinderGeometry args={[0.45, 0.45, 6.2, 20]} />
                <meshStandardMaterial {...getPbrMaterialProps("soilcrete", clippingPlanes, { repeat: [2, 4], highQuality })} />
              </mesh>
            );
          })}
        </>
      )}

      {showLabels && (
        <>
          <EngineeringLabelPin pos={[-0.2, 4.6, 0.4]} text="Cần trộn trục đôi CDM (Không lấy đất lên)" tone="default" show={showLabels} />
          <EngineeringLabelPin pos={[0.4, -3.2, 1.8]} text={`Cọc xi măng đất (${params.cement_kg_m3 ?? 280} kg/m³)`} tone="telemetry" show={showLabels && !beforeMode} />
        </>
      )}
    </group>
  );
};

/* ============================================================================
 * 9. CH.2 (Mục 2.6.3): PHỤT VỮA ÁP LỰC CAO JET GROUTING (S / D / T)
 * ============================================================================ */
export const Ch2JetGroutingScene: React.FC<GeotechSceneProps> = ({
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
  const jetSystem = Math.min(3, Math.max(1, Math.round(params.jet_system ?? 2))) as 1 | 2 | 3;
  const colRadius = jetSystem === 1 ? 0.45 : jetSystem === 2 ? 0.72 : 1.05;
  const phaseLabel = jetSystem === 1 ? "Đơn pha (S) ~0.7m" : jetSystem === 2 ? "Hai pha (D) ~1.3m" : "Ba pha (T) ~2.2m";

  return (
    <group>
      <GeologicalBlock
        cutoutMode="front_borehole"
        showSoil={showSoil}
        showLabels={showLabels}
        highQuality={highQuality}
        clippingPlanes={clippingPlanes}
        onSelectPart={onSelectPart}
      />
      <SiteSurfaceContext highQuality={highQuality} clippingPlanes={clippingPlanes} onSelectPart={onSelectPart} />

      {!beforeMode && showEquipment && (
        <>
          <SoilMixingAndJetRig
            mode="jet"
            jetPhases={jetSystem}
            sprayRadius={colRadius}
            activeJet={stageIndex >= 3}
            position={[0.0, 0.02, -1.7]}
            isPlaying={isPlaying}
            speed={speed}
            highQuality={highQuality}
            clippingPlanes={clippingPlanes}
            onSelectPart={onSelectPart}
          />
          <GroutMixingStation
            position={[4.6, 0.02, -1.5]}
            highQuality={highQuality}
            clippingPlanes={clippingPlanes}
            onSelectPart={onSelectPart}
          />
        </>
      )}

      {!beforeMode && showStructure && (
        <>
          {/* Jet-grouted bottom-up solidifying soilcrete column */}
          {stageIndex >= 3 && (
            <mesh
              position={[0.0, -4.4, 0.1]}
              castShadow
              receiveShadow
              onClick={(e) => {
                e.stopPropagation();
                onSelectPart({
                  id: "jet_grout_column",
                  category: "Kết cấu",
                  name: `Cọc soilcrete Jet Grouting ${phaseLabel}`,
                  role: "Tia cao áp 200–400 atm cắt xói đất yếu và thay thế trộn thành trụ xi măng đường kính lớn",
                  specs: `Áp lực tia vữa: ${params.pressure_mpa ?? 32} MPa | Công nghệ ${phaseLabel} đi từ dưới lên`,
                });
              }}
            >
              <cylinderGeometry args={[colRadius, colRadius * 1.04, 3.8, 28]} />
              <meshStandardMaterial {...getPbrMaterialProps("soilcrete", clippingPlanes, { repeat: [2, 3], highQuality })} />
            </mesh>
          )}
          {/* Spoil slurry overflow return pit around casing mouth */}
          <mesh position={[-1.35, 0.06, 0.3]} receiveShadow>
            <boxGeometry args={[1.5, 0.14, 1.5]} />
            <meshStandardMaterial {...getPbrMaterialProps("bentoniteSlurry", clippingPlanes, { highQuality })} />
          </mesh>
        </>
      )}

      {showLabels && (
        <>
          <EngineeringLabelPin pos={[0, 3.8, 0.3]} text={`Jet Grouting ${phaseLabel} (${params.pressure_mpa ?? 32} MPa)`} tone="default" show={showLabels} />
          <EngineeringLabelPin pos={[-1.35, 0.65, 0.3]} text="Hố thu bùn trào ngược" tone="highlight" show={showLabels && !beforeMode} />
        </>
      )}
    </group>
  );
};
