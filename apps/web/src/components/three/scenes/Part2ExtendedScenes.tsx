import React, { useRef } from "react";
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
  ConcreteMixerTruck,
  CrawlerCrane,
  GroutMixingStation,
  HydraulicExcavator,
  PVDMandrelRig,
  RotaryDrillingRig,
  SoilMixingAndJetRig,
} from "../EquipmentModels";

/* ============================================================================
 * 1. CH.1 (Mục 1.3.2–1.3.3): CÁC LOẠI MÓNG NÔNG (Đơn, Băng, Bè, Bè có sườn) & BẦU ỨNG SUẤT
 * ============================================================================ */
export const Ch1ShallowFoundationsStressScene: React.FC<GeotechSceneProps> = ({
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
  const focus = Math.round(params.foundation_focus ?? 4);

  return (
    <group>
      <GeologicalBlock
        cutoutMode="front_wide"
        groundwaterY={-2.2}
        showSoil={showSoil}
        showLabels={showLabels}
        highQuality={highQuality}
        clippingPlanes={clippingPlanes}
        onSelectPart={onSelectPart}
      />
      <SiteSurfaceContext variant="standard" showCabin={false} highQuality={highQuality} clippingPlanes={clippingPlanes} onSelectPart={onSelectPart} />

      {!beforeMode && showStructure && (
        <>
          {/* B1: Lean concrete blinding pads */}
          {[-3.8, -1.2, 2.3].map((bx, i) => (
            <mesh key={i} position={[bx, 0.04, 0.4]} receiveShadow>
              <boxGeometry args={[i === 2 ? 3.2 : 1.9, 0.08, 3.0]} />
              <meshStandardMaterial color="#cbd5e1" roughness={0.9} clippingPlanes={clippingPlanes} />
            </mesh>
          ))}

          {/* B2a: Stepped Isolated Pad Footing (Móng đơn dưới cột) */}
          {(focus === 4 || focus === 1) && stageIndex >= 2 && (
            <group
              position={[-3.8, 0.08, 0.4]}
              onClick={(e) => {
                e.stopPropagation();
                onSelectPart({
                  id: "ch1_pad_footing",
                  category: "Kết cấu",
                  name: "Móng đơn BTCT giật cấp dưới cột",
                  role: "Truyền tải cột tập trung xuống đất nền tốt ở chiều sâu nông Hm",
                  specs: "Dùng khi tổng diện tích đáy móng < 50% mặt bằng công trình",
                });
              }}
            >
              <mesh position={[0, 0.16, 0]} castShadow>
                <boxGeometry args={[1.65, 0.32, 1.65]} />
                <meshStandardMaterial {...getPbrMaterialProps("pouredConcrete", clippingPlanes, { highQuality })} />
              </mesh>
              <mesh position={[0, 0.44, 0]} castShadow>
                <boxGeometry args={[0.98, 0.24, 0.98]} />
                <meshStandardMaterial {...getPbrMaterialProps("pouredConcrete", clippingPlanes, { highQuality })} />
              </mesh>
              <mesh position={[0, 1.15, 0]} castShadow>
                <boxGeometry args={[0.45, 1.2, 0.45]} />
                <meshStandardMaterial {...getPbrMaterialProps("pouredConcrete", clippingPlanes, { highQuality })} />
              </mesh>
              <LoadArrow3D from={[0, 2.25, 0]} to={[0, 1.78, 0]} color="#ef4444" clippingPlanes={clippingPlanes} />
              {stageIndex >= 4 && (
                <mesh position={[0, -1.05, 0]} scale={[1.1, 1.4, 1.1]}>
                  <sphereGeometry args={[0.82, 16, 12]} />
                  <meshStandardMaterial color="#f59e0b" transparent opacity={0.28} depthWrite={false} clippingPlanes={clippingPlanes} />
                </mesh>
              )}
              <EngineeringLabelPin pos={[0, 2.55, 0]} text="1. Móng đơn (1,5B–2B)" show={showLabels} />
            </group>
          )}

          {/* B2b: Strip Footing (Móng băng giao thoa) */}
          {(focus === 4 || focus === 2) && stageIndex >= 2 && (
            <group
              position={[-1.2, 0.08, 0.4]}
              onClick={(e) => {
                e.stopPropagation();
                onSelectPart({
                  id: "ch1_strip_footing",
                  category: "Kết cấu",
                  name: "Móng băng BTCT dưới hàng cột / tường chịu lực",
                  role: "Tăng độ cứng dọc trục, giảm chênh lệch lún giữa các cột",
                  specs: "Mục 1.3.3.1: Dải bản vươn cánh kết hợp dầm dọc chịu uốn",
                });
              }}
            >
              <mesh position={[0, 0.16, 0]} castShadow>
                <boxGeometry args={[1.35, 0.32, 3.1]} />
                <meshStandardMaterial {...getPbrMaterialProps("pouredConcrete", clippingPlanes, { highQuality })} />
              </mesh>
              <mesh position={[0, 0.48, 0]} castShadow>
                <boxGeometry args={[0.46, 0.38, 3.05]} />
                <meshStandardMaterial {...getPbrMaterialProps("pouredConcrete", clippingPlanes, { highQuality })} />
              </mesh>
              {[-0.95, 0.95].map((cz, k) => (
                <group key={k} position={[0, 1.15, cz]}>
                  <mesh castShadow>
                    <boxGeometry args={[0.4, 1.0, 0.4]} />
                    <meshStandardMaterial {...getPbrMaterialProps("pouredConcrete", clippingPlanes, { highQuality })} />
                  </mesh>
                  <LoadArrow3D from={[0, 0.98, 0]} to={[0, 0.54, 0]} color="#ef4444" clippingPlanes={clippingPlanes} />
                </group>
              ))}
              {stageIndex >= 4 && (
                <mesh position={[0, -1.15, 0]} scale={[0.9, 1.35, 1.55]}>
                  <sphereGeometry args={[0.88, 16, 12]} />
                  <meshStandardMaterial color="#f97316" transparent opacity={0.28} depthWrite={false} clippingPlanes={clippingPlanes} />
                </mesh>
              )}
              <EngineeringLabelPin pos={[0, 2.35, 0.2]} text="2. Móng băng" show={showLabels} />
            </group>
          )}

          {/* B3: Ribbed Raft Foundation (Móng bè có sườn Hình 1.7) */}
          {(focus === 4 || focus === 3) && stageIndex >= 3 && (
            <group
              position={[2.3, 0.08, 0.4]}
              onClick={(e) => {
                e.stopPropagation();
                onSelectPart({
                  id: "ch1_ribbed_raft",
                  category: "Kết cấu",
                  name: "Móng bè bản dày có dầm sườn (Hình 1.7)",
                  role: "Phân bổ đều tải công trình trên toàn diện tích đáy, kháng lún lệch cao",
                  specs: "Mục 1.3.3.2: Bản đáy + hệ dầm sườn tăng cứng dưới lưới cột",
                });
              }}
            >
              <mesh position={[0, 0.18, 0]} castShadow>
                <boxGeometry args={[3.1, 0.36, 3.1]} />
                <meshStandardMaterial {...getPbrMaterialProps("pouredConcrete", clippingPlanes, { highQuality })} />
              </mesh>
              {/* Crossing stiffener ribs */}
              {[-0.95, 0.95].map((off, idx) => (
                <group key={idx}>
                  <mesh position={[off, 0.54, 0]} castShadow>
                    <boxGeometry args={[0.38, 0.38, 3.05]} />
                    <meshStandardMaterial {...getPbrMaterialProps("tluBlueSteel", clippingPlanes, { highQuality })} />
                  </mesh>
                  <mesh position={[0, 0.54, off]} castShadow>
                    <boxGeometry args={[3.05, 0.38, 0.38]} />
                    <meshStandardMaterial {...getPbrMaterialProps("tluBlueSteel", clippingPlanes, { highQuality })} />
                  </mesh>
                </group>
              ))}
              {[-0.95, 0.95].flatMap((cx) =>
                [-0.95, 0.95].map((cz) => (
                  <mesh key={`${cx}_${cz}`} position={[cx, 1.15, cz]} castShadow>
                    <boxGeometry args={[0.36, 0.95, 0.36]} />
                    <meshStandardMaterial {...getPbrMaterialProps("pouredConcrete", clippingPlanes, { highQuality })} />
                  </mesh>
                ))
              )}
              {stageIndex >= 4 && (
                <mesh position={[0, -2.0, 0]} scale={[1.65, 1.85, 1.65]}>
                  <sphereGeometry args={[1.15, 18, 12]} />
                  <meshStandardMaterial color="#dc2626" transparent opacity={0.22} depthWrite={false} clippingPlanes={clippingPlanes} />
                </mesh>
              )}
              <EngineeringLabelPin pos={[0, 2.35, 0]} text="3. Móng bè có sườn (Bầu ứng suất sâu)" show={showLabels} tone="highlight" />
            </group>
          )}
        </>
      )}
    </group>
  );
};

/* ============================================================================
 * 2. CH.1 (Mục 1.2.2): PHÂN BIỆT NỀN ĐẤT YẾU (Cố kết/Trượt) VS NỀN THẤM (Xói ngầm)
 * ============================================================================ */
export const Ch1WeakVsPermeableSoilScene: React.FC<GeotechSceneProps> = ({
  stageIndex,
  beforeMode,
  highQuality,
  showSoil,
  showStructure,
  showLabels,
  clippingPlanes,
  onSelectPart,
}) => (
  <group>
    <GeologicalBlock
      cutoutMode="front_wide"
      settlementCenterDepression={!beforeMode && stageIndex >= 2 ? 0.55 : 0}
      groundwaterY={-0.65}
      showSoil={showSoil}
      showLabels={showLabels}
      highQuality={highQuality}
      clippingPlanes={clippingPlanes}
      onSelectPart={onSelectPart}
    />
    <SiteSurfaceContext variant="standard" showCabin={false} highQuality={highQuality} clippingPlanes={clippingPlanes} onSelectPart={onSelectPart} />

    {!beforeMode && showStructure && (
      <>
        {/* LEFT SIDE: Nền đất yếu (1.2.2.1) - Embankment loading causing settlement & lateral heave */}
        <group
          position={[-2.6, 0, 0]}
          onClick={(e) => {
            e.stopPropagation();
            onSelectPart({
              id: "weak_soil_side",
              category: "Địa tầng",
              name: "Nền đất yếu (Mục 1.2.2.1: e > 1, cu < 25 kPa)",
              role: "Sức chịu tải thấp, nén lún lớn kéo dài, có nguy cơ trượt trồi hai bên khi chất tải",
              specs: "Hướng xử lý Chương 2: Đầm nén, Đệm cát, Bấc thấm PVD, Cọc cát, CDM",
            });
          }}
        >
          <mesh position={[0, stageIndex >= 2 ? 0.35 : 0.55, 0.2]} castShadow>
            <cylinderGeometry args={[1.35, 1.95, 0.85, 4]} />
            <meshStandardMaterial {...getPbrMaterialProps("topsoil", clippingPlanes, { highQuality })} />
          </mesh>
          <LoadArrow3D from={[0, 1.85, 0.2]} to={[0, 0.95, 0.2]} color="#ef4444" clippingPlanes={clippingPlanes} />
          {stageIndex >= 2 && (
            <>
              <LoadArrow3D from={[-1.4, -0.7, 1.4]} to={[-2.4, 0.25, 1.4]} color="#f97316" clippingPlanes={clippingPlanes} />
              <LoadArrow3D from={[1.4, -0.7, 1.4]} to={[2.4, 0.25, 1.4]} color="#f97316" clippingPlanes={clippingPlanes} />
            </>
          )}
          <EngineeringLabelPin pos={[0, 2.2, 0.2]} text="A. Nền yếu: Lún & Trượt trồi → Ch.2" show={showLabels} tone="warning" />
        </group>

        {/* RIGHT SIDE: Nền thấm (1.2.2.2) - Small weir with ΔH creating piping & uplift */}
        <group
          position={[2.6, 0, 0]}
          onClick={(e) => {
            e.stopPropagation();
            onSelectPart({
              id: "permeable_soil_side",
              category: "Địa tầng",
              name: "Nền thấm cát sỏi / đá nứt nẻ (Mục 1.2.2.2)",
              role: "Chênh cột nước ΔH tạo dòng thấm mất nước, áp lực đẩy ngược và xói ngầm chân đập",
              specs: "Hướng xử lý Chương 3: Khoan phụt vữa màn chống thấm & Tường hào Bentonite",
            });
          }}
        >
          <mesh position={[0, 0.72, 0.2]} castShadow>
            <boxGeometry args={[1.1, 1.45, 2.8]} />
            <meshStandardMaterial {...getPbrMaterialProps("pouredConcrete", clippingPlanes, { highQuality })} />
          </mesh>
          {/* Upstream water block */}
          <mesh position={[-1.05, 0.52, 0.2]}>
            <boxGeometry args={[1.05, 1.0, 2.6]} />
            <meshStandardMaterial color="#0284c7" transparent opacity={0.55} roughness={0.12} clippingPlanes={clippingPlanes} />
          </mesh>
          {stageIndex >= 3 && (
            <>
              <LoadArrow3D from={[-1.1, -0.1, 1.45]} to={[0, -2.2, 1.45]} color="#0ea5e9" clippingPlanes={clippingPlanes} />
              <LoadArrow3D from={[0, -2.2, 1.45]} to={[1.3, 0.15, 1.45]} color="#ef4444" clippingPlanes={clippingPlanes} />
              <LoadArrow3D from={[0, -1.2, 1.45]} to={[0, -0.05, 1.45]} color="#f59e0b" clippingPlanes={clippingPlanes} />
            </>
          )}
          <EngineeringLabelPin pos={[0, 2.0, 0.2]} text="B. Nền thấm: Xói ngầm & Đẩy ngược → Ch.3" show={showLabels} tone="highlight" />
        </group>
      </>
    )}
  </group>
);

/* ============================================================================
 * 3. CH.2 (Mục 2.3.1): THI CÔNG BẤC THẤM ĐỨNG ĐƠN THUẦN (PVD) & ĐỆM CÁT NGANG
 * ============================================================================ */
export const Ch2PvdSandDrainageScene: React.FC<GeotechSceneProps> = ({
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
  const sp = params.pvd_spacing_m ?? 1.2;
  const xs = [-2.2 * (sp / 1.2), -1.1 * (sp / 1.2), 0, 1.1 * (sp / 1.2), 2.2 * (sp / 1.2)];
  const colsDone = stageIndex <= 1 ? 0 : stageIndex === 2 ? 2 : 5;

  return (
    <group>
      <GeologicalBlock
        cutoutMode="front_wide"
        groundwaterY={-0.8}
        showSoil={showSoil}
        showLabels={showLabels}
        highQuality={highQuality}
        clippingPlanes={clippingPlanes}
        onSelectPart={onSelectPart}
      />
      <SiteSurfaceContext variant="standard" highQuality={highQuality} clippingPlanes={clippingPlanes} onSelectPart={onSelectPart} />

      {!beforeMode && showStructure && (
        <>
          {/* B1: Geotextile + lower sand drainage blanket */}
          <mesh position={[0, 0.04, 0.2]} receiveShadow>
            <boxGeometry args={[6.4, 0.06, 4.4]} />
            <meshStandardMaterial color="#e2e8f0" roughness={0.85} clippingPlanes={clippingPlanes} />
          </mesh>
          <mesh position={[0, 0.22, 0.2]} receiveShadow castShadow>
            <boxGeometry args={[6.2, 0.30, 4.2]} />
            <meshStandardMaterial {...getPbrMaterialProps("siltySand", clippingPlanes, { repeat: [3, 3], highQuality })} />
          </mesh>

          {/* B2-B4: Survey pegs + Driven PVD bands with anchor plates */}
          {xs.map((px, i) => (
            <group key={i} position={[px, 0, 1.55]}>
              {i >= colsDone ? (
                /* Survey stake before insertion */
                <mesh position={[0, 0.55, 0]} castShadow>
                  <cylinderGeometry args={[0.04, 0.03, 0.5, 8]} />
                  <meshStandardMaterial color="#ef4444" clippingPlanes={clippingPlanes} />
                </mesh>
              ) : (
                <>
                  {/* Driven PVD strip sticking >=20cm into sand blanket */}
                  <mesh position={[0, -1.65, 0]} castShadow>
                    <boxGeometry args={[0.14, 4.35, 0.035]} />
                    <meshStandardMaterial color="#0284c7" roughness={0.4} clippingPlanes={clippingPlanes} />
                  </mesh>
                  {/* Steel anchor plate left at bottom */}
                  <mesh position={[0, -3.82, 0]} castShadow>
                    <boxGeometry args={[0.24, 0.05, 0.16]} />
                    <meshStandardMaterial {...getPbrMaterialProps("rebarDarkSteel", clippingPlanes, { highQuality })} />
                  </mesh>
                </>
              )}
            </group>
          ))}

          {/* B5: Upper protective sand layer when completed */}
          {stageIndex >= 5 && (
            <mesh position={[0, 0.45, 0.2]} receiveShadow castShadow>
              <boxGeometry args={[5.9, 0.18, 3.9]} />
              <meshStandardMaterial {...getPbrMaterialProps("compactedGravelPad", clippingPlanes, { highQuality })} />
            </mesh>
          )}
        </>
      )}

      {showEquipment && stageIndex >= 2 && stageIndex <= 4 && (
        <PVDMandrelRig
          position={[-0.6, 0.37, 0.6]}
          clippingPlanes={clippingPlanes}
          highQuality={highQuality}
          isPlaying={isPlaying}
          speed={speed}
          onSelectPart={onSelectPart}
        />
      )}

      <EngineeringLabelPin
        pos={[0, 2.2, 1.4]}
        text={stageIndex <= 2 ? "Trục tâm 60×120mm có quả dọi & vạch cm" : stageIndex === 4 ? "Cắt đầu bấc nhô ≥ 20 cm vào đệm cát" : "Lưới bấc thấm PVD hoàn thiện"}
        show={showLabels}
        tone="highlight"
      />
    </group>
  );
};

/* ============================================================================
 * 4. CH.2 (Mục 2.3.2): BẤC THẤM + ĐẮP GIA TẢI TỪNG ĐỢT & QUAN TRẮC CỐ KẾT
 * ============================================================================ */
export const Ch2PvdSurchargeEmbankmentScene: React.FC<GeotechSceneProps> = ({
  stageIndex,
  beforeMode,
  highQuality,
  showSoil,
  showStructure,
  showLabels,
  clippingPlanes,
  onSelectPart,
}) => {
  const lifts = beforeMode ? 0 : Math.min(3, Math.max(0, stageIndex - 1));
  const settlement = lifts * 0.16;

  return (
    <group>
      <GeologicalBlock
        cutoutMode="front_wide"
        settlementCenterDepression={settlement * 1.6}
        groundwaterY={-0.7}
        showSoil={showSoil}
        showLabels={showLabels}
        highQuality={highQuality}
        clippingPlanes={clippingPlanes}
        onSelectPart={onSelectPart}
      />
      <SiteSurfaceContext variant="standard" showCabin={false} highQuality={highQuality} clippingPlanes={clippingPlanes} onSelectPart={onSelectPart} />

      {!beforeMode && showStructure && (
        <>
          <mesh position={[0, 0.16 - settlement * 0.3, 0.2]} receiveShadow>
            <boxGeometry args={[6.4, 0.32, 4.3]} />
            <meshStandardMaterial {...getPbrMaterialProps("siltySand", clippingPlanes, { highQuality })} />
          </mesh>
          {[-2.0, -1.0, 0, 1.0, 2.0].map((px, i) => (
            <mesh key={i} position={[px, -1.85, 1.5]} castShadow>
              <boxGeometry args={[0.12, 4.1, 0.03]} />
              <meshStandardMaterial color="#0284c7" clippingPlanes={clippingPlanes} />
            </mesh>
          ))}

          {/* Multi-stage Embankment Surcharge Lifts (Đợt 1, Đợt 2, Đợt 3) */}
          {[0, 1, 2].map((idx) =>
            lifts > idx ? (
              <mesh
                key={idx}
                position={[0, 0.56 + idx * 0.44 - settlement * 0.35, 0.2]}
                castShadow
                receiveShadow
                onClick={(e) => {
                  e.stopPropagation();
                  onSelectPart({
                    id: `surcharge_lift_${idx + 1}`,
                    category: "Kết cấu",
                    name: `Đất đắp Gia tải Đợt ${idx + 1}`,
                    role: "Tăng tải phân cấp tốc độ ≤ 10–15 cm/ngày chờ cố kết tiêu tán áp lực lỗ rỗng",
                    specs: "Chờ đạt độ cố kết U ≥ 85–90% mới chuyển sang dỡ tải",
                  });
                }}
              >
                <boxGeometry args={[5.6 - idx * 0.75, 0.42, 3.8 - idx * 0.5]} />
                <meshStandardMaterial {...getPbrMaterialProps(idx % 2 === 0 ? "topsoil" : "siltySand", clippingPlanes, { highQuality })} />
              </mesh>
            ) : null
          )}

          {/* Instrumentation: Settlement plates (bàn đo lún) + Piezometer + Toe Inclinometer */}
          {[-1.1, 1.1].map((mx, i) => (
            <group key={i} position={[mx, 0, 0.2]}>
              <mesh position={[0, 0.36, 0]}>
                <boxGeometry args={[0.55, 0.05, 0.55]} />
                <meshStandardMaterial {...getPbrMaterialProps("rebarDarkSteel", clippingPlanes, { highQuality })} />
              </mesh>
              <mesh position={[0, 1.25, 0]} castShadow>
                <cylinderGeometry args={[0.04, 0.04, 1.85, 8]} />
                <meshStandardMaterial color="#f97316" clippingPlanes={clippingPlanes} />
              </mesh>
            </group>
          ))}
          <mesh position={[-3.35, -1.0, 1.4]} castShadow>
            <cylinderGeometry args={[0.06, 0.06, 4.6, 10]} />
            <meshStandardMaterial color="#10b981" clippingPlanes={clippingPlanes} />
          </mesh>
          <EngineeringLabelPin pos={[-3.35, 1.55, 1.4]} text="Inclinometer chân ta-luy" show={showLabels} tone="telemetry" />
          <EngineeringLabelPin pos={[0, 2.35, 0.2]} text="Bàn đo lún nối dài theo từng đợt đắp" show={showLabels} tone="highlight" />
        </>
      )}
    </group>
  );
};

/* ============================================================================
 * 5. CH.2 (Mục 2.6.4): KIỂM TRA CHẤT LƯỢNG CỌC XI MĂNG ĐẤT (Lõi UCS, CPT, Nén tĩnh)
 * ============================================================================ */
export const Ch2SoilCementQcScene: React.FC<GeotechSceneProps> = ({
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
  const qcMode = Math.round(params.qc_method ?? 2);

  return (
    <group>
      <GeologicalBlock
        cutoutMode="front_wide"
        groundwaterY={-1.0}
        showSoil={showSoil}
        showLabels={showLabels}
        highQuality={highQuality}
        clippingPlanes={clippingPlanes}
        onSelectPart={onSelectPart}
      />
      <SiteSurfaceContext variant="standard" showCabin={false} highQuality={highQuality} clippingPlanes={clippingPlanes} onSelectPart={onSelectPart} />

      {!beforeMode && showStructure && (
        <>
          {[-1.5, 0, 1.5].map((cx, i) => (
            <mesh key={i} position={[cx, -2.05, 1.35]} castShadow>
              <cylinderGeometry args={[0.42, 0.42, 4.3, 18]} />
              <meshStandardMaterial {...getPbrMaterialProps("soilcrete", clippingPlanes, { highQuality })} />
            </mesh>
          ))}

          {/* Core drilling sample bar inside center column */}
          {(qcMode === 2 || stageIndex >= 2) && (
            <group position={[0, 0.35, 1.35]}>
              <mesh position={[0, 0.55, 0]} castShadow>
                <cylinderGeometry args={[0.09, 0.09, 1.65, 12]} />
                <meshStandardMaterial color="#f59e0b" roughness={0.5} clippingPlanes={clippingPlanes} />
              </mesh>
              <EngineeringLabelPin pos={[0, 1.65, 0]} text="Mẫu lõi khoan nòng đôi (RQD & nén UCS 28 ngày)" show={showLabels} tone="highlight" />
            </group>
          )}

          {/* Static load reaction beam + counterweights */}
          {(qcMode === 3 || stageIndex >= 3) && (
            <group position={[1.5, 0.52, 1.35]}>
              <mesh position={[0, 0.25, 0]} castShadow>
                <boxGeometry args={[2.2, 0.32, 0.65]} />
                <meshStandardMaterial {...getPbrMaterialProps("tluBlueSteel", clippingPlanes, { highQuality })} />
              </mesh>
              <mesh position={[0, 0.72, 0]} castShadow>
                <boxGeometry args={[1.6, 0.6, 1.2]} />
                <meshStandardMaterial {...getPbrMaterialProps("machineryYellow", clippingPlanes, { highQuality })} />
              </mesh>
              <LoadArrow3D from={[0, 1.85, 0]} to={[0, 1.1, 0]} color="#ef4444" clippingPlanes={clippingPlanes} />
              <EngineeringLabelPin pos={[0, 2.05, 0]} text="Thử nén tĩnh (1,5–2×Ptk)" show={showLabels} />
            </group>
          )}
        </>
      )}

      {showEquipment && (
        <SoilMixingAndJetRig position={[-1.9, 0, 0.3]} mode="dsm" clippingPlanes={clippingPlanes} highQuality={highQuality} onSelectPart={onSelectPart} />
      )}
    </group>
  );
};

/* ============================================================================
 * 6. CH.3 (Mục 3.2.3): PHỤT PHÂN ĐOẠN TRÊN XUỐNG VS DƯỚI LÊN & TUẦN HOÀN
 * ============================================================================ */
export const Ch3GroutingTopDownCirculatingScene: React.FC<GeotechSceneProps> = ({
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
  const mode = Math.round(params.stage_mode ?? 2);

  return (
    <group>
      <GeologicalBlock
        cutoutMode="front_curtain"
        alluvialGravelLayer={false}
        groundwaterY={-0.3}
        showSoil={showSoil}
        showLabels={showLabels}
        highQuality={highQuality}
        clippingPlanes={clippingPlanes}
        onSelectPart={onSelectPart}
      />
      <SiteSurfaceContext variant="dam" showCabin={false} highQuality={highQuality} clippingPlanes={clippingPlanes} onSelectPart={onSelectPart} />

      {!beforeMode && showStructure && (
        <>
          {/* Reaction cap slab */}
          <mesh position={[-0.4, 0.22, 1.2]} castShadow>
            <boxGeometry args={[5.4, 0.44, 2.6]} />
            <meshStandardMaterial {...getPbrMaterialProps("pouredConcrete", clippingPlanes, { highQuality })} />
          </mesh>

          {/* Left Borehole: Top-Down 3 zones (Stage 1 shallow -> Stage 2 mid -> Stage 3 deep) */}
          <group position={[-1.4, 0, 1.4]}>
            {[0, 1, 2].map((seg) =>
              stageIndex >= seg + 1 ? (
                <mesh key={seg} position={[0, -0.75 - seg * 1.45, 0]} castShadow>
                  <cylinderGeometry args={[0.32 + seg * 0.04, 0.32 + seg * 0.04, 1.35, 16]} />
                  <meshStandardMaterial color="#059669" roughness={0.65} clippingPlanes={clippingPlanes} />
                </mesh>
              ) : null
            )}
            <EngineeringLabelPin pos={[0, 1.2, 0]} text="Phụt Từ trên xuống (2,5–5m/đợt)" show={showLabels} />
          </group>

          {/* Right Borehole: Bottom-Up + Circulating Return Pipe (2 tubes) */}
          <group position={[1.1, 0, 1.4]}>
            {/* Down supply tube & up return tube */}
            <mesh position={[-0.08, -1.8, 0]}>
              <cylinderGeometry args={[0.05, 0.05, 4.6, 10]} />
              <meshStandardMaterial color="#0284c7" metalness={0.5} clippingPlanes={clippingPlanes} />
            </mesh>
            {mode === 2 && (
              <mesh position={[0.08, -1.7, 0]}>
                <cylinderGeometry args={[0.04, 0.04, 4.4, 10]} />
                <meshStandardMaterial color="#f59e0b" metalness={0.5} clippingPlanes={clippingPlanes} />
              </mesh>
            )}
            {/* Packer ring sliding bottom-to-top */}
            <mesh position={[0, stageIndex <= 1 ? -3.4 : stageIndex === 2 ? -2.2 : -1.0, 0]} castShadow>
              <cylinderGeometry args={[0.18, 0.18, 0.38, 16]} />
              <meshStandardMaterial color="#dc2626" roughness={0.3} clippingPlanes={clippingPlanes} />
            </mesh>
            {[0, 1, 2].map((seg) =>
              stageIndex >= seg + 1 ? (
                <mesh key={seg} position={[0, -3.55 + seg * 1.3, 0]} castShadow>
                  <cylinderGeometry args={[0.35, 0.35, 1.22, 16]} />
                  <meshStandardMaterial color="#0d9488" roughness={0.6} clippingPlanes={clippingPlanes} />
                </mesh>
              ) : null
            )}
            <EngineeringLabelPin
              pos={[0, 1.2, 0]}
              text={mode === 2 ? "Phụt Từ dưới lên (Tuần hoàn ống hồi)" : "Phụt Từ dưới lên (1 chiều)"}
              show={showLabels}
              tone="highlight"
            />
          </group>
        </>
      )}

      {showEquipment && (
        <GroutMixingStation position={[3.8, 0.04, -1.0]} hoseTargetWorldOffset={[-2.6, 0.45, 2.3]} clippingPlanes={clippingPlanes} highQuality={highQuality} onSelectPart={onSelectPart} />
      )}
    </group>
  );
};

/* ============================================================================
 * 7. CH.3 (Mục 3.3.9 – Bảng 3.7): SỰ CỐ KHOAN PHỤT & XỬ LÝ
 * ============================================================================ */
export const Ch3GroutingIncidentsTable37Scene: React.FC<GeotechSceneProps> = ({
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
  const inc = Math.round(params.incident_type ?? 1);

  return (
    <group>
      <GeologicalBlock cutoutMode="front_curtain" groundwaterY={-0.75} showSoil={showSoil} showLabels={showLabels} highQuality={highQuality} clippingPlanes={clippingPlanes} onSelectPart={onSelectPart} />
      <SiteSurfaceContext variant="standard" showCabin={false} highQuality={highQuality} clippingPlanes={clippingPlanes} onSelectPart={onSelectPart} />

      {!beforeMode && showStructure && (
        <>
          {[-1.3, 1.2].map((xPos, i) => (
            <group key={i} position={[xPos, -1.7, 1.4]}>
              <mesh castShadow>
                <cylinderGeometry args={[0.1, 0.1, 4.4, 14]} />
                <meshStandardMaterial {...getPbrMaterialProps("tluBlueSteel", clippingPlanes, { highQuality })} />
              </mesh>
              <mesh>
                <cylinderGeometry args={[0.18, 0.18, 3.8, 14]} />
                <meshStandardMaterial color="#a8a29e" transparent opacity={0.45} clippingPlanes={clippingPlanes} />
              </mesh>
            </group>
          ))}

          {/* Incident 1: Grout blowing up along outer sleeve */}
          {inc === 1 && (
            <group position={[-1.3, 0.12, 1.4]}>
              <mesh position={[0, 0.1, 0]} castShadow>
                <cylinderGeometry args={[0.55, 0.25, 0.35, 16]} />
                <meshStandardMaterial color="#ef4444" roughness={0.6} clippingPlanes={clippingPlanes} />
              </mesh>
              <LoadArrow3D from={[0.25, -1.4, 0.2]} to={[0.3, 0.45, 0.2]} color="#ef4444" clippingPlanes={clippingPlanes} />
              <EngineeringLabelPin pos={[0, 1.35, 0]} text="Sự cố Bảng 3.7: Trào ngoài vữa chèn → Chờ 7 ngày!" show={showLabels} tone="warning" />
            </group>
          )}

          {/* Incident 2: Surface fissure eruption */}
          {inc === 2 && (
            <group position={[0.2, 0.15, 1.4]}>
              <mesh position={[0, -0.9, 0]} rotation={[0, 0, -0.55]}>
                <boxGeometry args={[2.1, 0.14, 0.4]} />
                <meshStandardMaterial color="#ef4444" clippingPlanes={clippingPlanes} />
              </mesh>
              <LoadArrow3D from={[-0.7, -1.6, 0.2]} to={[0.6, 0.45, 0.2]} color="#ef4444" clippingPlanes={clippingPlanes} />
              <EngineeringLabelPin pos={[0.4, 1.25, 0]} text="Trào vữa mặt đất → Giảm áp, bơm vữa đặc / ngắt quãng" show={showLabels} tone="warning" />
            </group>
          )}

          {/* Incident 3: Cross-hole interconnection through gravel */}
          {inc === 3 && (
            <group position={[0, -1.8, 1.4]}>
              <mesh rotation={[0, 0, Math.PI / 2]}>
                <cylinderGeometry args={[0.2, 0.2, 2.5, 12]} />
                <meshStandardMaterial color="#f59e0b" clippingPlanes={clippingPlanes} />
              </mesh>
              <LoadArrow3D from={[-1.0, 0, 0.25]} to={[1.0, 0, 0.25]} color="#f59e0b" clippingPlanes={clippingPlanes} />
              <EngineeringLabelPin pos={[0, 1.85, 0]} text="Thông hố khoan kế bên → Đóng van nút / phụt song song" show={showLabels} tone="warning" />
            </group>
          )}
        </>
      )}

      {showEquipment && (
        <GroutMixingStation position={[3.6, 0.04, -1.2]} hoseTargetWorldOffset={[-4.8, 0.4, 2.5]} clippingPlanes={clippingPlanes} highQuality={highQuality} onSelectPart={onSelectPart} />
      )}
    </group>
  );
};

/* ============================================================================
 * 8. CH.4 (Mục 4.1.2): CHẾ TẠO, VẬN CHUYỂN, CẨU 2 ĐIỂM 0,21L & HÀN NỐI BẢN MÃ
 * ============================================================================ */
export const Ch4PrecastLiftingSplicingScene: React.FC<GeotechSceneProps> = ({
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
  const angleDeg = beforeMode ? 0 : stageIndex <= 1 ? 0 : stageIndex === 2 ? 25 : stageIndex === 3 ? 88 : Math.round(params.lift_angle ?? 90);
  const rad = THREE.MathUtils.degToRad(angleDeg);

  return (
    <group>
      <GeologicalBlock cutoutMode="front_wide" groundwaterY={-1.8} showSoil={showSoil} showLabels={showLabels} highQuality={highQuality} clippingPlanes={clippingPlanes} onSelectPart={onSelectPart} />
      <SiteSurfaceContext variant="standard" showCabin={false} showTripod tripodPos={[-3.4, 0, 1.9]} highQuality={highQuality} clippingPlanes={clippingPlanes} onSelectPart={onSelectPart} />

      {!beforeMode && showStructure && (
        <>
          {/* Timber dunnage sleepers at 0.21L on trailer / yard */}
          {[-1.8, 1.6].map((kx, i) => (
            <mesh key={i} position={[kx, 0.14, 1.2]} castShadow>
              <boxGeometry args={[0.35, 0.28, 1.2]} />
              <meshStandardMaterial color="#92400e" roughness={0.85} clippingPlanes={clippingPlanes} />
            </mesh>
          ))}

          {/* Rotating 6m precast square RC pile around hinge */}
          <group
            position={[0.2, 0.45 + (angleDeg > 40 ? 2.4 : 0), 1.2]}
            rotation={[0, 0, rad - Math.PI / 2]}
            onClick={(e) => {
              e.stopPropagation();
              onSelectPart({
                id: "precast_021l_pile",
                category: "Kết cấu",
                name: "Cọc BTCT 35×35 cm & 2 Điểm cẩu 0,21L",
                role: "Bố trí tai cẩu/con kê đúng 0,207L cân bằng mô-men âm – dương chống gãy cọc",
                specs: "Mục 4.1.2: Cẩu ≥ 70–100% R28; hàn nối bản mã 4 mặt đối xứng cách đất ~50 cm",
              });
            }}
          >
            <mesh castShadow>
              <boxGeometry args={[0.36, 5.4, 0.36]} />
              <meshStandardMaterial {...getPbrMaterialProps("pouredConcrete", clippingPlanes, { highQuality })} />
            </mesh>
            {/* Steel splice cap plate & 0.21L lifting lug rings */}
            <mesh position={[0, 2.71, 0]}>
              <boxGeometry args={[0.38, 0.08, 0.38]} />
              <meshStandardMaterial {...getPbrMaterialProps("tluBlueSteel", clippingPlanes, { highQuality })} />
            </mesh>
            {[-1.55, 1.55].map((ly, idx) => (
              <mesh key={idx} position={[0, ly, 0]}>
                <boxGeometry args={[0.42, 0.14, 0.42]} />
                <meshStandardMaterial color="#f59e0b" clippingPlanes={clippingPlanes} />
              </mesh>
            ))}
          </group>

          {/* Lower already-driven segment + welded splice seam in stage 4 */}
          {stageIndex >= 4 && (
            <group position={[0.2, -1.6, 1.2]}>
              <mesh castShadow>
                <boxGeometry args={[0.36, 3.8, 0.36]} />
                <meshStandardMaterial {...getPbrMaterialProps("pouredConcrete", clippingPlanes, { highQuality })} />
              </mesh>
              <mesh position={[0, 1.92, 0]}>
                <boxGeometry args={[0.40, 0.14, 0.40]} />
                <meshStandardMaterial color="#ef4444" clippingPlanes={clippingPlanes} />
              </mesh>
              <EngineeringLabelPin pos={[0.7, 0.55, 0.2]} text="Hàn nối bản mã đối xứng (cách đất ~50cm)" show={showLabels} tone="warning" />
            </group>
          )}
        </>
      )}

      {showEquipment && (
        <CrawlerCrane position={[3.3, 0, -1.6]} hookLocalTarget={[-3.0, 2.5, 2.8]} clippingPlanes={clippingPlanes} highQuality={highQuality} onSelectPart={onSelectPart} />
      )}
      <EngineeringLabelPin pos={[-0.4, 1.4, 1.3]} text="Điểm cẩu / kê chuẩn 0,21L + 2 Máy kinh vĩ" show={showLabels} tone="highlight" />
    </group>
  );
};

/* ============================================================================
 * 9. CH.4 (Mục 4.2.5 – Hình 4.19): CỌC KHOAN NHỒI PHƯƠNG PHÁP KHÔ / FULL CASING
 * ============================================================================ */
export const Ch4BoredPileDryMethodScene: React.FC<GeotechSceneProps> = ({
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
  const casingMode = Math.round(params.casing_mode ?? 2);

  return (
    <group>
      <GeologicalBlock cutoutMode="front_borehole" groundwaterY={-3.8} showSoil={showSoil} showLabels={showLabels} highQuality={highQuality} clippingPlanes={clippingPlanes} onSelectPart={onSelectPart} />
      <SiteSurfaceContext variant="standard" showCabin={false} highQuality={highQuality} clippingPlanes={clippingPlanes} onSelectPart={onSelectPart} />

      {!beforeMode && showStructure && (
        <>
          {/* Full steel casing down whole hole (mode 2, withdrawn at stage 4) */}
          {casingMode === 2 && stageIndex <= 3 && (
            <mesh position={[0, -2.1 + (stageIndex === 3 ? 0.9 : 0), 1.45]} castShadow>
              <cylinderGeometry args={[0.56, 0.56, 4.9, 24, 1, true]} />
              <meshStandardMaterial {...getPbrMaterialProps("larsenRustSteel", clippingPlanes, { highQuality })} side={THREE.DoubleSide} />
            </mesh>
          )}

          {/* Stage 2+: Rebar cage */}
          {stageIndex >= 2 && (
            <group position={[0, -2.15, 1.45]}>
              {[0, 1, 2, 3, 4, 5].map((r) => (
                <mesh key={r} position={[0.36 * Math.cos((r * Math.PI) / 3), 0, 0.36 * Math.sin((r * Math.PI) / 3)]}>
                  <cylinderGeometry args={[0.024, 0.024, 4.4, 8]} />
                  <meshStandardMaterial {...getPbrMaterialProps("rebarDarkSteel", clippingPlanes, { highQuality })} />
                </mesh>
              ))}
            </group>
          )}

          {/* Stage 3+: Concrete filling cleanly without bentonite */}
          {stageIndex >= 3 && (
            <mesh position={[0, stageIndex >= 4 ? -2.15 : -3.1, 1.45]} castShadow>
              <cylinderGeometry args={[0.50, 0.50, stageIndex >= 4 ? 4.5 : 2.6, 24]} />
              <meshStandardMaterial {...getPbrMaterialProps("pouredConcrete", clippingPlanes, { highQuality })} />
            </mesh>
          )}

          <EngineeringLabelPin
            pos={[0, 1.25, 1.45]}
            text={casingMode === 2 ? "Hình 4.19: Ống vách thép hết chiều sâu (Không Bentonite)" : "Hình 4.19: Hố khoan khô ổn định"}
            show={showLabels}
            tone="highlight"
          />
        </>
      )}

      {showEquipment && (
        <RotaryDrillingRig position={[-2.2, 0, -0.4]} isPlaying={isPlaying} speed={speed} activeDrilling={stageIndex <= 2} clippingPlanes={clippingPlanes} highQuality={highQuality} onSelectPart={onSelectPart} />
      )}
      {showEquipment && stageIndex >= 3 && (
        <ConcreteMixerTruck position={[3.3, 0, -1.0]} clippingPlanes={clippingPlanes} highQuality={highQuality} onSelectPart={onSelectPart} />
      )}
    </group>
  );
};

/* ============================================================================
 * 10. CH.4 (Mục 4.2.7.3): KIỂM TRA CHẤT LƯỢNG CỌC (Siêu âm, PIT, PDA & Osterberg)
 * ============================================================================ */
export const Ch4BoredPileQcTestingScene: React.FC<GeotechSceneProps> = ({
  beforeMode,
  highQuality,
  showSoil,
  showStructure,
  showLabels,
  params,
  clippingPlanes,
  onSelectPart,
}) => {
  const mode = Math.round(params.qc_test_mode ?? 4);
  const pulseRef = useRef<THREE.Mesh>(null);
  useFrame(({ clock }) => {
    if (pulseRef.current) {
      const s = 0.8 + 0.35 * Math.sin(clock.getElapsedTime() * 4);
      pulseRef.current.scale.set(s, 1, s);
    }
  });

  return (
    <group>
      <GeologicalBlock cutoutMode="front_borehole" groundwaterY={-1.2} showSoil={showSoil} showLabels={showLabels} highQuality={highQuality} clippingPlanes={clippingPlanes} onSelectPart={onSelectPart} />
      <SiteSurfaceContext variant="standard" showCabin={false} highQuality={highQuality} clippingPlanes={clippingPlanes} onSelectPart={onSelectPart} />

      {!beforeMode && showStructure && (
        <group position={[0, 0, 1.45]}>
          {/* Cutaway half-transparent completed pile */}
          <mesh position={[0, -2.25, 0]} castShadow>
            <cylinderGeometry args={[0.52, 0.52, 4.7, 24]} />
            <meshStandardMaterial {...getPbrMaterialProps("pouredConcrete", clippingPlanes, { highQuality })} transparent opacity={0.78} />
          </mesh>

          {/* 1: Cross-hole Sonic Logging tubes & probes */}
          {(mode === 1 || mode === 4) && (
            <>
              {[-0.26, 0.26].map((tx, i) => (
                <group key={i} position={[tx, -2.0, 0]}>
                  <mesh>
                    <cylinderGeometry args={[0.04, 0.04, 5.1, 10]} />
                    <meshStandardMaterial color="#0ea5e9" clippingPlanes={clippingPlanes} />
                  </mesh>
                  <mesh position={[0, -0.4, 0]}>
                    <cylinderGeometry args={[0.06, 0.06, 0.25, 10]} />
                    <meshStandardMaterial color="#f59e0b" clippingPlanes={clippingPlanes} />
                  </mesh>
                </group>
              ))}
              <EngineeringLabelPin pos={[-1.4, -2.1, 0.2]} text="Siêu âm truyền qua CSL (phát hiện rỗ/thắt)" show={showLabels} />
            </>
          )}

          {/* 2: PIT impact hammer + wave */}
          {(mode === 2 || mode === 4) && (
            <group position={[0, 0.25, 0]}>
              <mesh position={[0.18, 0.25, 0]} rotation={[0, 0, 0.45]}>
                <boxGeometry args={[0.25, 0.12, 0.12]} />
                <meshStandardMaterial color="#f97316" clippingPlanes={clippingPlanes} />
              </mesh>
              <mesh ref={pulseRef} position={[0, -0.8, 0]} rotation={[Math.PI / 2, 0, 0]}>
                <torusGeometry args={[0.38, 0.04, 10, 20]} />
                <meshStandardMaterial color="#38bdf8" clippingPlanes={clippingPlanes} />
              </mesh>
            </group>
          )}

          {/* 3/4: Static Reaction Frame + Osterberg O-Cell near pile toe */}
          {(mode >= 3) && (
            <>
              <group position={[0, 0.35, 0]}>
                <mesh position={[0, 0.35, 0]} castShadow>
                  <boxGeometry args={[3.4, 0.35, 0.65]} />
                  <meshStandardMaterial {...getPbrMaterialProps("tluBlueSteel", clippingPlanes, { highQuality })} />
                </mesh>
                <LoadArrow3D from={[0, 1.45, 0]} to={[0, 0.55, 0]} color="#ef4444" clippingPlanes={clippingPlanes} />
                <EngineeringLabelPin pos={[0, 1.65, 0]} text="Nén tĩnh ≥ 2×Ptk & Biến dạng lớn PDA" show={showLabels} tone="highlight" />
              </group>
              {/* Osterberg Cell bi-directional jack near pile bottom */}
              <group position={[0, -4.1, 0]}>
                <mesh castShadow>
                  <cylinderGeometry args={[0.50, 0.50, 0.28, 18]} />
                  <meshStandardMaterial color="#dc2626" metalness={0.6} roughness={0.3} clippingPlanes={clippingPlanes} />
                </mesh>
                <LoadArrow3D from={[0.7, 0.12, 0]} to={[0.7, 0.95, 0]} color="#10b981" clippingPlanes={clippingPlanes} />
                <LoadArrow3D from={[0.7, -0.12, 0]} to={[0.7, -0.95, 0]} color="#f59e0b" clippingPlanes={clippingPlanes} />
                <EngineeringLabelPin pos={[1.5, -0.2, 0]} text="Hộp kích Osterberg (O-Cell 2 chiều)" show={showLabels} tone="warning" />
              </group>
            </>
          )}
        </group>
      )}
    </group>
  );
};

/* ============================================================================
 * 11. CH.4 (Mục 4.2.8): SỰ CỐ & KHUYẾT TẬT CỌC KHOAN NHỒI (4 tình huống)
 * ============================================================================ */
export const Ch4BoredPileDefectsScene: React.FC<GeotechSceneProps> = ({
  beforeMode,
  highQuality,
  showSoil,
  showStructure,
  showLabels,
  params,
  clippingPlanes,
  onSelectPart,
}) => {
  const defect = Math.round(params.defect_case ?? 3);

  return (
    <group>
      <GeologicalBlock cutoutMode="front_borehole" groundwaterY={-0.7} showSoil={showSoil} showLabels={showLabels} highQuality={highQuality} clippingPlanes={clippingPlanes} onSelectPart={onSelectPart} />
      <SiteSurfaceContext variant="standard" showCabin={false} highQuality={highQuality} clippingPlanes={clippingPlanes} onSelectPart={onSelectPart} />

      {!beforeMode && showStructure && (
        <group position={[0, 0, 1.45]}>
          {/* Base shaft */}
          <mesh position={[0, -2.2, 0]} castShadow>
            <cylinderGeometry args={[defect === 3 ? 0.28 : 0.48, 0.48, 4.4, 20]} />
            <meshStandardMaterial {...getPbrMaterialProps("pouredConcrete", clippingPlanes, { highQuality })} />
          </mesh>

          {defect === 1 && (
            <>
              {/* Soil wall collapse cavity */}
              <mesh position={[0.45, -1.6, 0]}>
                <sphereGeometry args={[0.68, 16, 12]} />
                <meshStandardMaterial {...getPbrMaterialProps("softMud", clippingPlanes, { highQuality })} />
              </mesh>
              <EngineeringLabelPin pos={[0.8, -0.8, 0.3]} text="1. Sập vách hố khoan (Bentontite thấp / piston)" show={showLabels} tone="warning" />
            </>
          )}

          {defect === 2 && (
            <>
              {/* Uplifted/floating rebar cage above top */}
              <group position={[0, -0.2, 0]}>
                {[0, 1, 2, 3, 4, 5].map((r) => (
                  <mesh key={r} position={[0.35 * Math.cos((r * Math.PI) / 3), 0, 0.35 * Math.sin((r * Math.PI) / 3)]}>
                    <cylinderGeometry args={[0.025, 0.025, 3.6, 8]} />
                    <meshStandardMaterial color="#ef4444" clippingPlanes={clippingPlanes} />
                  </mesh>
                ))}
              </group>
              <LoadArrow3D from={[0.7, -0.6, 0.2]} to={[0.7, 1.2, 0.2]} color="#ef4444" clippingPlanes={clippingPlanes} />
              <EngineeringLabelPin pos={[0, 1.9, 0]} text="2. Đẩy trồi lồng thép → Phải neo giữ 6–8 thanh chủ" show={showLabels} tone="warning" />
            </>
          )}

          {defect === 3 && (
            <>
              {/* Necking & Bentonite pocket pinched in shaft from lifted tremie */}
              <mesh position={[0, -2.15, 0]}>
                <cylinderGeometry args={[0.62, 0.62, 0.72, 18]} />
                <meshStandardMaterial color="#ca8a04" clippingPlanes={clippingPlanes} />
              </mesh>
              <mesh position={[0, 0.6, 0]}>
                <cylinderGeometry args={[0.12, 0.12, 2.9, 12]} />
                <meshStandardMaterial color="#ef4444" clippingPlanes={clippingPlanes} />
              </mesh>
              <EngineeringLabelPin pos={[0, 1.35, 0]} text="3. Hở miệng Tremie → Kẹp bùn & thắt eo thân cọc!" show={showLabels} tone="warning" />
            </>
          )}

          {defect === 4 && (
            <>
              {/* Thick soft toe sediment (> 10cm) reducing Qp */}
              <mesh position={[0, -4.35, 0]}>
                <cylinderGeometry args={[0.58, 0.58, 0.65, 18]} />
                <meshStandardMaterial {...getPbrMaterialProps("softMud", clippingPlanes, { highQuality })} />
              </mesh>
              <EngineeringLabelPin pos={[0, -3.5, 0.4]} text="4. Lẫn bùn đáy >10 cm → Giảm mạnh sức chống mũi!" show={showLabels} tone="warning" />
            </>
          )}
        </group>
      )}
    </group>
  );
};

/* ============================================================================
 * 12. CH.5 (Mục 5.1 – 5.2.1): ĐÀO HỐ MÓNG MÁI DỐC / BẬC THANG & THOÁT NƯỚC
 * ============================================================================ */
export const Ch5OpenCutSlopeDewateringScene: React.FC<GeotechSceneProps> = ({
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
  const m = params.slope_ratio ?? 1.1;

  return (
    <group>
      <GeologicalBlock
        cutoutMode="central_pit"
        pitDepth={beforeMode ? 0 : stageIndex >= 2 ? 2.6 : 1.0}
        pitDrawdownY={-2.9}
        groundwaterY={-1.5}
        showSoil={showSoil}
        showLabels={showLabels}
        highQuality={highQuality}
        clippingPlanes={clippingPlanes}
        onSelectPart={onSelectPart}
      />
      <SiteSurfaceContext variant="standard" showCabin={false} highQuality={highQuality} clippingPlanes={clippingPlanes} onSelectPart={onSelectPart} />

      {!beforeMode && showStructure && (
        <>
          {/* Benched sloped banks inside pit perimeter */}
          {[-2.15, 2.15].map((sx, i) => (
            <mesh key={i} position={[sx, -1.25, 0]} rotation={[0, 0, i === 0 ? -Math.atan(1 / m) * 0.45 : Math.atan(1 / m) * 0.45]} castShadow>
              <boxGeometry args={[1.35, 2.75, 4.9]} />
              <meshStandardMaterial {...getPbrMaterialProps("topsoil", clippingPlanes, { highQuality })} />
            </mesh>
          ))}
          {/* Surface perimeter runoff berm + corner sump pump (Hố tụ bơm) */}
          {stageIndex >= 3 && (
            <group position={[1.3, -2.55, 1.55]}>
              <mesh castShadow>
                <cylinderGeometry args={[0.35, 0.35, 0.65, 14]} />
                <meshStandardMaterial color="#0284c7" metalness={0.5} clippingPlanes={clippingPlanes} />
              </mesh>
              <mesh position={[0.45, 1.55, 0]} rotation={[0, 0, -0.35]}>
                <cylinderGeometry args={[0.06, 0.06, 3.1, 10]} />
                <meshStandardMaterial color="#0ea5e9" clippingPlanes={clippingPlanes} />
              </mesh>
              <EngineeringLabelPin pos={[0, 0.7, 0.3]} text="Hố ga tụ bơm hạ nước đáy" show={showLabels} tone="telemetry" />
            </group>
          )}
          <EngineeringLabelPin pos={[-2.4, 0.9, 0.5]} text={`Mái dốc 1:${m.toFixed(1)} & Rãnh thoát nước`} show={showLabels} tone="highlight" />
        </>
      )}

      {showEquipment && (
        <HydraulicExcavator position={[3.7, 0, -0.8]} rotationY={-Math.PI * 0.85} clippingPlanes={clippingPlanes} highQuality={highQuality} onSelectPart={onSelectPart} />
      )}
    </group>
  );
};

/* ============================================================================
 * 13. CH.5 (Mục 5.2.3.3 & 5.3.5): TOP-DOWN KINGPOST & 3 SỰ CỐ HỐ MÓNG ĐÔ THỊ
 * ============================================================================ */
export const Ch5ExcavationTopDownHazardsScene: React.FC<GeotechSceneProps> = ({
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
  const isHazard = Math.round(params.mode_5b ?? 1) === 2;
  const wallDeflect = isHazard ? 0.16 : 0.0;

  return (
    <group>
      <GeologicalBlock
        cutoutMode="central_pit"
        pitDepth={beforeMode ? 0 : stageIndex >= 2 ? 3.5 : 1.6}
        pitDrawdownY={isHazard ? -1.8 : -3.7}
        groundwaterY={-1.0}
        showSoil={showSoil}
        showLabels={showLabels}
        highQuality={highQuality}
        clippingPlanes={clippingPlanes}
        onSelectPart={onSelectPart}
      />
      <SiteSurfaceContext variant="urban" showCabin={false} highQuality={highQuality} clippingPlanes={clippingPlanes} onSelectPart={onSelectPart} />

      {!beforeMode && showStructure && (
        <>
          {/* Diaphragm walls (bending inward if Hazard mode) */}
          {[-2.85, 2.85].map((wx, i) => (
            <mesh key={i} position={[wx, -2.0, 0]} rotation={[0, 0, (i === 0 ? -1 : 1) * wallDeflect]} castShadow>
              <boxGeometry args={[0.26, 5.2, 5.2]} />
              <meshStandardMaterial {...getPbrMaterialProps("pouredConcrete", clippingPlanes, { highQuality })} />
            </mesh>
          ))}

          {!isHazard ? (
            <>
              {/* Top-Down permanent concrete slab bracing (Tầng trệt & B1) + Kingposts */}
              {[-1.5, 1.5].map((kx, i) => (
                <mesh key={i} position={[kx, -1.5, 0.2]} castShadow>
                  <boxGeometry args={[0.28, 4.4, 0.28]} />
                  <meshStandardMaterial {...getPbrMaterialProps("tluBlueSteel", clippingPlanes, { highQuality })} />
                </mesh>
              ))}
              <mesh position={[0, 0.18, 0]} castShadow>
                <boxGeometry args={[5.6, 0.26, 4.9]} />
                <meshStandardMaterial {...getPbrMaterialProps("pouredConcrete", clippingPlanes, { highQuality })} />
              </mesh>
              {stageIndex >= 2 && (
                <mesh position={[0, -1.75, 0]} castShadow>
                  <boxGeometry args={[5.6, 0.24, 4.9]} />
                  <meshStandardMaterial {...getPbrMaterialProps("pouredConcrete", clippingPlanes, { highQuality })} />
                </mesh>
              )}
              <EngineeringLabelPin pos={[0, 0.95, 0.4]} text="Sàn Top-Down + Cột Kingpost truyền tải vĩnh cửu" show={showLabels} tone="highlight" />
            </>
          ) : (
            <>
              {/* Hazard visualization: interlock piping sand boil + bottom heave */}
              <mesh position={[-2.25, -1.75, 1.3]} rotation={[0, 0, -0.4]}>
                <cylinderGeometry args={[0.22, 0.35, 1.4, 12]} />
                <meshStandardMaterial color="#f59e0b" clippingPlanes={clippingPlanes} />
              </mesh>
              <mesh position={[0, -3.15, 0]}>
                <sphereGeometry args={[1.25, 16, 12]} />
                <meshStandardMaterial color="#ef4444" transparent opacity={0.55} clippingPlanes={clippingPlanes} />
              </mesh>
              <LoadArrow3D from={[-2.85, -1.4, 1.3]} to={[-1.7, -2.0, 1.3]} color="#ef4444" clippingPlanes={clippingPlanes} />
              <LoadArrow3D from={[0, -3.9, 0.6]} to={[0, -2.3, 0.6]} color="#ef4444" clippingPlanes={clippingPlanes} />
              <EngineeringLabelPin pos={[0, -1.2, 0.8]} text="Cảnh báo Mục 5.3.5: Rò khớp cừ chảy cát & Trồi bùn đáy!" show={showLabels} tone="warning" />
            </>
          )}
        </>
      )}
    </group>
  );
};

/* ============================================================================
 * 14. CH.6 (Mục 6.4 – 6.5): GIÁM SÁT IOT (Lún, Inclinometer, Piezometer) & DMS–GIS
 * ============================================================================ */
export const Ch6IotDmsGisMonitoringScene: React.FC<GeotechSceneProps> = ({
  beforeMode,
  highQuality,
  showSoil,
  showStructure,
  showLabels,
  params,
  clippingPlanes,
  onSelectPart,
}) => {
  const alertLvl = Math.round(params.alert_level ?? 2);
  const beaconColor = alertLvl === 1 ? "#10b981" : alertLvl === 2 ? "#f59e0b" : "#ef4444";

  return (
    <group>
      <GeologicalBlock cutoutMode="central_pit" pitDepth={2.8} groundwaterY={-1.0} showSoil={showSoil} showLabels={showLabels} highQuality={highQuality} clippingPlanes={clippingPlanes} onSelectPart={onSelectPart} />
      <SiteSurfaceContext variant="urban" highQuality={highQuality} clippingPlanes={clippingPlanes} onSelectPart={onSelectPart} />

      {!beforeMode && showStructure && (
        <>
          {/* Diaphragm walls + Struts */}
          {[-2.85, 2.85].map((wx, i) => (
            <mesh key={i} position={[wx, -1.9, 0]} castShadow>
              <boxGeometry args={[0.24, 4.8, 5.2]} />
              <meshStandardMaterial {...getPbrMaterialProps("pouredConcrete", clippingPlanes, { highQuality })} />
            </mesh>
          ))}

          {/* Inclinometer casing behind retaining wall */}
          <group position={[-3.3, -1.7, 1.3]}>
            <mesh>
              <cylinderGeometry args={[0.075, 0.075, 5.2, 12]} />
              <meshStandardMaterial color="#10b981" clippingPlanes={clippingPlanes} />
            </mesh>
            <EngineeringLabelPin pos={[-0.3, 1.15, 0]} text="Inclinometer đo chuyển vị δ(z)" show={showLabels} tone="telemetry" />
          </group>

          {/* Vibration Geophone at neighboring building base */}
          <group position={[-4.8, 0.25, 0.9]}>
            <mesh castShadow>
              <boxGeometry args={[0.35, 0.24, 0.35]} />
              <meshStandardMaterial color={beaconColor} clippingPlanes={clippingPlanes} />
            </mesh>
            <EngineeringLabelPin pos={[0, 0.65, 0]} text="Geophone rung nhà dân (<5 mm/s)" show={showLabels} tone={alertLvl === 3 ? "warning" : "telemetry"} />
          </group>

          {/* Piezometer in pit aquifer */}
          <group position={[1.3, -2.9, 1.2]}>
            <mesh>
              <cylinderGeometry args={[0.09, 0.09, 0.38, 12]} />
              <meshStandardMaterial color="#0ea5e9" clippingPlanes={clippingPlanes} />
            </mesh>
            <EngineeringLabelPin pos={[0.2, 0.6, 0]} text="Piezometer áp lực lỗ rỗng (Giả lập)" show={showLabels} tone="telemetry" />
          </group>

          {/* Solar LoRaWAN Gateway transmitting to DMS-GIS Cloud */}
          <group position={[3.9, 0.05, 1.8]}>
            <mesh position={[0, 1.4, 0]} castShadow>
              <cylinderGeometry args={[0.07, 0.09, 2.8, 12]} />
              <meshStandardMaterial {...getPbrMaterialProps("tluBlueSteel", clippingPlanes, { highQuality })} />
            </mesh>
            <mesh position={[0, 2.85, 0]} rotation={[0.45, 0, 0]} castShadow>
              <boxGeometry args={[0.85, 0.05, 0.6]} />
              <meshStandardMaterial color="#1d4ed8" metalness={0.5} clippingPlanes={clippingPlanes} />
            </mesh>
            <mesh position={[0, 3.25, 0]}>
              <sphereGeometry args={[0.16, 14, 12]} />
              <meshStandardMaterial color={beaconColor} emissive={beaconColor} emissiveIntensity={0.6} clippingPlanes={clippingPlanes} />
            </mesh>
            <EngineeringLabelPin pos={[0, 3.65, 0]} text="Trạm LoRaWAN → DMS / GIS / Digital Twin" show={showLabels} tone={alertLvl === 3 ? "warning" : "highlight"} />
          </group>
        </>
      )}
    </group>
  );
};
