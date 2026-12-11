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
  DiaphragmGrabRig,
  GroutMixingStation,
  HydraulicExcavator,
  InclinedAnchorDrillAndJackRig,
  PileDriverAndStaticPress,
  SoilMixingAndJetRig,
} from "../EquipmentModels";

/* ============================================================================
 * 1. CH.3 (Mục 3.2): KHOAN PHỤT VỮA MÀN CHỐNG THẤM TRONG NỀN ĐÁ NỨT NẺ
 * ============================================================================ */
export const Ch3RockGroutingCurtainScene: React.FC<GeotechSceneProps> = ({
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
  const dirMode = Math.round(params.grout_dir ?? 2); // 1: Trên xuống, 2: Dưới lên tuần hoàn
  const holeLevel = Math.round(params.stage_holes ?? 3);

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
          {/* Concrete Reaction Grouting Cap Slab (>= 0.6m) */}
          <mesh
            position={[-0.6, 0.22, 0.6]}
            castShadow
            receiveShadow
            onClick={(e) => {
              e.stopPropagation();
              onSelectPart({
                id: "rock_reaction_cap",
                category: "Kết cấu",
                name: "Bản bê tông tầng phản áp (dày ≥ 0,6 m)",
                role: "Giữ chặt lớp đá mặt, chống phụt trồi nứt vỡ thủy lực khi bơm vữa áp lực cao",
                specs: "Khoan qua bản phản áp trước khi phụt từng đoạn 3–5 m bằng packer",
              });
            }}
          >
            <boxGeometry args={[6.4, 0.44, 3.6]} />
            <meshStandardMaterial {...getPbrMaterialProps("pouredConcrete", clippingPlanes, { highQuality })} />
          </mesh>

          {/* Exposed Fissure Network & Primary -> Secondary -> Tertiary Grout Holes */}
          {[-2.4, -1.6, -0.8, 0.0, 0.8, 1.6].map((hx, idx) => {
            const tier = idx % 2 === 0 ? 1 : idx % 3 === 0 ? 3 : 2;
            const visible = holeLevel >= tier;
            if (!visible) return null;
            const filledFrac = stageIndex >= 4 ? 1.0 : stageIndex === 3 ? 0.65 : 0.25;
            return (
              <group key={idx} position={[hx - 0.3, 0, 1.45]}>
                <mesh position={[0, -3.1 * filledFrac, 0]} castShadow>
                  <cylinderGeometry args={[0.26, 0.24, 6.2 * filledFrac, 16]} />
                  <meshStandardMaterial color={tier === 1 ? "#047857" : tier === 2 ? "#0d9488" : "#14b8a6"} roughness={0.6} clippingPlanes={clippingPlanes} />
                </mesh>
                {/* Grout-filled inclined rock fracture veins */}
                {stageIndex >= 3 && (
                  <mesh position={[0.25, -2.5 - (idx % 3) * 0.8, 0]} rotation={[0, 0, idx % 2 === 0 ? 0.45 : -0.38]}>
                    <boxGeometry args={[1.1, 0.11, 0.55]} />
                    <meshStandardMaterial color="#059669" roughness={0.65} clippingPlanes={clippingPlanes} />
                  </mesh>
                )}
              </group>
            );
          })}

          {/* Seepage path detour arrows under curtain */}
          <LoadArrow3D from={[-4.2, -0.4, 1.9]} to={[-2.9, -4.6, 1.9]} color="#0284c7" clippingPlanes={clippingPlanes} />
          <LoadArrow3D from={[-2.9, -5.0, 1.9]} to={[1.6, -5.2, 1.9]} color="#0284c7" clippingPlanes={clippingPlanes} />
          <LoadArrow3D from={[1.6, -5.0, 1.9]} to={[3.5, -1.3, 1.9]} color="#0284c7" clippingPlanes={clippingPlanes} />
        </>
      )}

      {!beforeMode && showEquipment && (
        <>
          <SoilMixingAndJetRig mode="jet" jetPhases={1} activeJet={false} position={[-0.4, 0.42, -0.5]} isPlaying={isPlaying} speed={speed} highQuality={highQuality} clippingPlanes={clippingPlanes} onSelectPart={onSelectPart} />
          <GroutMixingStation position={[4.5, 0.02, -0.6]} highQuality={highQuality} clippingPlanes={clippingPlanes} onSelectPart={onSelectPart} />
        </>
      )}

      {showLabels && (
        <>
          <EngineeringLabelPin pos={[-0.6, 0.72, 2.3]} text="Tầng phản áp ≥ 0,6 m + Lỗ Cấp I→III" tone="default" show={showLabels} />
          <EngineeringLabelPin pos={[-0.6, -3.5, 1.9]} text={dirMode === 2 ? "Phụt từ dưới lên (Tuần hoàn)" : "Phụt từ trên xuống từng đoạn"} tone="telemetry" show={showLabels && !beforeMode} />
        </>
      )}
    </group>
  );
};

/* ============================================================================
 * 2. CH.3 (Mục 3.3): KHOAN PHỤT NỀN CÁT SỎI BẰNG ỐNG MĂNG SÉC & TAMPON KÉP
 * ============================================================================ */
export const Ch3SleevePipeSandGravelScene: React.FC<GeotechSceneProps> = ({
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
  const elevIdx = Math.min(6, Math.max(1, Math.round(params.packer_elevation ?? (stageIndex >= 4 ? 5 : 2))));
  const bar = params.grout_pressure_bar ?? 18;
  const packerY = -6.0 + elevIdx * 0.85;

  return (
    <group>
      <GeologicalBlock
        cutoutMode="front_borehole"
        alluvialGravelLayer
        groundwaterY={-0.75}
        showSoil={showSoil}
        showLabels={showLabels}
        highQuality={highQuality}
        clippingPlanes={clippingPlanes}
        onSelectPart={onSelectPart}
      />
      <SiteSurfaceContext variant="dam" showCabin={false} highQuality={highQuality} clippingPlanes={clippingPlanes} onSelectPart={onSelectPart} />

      {!beforeMode && showEquipment && (
        <GroutMixingStation position={[-4.5, 0.02, -0.8]} highQuality={highQuality} clippingPlanes={clippingPlanes} onSelectPart={onSelectPart} />
      )}

      {!beforeMode && showStructure && (
        <group position={[0.0, 0, 0.35]}>
          {/* Outer brittle Sleeve Grout (Vữa áo ~7.5 kG/cm2) sheath filling borehole annulus */}
          {stageIndex >= 3 && (
            <mesh
              position={[0, -3.15, 0]}
              onClick={(e) => {
                e.stopPropagation();
                onSelectPart({
                  id: "sleeve_grout",
                  category: "Kết cấu",
                  name: "Lớp vữa áo giòn (Xi măng – Sét R7 ≈ 7,5 kG/cm²)",
                  role: "Khóa không cho vữa phụt trào dọc thành hố khoan nhưng dễ nứt mở tại đúng cửa van dưới áp lực phụt",
                  specs: `Áp lực phá vữa áo tại đốt ${elevIdx}: ${bar} bar`,
                });
              }}
            >
              <cylinderGeometry args={[0.38, 0.38, 6.2, 20, 1, false, Math.PI * 0.15, Math.PI * 1.4]} />
              <meshStandardMaterial color="#d6d3d1" transparent opacity={0.75} roughness={0.85} clippingPlanes={clippingPlanes} />
            </mesh>
          )}

          {/* Central Ø60-70mm Sleeve Pipe (Ống măng séc) with 6 rubber sleeve valves every 33-50 cm */}
          {stageIndex >= 2 && (
            <mesh
              position={[0, -2.85, 0]}
              onClick={(e) => {
                e.stopPropagation();
                onSelectPart({
                  id: "tube_a_manchette",
                  category: "Thiết bị",
                  name: "Ống măng séc Ø60–70 mm (Tube-à-manchette)",
                  role: "Cho phép phụt lặp lại có chọn lọc từng đoạn 50 cm trong nền cát sỏi rời dễ sập vách",
                  specs: "Gồm hàng lỗ phun bọc vòng cao su đàn hồi hoạt động như van 1 chiều",
                });
              }}
            >
              <cylinderGeometry args={[0.16, 0.16, 6.6, 18]} />
              <meshStandardMaterial {...getPbrMaterialProps("tluBlueSteel", clippingPlanes, { highQuality })} />
            </mesh>
          )}

          {/* 6 Rubber One-Way Sleeve Valves along pipe */}
          {stageIndex >= 2 &&
            [0, 1, 2, 3, 4, 5].map((vi) => {
              const vy = -5.15 + vi * 0.85;
              const isInjected = stageIndex >= 4 && vi < elevIdx;
              return (
                <group key={vi} position={[0, vy, 0]}>
                  <mesh>
                    <cylinderGeometry args={[0.195, 0.195, 0.18, 16]} />
                    <meshStandardMaterial color="#18181b" roughness={0.6} clippingPlanes={clippingPlanes} />
                  </mesh>
                  {isInjected && (
                    <mesh>
                      <sphereGeometry args={[0.78, 18, 14]} />
                      <meshStandardMaterial color="#059669" transparent opacity={0.48} roughness={0.75} clippingPlanes={clippingPlanes} />
                    </mesh>
                  )}
                </group>
              );
            })}

          {/* Sliding Double Packer (Tampon kép) isolating active sleeve valve */}
          {stageIndex >= 4 && (
            <group
              position={[0, packerY, 0]}
              onClick={(e) => {
                e.stopPropagation();
                onSelectPart({
                  id: "double_packer",
                  category: "Thiết bị",
                  name: "Bộ đầu phụt Tampon kép (Double Packer)",
                  role: "Hai vòng cao su giãn nở khóa chặt bên trên và bên dưới để cô lập chính xác 1 đốt van phụt",
                  specs: `Đang cô lập đốt van số ${elevIdx}/6 (Phụt lặp lại được nhiều lần không cần khoan lại)`,
                });
              }}
            >
              <mesh position={[0, 0.34, 0]}>
                <cylinderGeometry args={[0.24, 0.24, 0.14, 16]} />
                <meshStandardMaterial color="#ef4444" roughness={0.35} clippingPlanes={clippingPlanes} />
              </mesh>
              <mesh position={[0, -0.34, 0]}>
                <cylinderGeometry args={[0.24, 0.24, 0.14, 16]} />
                <meshStandardMaterial color="#ef4444" roughness={0.35} clippingPlanes={clippingPlanes} />
              </mesh>
              <mesh position={[0, 2.5, 0]}>
                <cylinderGeometry args={[0.055, 0.055, 5.2, 10]} />
                <meshStandardMaterial color="#e11d48" metalness={0.5} roughness={0.3} clippingPlanes={clippingPlanes} />
              </mesh>
            </group>
          )}
        </group>
      )}

      {showLabels && (
        <>
          <EngineeringLabelPin pos={[0.45, packerY + 0.5, 0.55]} text={`Tampon kép tại đốt #${elevIdx} (${bar} bar)`} tone="warning" show={showLabels && stageIndex >= 4} />
          <EngineeringLabelPin pos={[-0.5, -2.5, 0.55]} text="Ống măng séc + Vữa áo R7 ≈ 7,5 kG/cm²" tone="default" show={showLabels && !beforeMode} />
        </>
      )}
    </group>
  );
};

/* ============================================================================
 * 3. CH.3 (Mục 3.4): TƯỜNG HÀO BENTONITE CHỐNG THẤM LIÊN TỤC
 * ============================================================================ */
export const Ch3BentoniteSlurryTrenchScene: React.FC<GeotechSceneProps> = ({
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
  const trenchW = ((params.trench_width_cm ?? 80) / 100) * 1.1;
  const cementBackfill = Math.round(params.backfill_mode ?? 1) === 2;

  return (
    <group>
      <GeologicalBlock
        cutoutMode="front_wide"
        groundwaterY={-1.1}
        showSoil={showSoil}
        showLabels={showLabels}
        highQuality={highQuality}
        clippingPlanes={clippingPlanes}
        onSelectPart={onSelectPart}
      />
      <SiteSurfaceContext highQuality={highQuality} clippingPlanes={clippingPlanes} onSelectPart={onSelectPart} />

      {!beforeMode && showEquipment && (
        <>
          <DiaphragmGrabRig
            position={[0.6, 0.02, -0.8]}
            grabY={stageIndex <= 2 ? -2.2 : 0.6}
            isPlaying={isPlaying}
            speed={speed}
            highQuality={highQuality}
            clippingPlanes={clippingPlanes}
            onSelectPart={onSelectPart}
          />
          <GroutMixingStation position={[-4.8, 0.02, -1.1]} highQuality={highQuality} clippingPlanes={clippingPlanes} onSelectPart={onSelectPart} />
        </>
      )}

      {!beforeMode && showStructure && (
        <>
          {/* Reinforced concrete guide walls along trench axis (Tường dẫn hướng) */}
          {[-0.65, 0.65].map((dz, idx) => (
            <mesh key={idx} position={[0.4, 0.14, 1.45 + dz * trenchW]} castShadow>
              <boxGeometry args={[8.6, 0.34, 0.22]} />
              <meshStandardMaterial {...getPbrMaterialProps("pouredConcrete", clippingPlanes, { highQuality })} />
            </mesh>
          ))}

          {/* Left side (X < 0.8): Backfilled Soil-Bentonite / Cement-Bentonite Cutoff Wall */}
          {stageIndex >= 4 && (
            <mesh
              position={[-1.6, -2.95, 1.45]}
              castShadow
              onClick={(e) => {
                e.stopPropagation();
                onSelectPart({
                  id: "bentonite_backfill_wall",
                  category: "Kết cấu",
                  name: cementBackfill ? "Tường hào Xi măng – Bentonite cứng hóa" : "Tường hào Đất – Bentonite dẻo (K ≤ 10⁻⁶ cm/s)",
                  role: "Chống thấm liên tục không có khớp nối rời qua tầng cát thấm xuống tầng sét/đá gốc đáy",
                  specs: `Bề rộng tường: ${params.trench_width_cm ?? 80} cm | Đắp đất sét phủ giữ ẩm đỉnh hào ≥ 30 cm`,
                });
              }}
            >
              <boxGeometry args={[4.2, 5.9, trenchW]} />
              <meshStandardMaterial
                color={cementBackfill ? "#475569" : "#4d5c4e"}
                roughness={0.82}
                clippingPlanes={clippingPlanes}
              />
            </mesh>
          )}

          {/* Right active trench excavation filled with Bentonite slurry maintaining +0.9m above groundwater */}
          <mesh position={[2.2, -2.85, 1.45]}>
            <boxGeometry args={[3.4, 5.9, trenchW]} />
            <meshStandardMaterial {...getPbrMaterialProps("bentoniteSlurry", clippingPlanes, { highQuality })} transparent opacity={0.82} />
          </mesh>
        </>
      )}

      {showLabels && (
        <>
          <EngineeringLabelPin pos={[2.2, 0.65, 1.45]} text="Hào giữ vách Bentonite (> MNN +90cm)" tone="highlight" show={showLabels && !beforeMode} />
          <EngineeringLabelPin pos={[-1.6, -2.2, 1.8]} text="Tường hào lấp kín chống thấm" tone="telemetry" show={showLabels && stageIndex >= 4} />
        </>
      )}
    </group>
  );
};

/* ============================================================================
 * 4. CH.4 (Mục 4.1.3): HẠ CỌC BTCT ĐÚC SẴN BẰNG BÚA ĐÓNG CỌC (DIEZEN / THỦY LỰC)
 * ============================================================================ */
export const Ch4DrivenPrecastPileScene: React.FC<GeotechSceneProps> = ({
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
  const showSplice = Math.round(params.include_splice ?? 1) === 1;
  const sinkDepth = stageIndex <= 1 ? 0.5 : stageIndex === 2 ? -1.4 : stageIndex === 3 ? -3.1 : -4.4;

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
      <SiteSurfaceContext tripodPos={[3.8, 0.02, -0.5]} highQuality={highQuality} clippingPlanes={clippingPlanes} onSelectPart={onSelectPart} />

      {!beforeMode && showEquipment && (
        <>
          <PileDriverAndStaticPress
            mode="diesel_hammer"
            position={[-0.1, 0.02, -0.6]}
            isPlaying={isPlaying}
            speed={speed}
            highQuality={highQuality}
            clippingPlanes={clippingPlanes}
            onSelectPart={onSelectPart}
          />
          {/* Second perpendicular theodolite station at front-left for vertical alignment */}
          <mesh position={[-3.4, 0.65, 2.2]} castShadow>
            <cylinderGeometry args={[0.12, 0.35, 1.3, 8]} />
            <meshStandardMaterial color="#f59e0b" roughness={0.4} clippingPlanes={clippingPlanes} />
          </mesh>
        </>
      )}

      {!beforeMode && showStructure && (
        <group position={[0.0, sinkDepth, 0.35]}>
          {/* Square 400x400mm Precast RC Lower + Upper Pile Segments */}
          <mesh
            position={[0, -1.35, 0]}
            castShadow
            onClick={(e) => {
              e.stopPropagation();
              onSelectPart({
                id: "driven_rc_pile",
                category: "Kết cấu",
                name: "Cọc vuông BTCT 400×400 mm nối bản mã thép",
                role: "Chịu tải truyền qua mũi & ma sát thành; kiểm tra dừng đóng theo độ chối thiết kế",
                specs: "Cẩu 2 điểm tại 0,21L | Hàn nối đối xứng 4 cạnh bản mã cách mặt đất ~50 cm",
              });
            }}
          >
            <boxGeometry args={[0.48, 3.6, 0.48]} />
            <meshStandardMaterial {...getPbrMaterialProps("pouredConcrete", clippingPlanes, { highQuality })} />
          </mesh>
          {/* Steel Conical Pile Shoe (Mũi cọc) */}
          <mesh position={[0, -3.4, 0]} rotation={[0, Math.PI / 4, Math.PI]} castShadow>
            <coneGeometry args={[0.34, 0.55, 4]} />
            <meshStandardMaterial {...getPbrMaterialProps("rebarDarkSteel", clippingPlanes, { highQuality })} />
          </mesh>
          {/* Welded Steel Splice Collar (Bản mã nối cọc) */}
          {showSplice && (
            <mesh position={[0, 0.6, 0]} castShadow>
              <boxGeometry args={[0.53, 0.32, 0.53]} />
              <meshStandardMaterial color="#475569" metalness={0.85} roughness={0.3} clippingPlanes={clippingPlanes} />
            </mesh>
          )}
          {stageIndex >= 3 && (
            <mesh position={[0, 2.35, 0]} castShadow>
              <boxGeometry args={[0.48, 3.2, 0.48]} />
              <meshStandardMaterial {...getPbrMaterialProps("pouredConcrete", clippingPlanes, { highQuality })} />
            </mesh>
          )}
        </group>
      )}

      {showLabels && (
        <>
          <EngineeringLabelPin pos={[0.5, 4.1, 0.2]} text="Búa đóng Diezen + Đệm mũ gỗ" tone="highlight" show={showLabels} />
          <EngineeringLabelPin pos={[0.6, sinkDepth + 0.6, 0.55]} text="Bản mã hàn nối (cách mặt ~50cm)" tone="default" show={showLabels && showSplice && !beforeMode} />
        </>
      )}
    </group>
  );
};

/* ============================================================================
 * 5. CH.4 (Mục 4.1.4): ÉP CỌC TĨNH THỦY LỰC ĐỐI TRỌNG KHÔNG RUNG ĐÔ THỊ
 * ============================================================================ */
export const Ch4StaticPilePressingScene: React.FC<GeotechSceneProps> = ({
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
  const forceT = params.press_force_t ?? 180;
  const isPHC = Math.round(params.pile_shape ?? 2) === 2;
  const pressY = stageIndex <= 1 ? 0.6 : stageIndex === 2 ? -1.4 : stageIndex === 3 ? -3.0 : -4.1;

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
      <SiteSurfaceContext variant="urban" showCabin={false} highQuality={highQuality} clippingPlanes={clippingPlanes} onSelectPart={onSelectPart} />

      {/* Neighbor house showing zero vibration suitability */}
      <mesh position={[-5.1, 2.2, -1.8]} castShadow>
        <boxGeometry args={[2.8, 4.4, 4.2]} />
        <meshStandardMaterial color="#f1ece1" roughness={0.85} clippingPlanes={clippingPlanes} />
      </mesh>

      {!beforeMode && showEquipment && (
        <PileDriverAndStaticPress
          mode="static_press"
          position={[0.0, 0.02, 0.0]}
          isPlaying={isPlaying}
          speed={speed}
          highQuality={highQuality}
          clippingPlanes={clippingPlanes}
          onSelectPart={onSelectPart}
        />
      )}

      {!beforeMode && showStructure && (
        <mesh
          position={[0.0, pressY, 0.25]}
          castShadow
          onClick={(e) => {
            e.stopPropagation();
            onSelectPart({
              id: "pressed_pile",
              category: "Kết cấu",
              name: isPHC ? "Cọc tròn ly tâm dự ứng lực PHC" : "Cọc vuông BTCT ép tĩnh",
              role: "Hạ êm vào nền đất dưới lực kích thủy lực phản lực đối trọng, không gây nứt nhà hàng xóm",
              specs: `Áp lực kích hiện tại: ${forceT} tấn | Khối đối trọng phản lực ≥ 1,2 × Pép max`,
            });
          }}
        >
          {isPHC ? <cylinderGeometry args={[0.26, 0.26, 7.0, 22]} /> : <boxGeometry args={[0.46, 7.0, 0.46]} />}
          <meshStandardMaterial {...getPbrMaterialProps("pouredConcrete", clippingPlanes, { highQuality })} />
        </mesh>
      )}

      {showLabels && (
        <>
          <EngineeringLabelPin pos={[0, 3.2, 0.2]} text={`Giàn ép tĩnh đối trọng (Pép = ${forceT}T)`} tone="default" show={showLabels} />
          <EngineeringLabelPin pos={[-5.1, 4.6, -1.8]} text="Nhà dân kề bên (Không rung chấn)" tone="telemetry" show={showLabels} />
        </>
      )}
    </group>
  );
};

/* ============================================================================
 * 6. CH.4 (Mục 4.1.5): HẠ CỌC BẰNG BÚA RUNG CAO TẦN
 * ============================================================================ */
export const Ch4VibratoryPileDrivingScene: React.FC<GeotechSceneProps> = ({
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
  const freqHz = params.vibro_freq_hz ?? 32;
  const vibY = stageIndex === 1 ? -0.4 : stageIndex === 2 ? -2.3 : -3.8;

  return (
    <group>
      <GeologicalBlock
        cutoutMode="front_borehole"
        groundwaterY={-0.7}
        showSoil={showSoil}
        showLabels={showLabels}
        highQuality={highQuality}
        clippingPlanes={clippingPlanes}
        onSelectPart={onSelectPart}
      />
      <SiteSurfaceContext highQuality={highQuality} clippingPlanes={clippingPlanes} onSelectPart={onSelectPart} />

      {!beforeMode && showEquipment && (
        <PileDriverAndStaticPress
          mode="vibro_hammer"
          position={[0.0, 0.02, -0.5]}
          isPlaying={isPlaying}
          speed={speed * (freqHz / 25)}
          highQuality={highQuality}
          clippingPlanes={clippingPlanes}
          onSelectPart={onSelectPart}
        />
      )}

      {!beforeMode && showStructure && (
        <group position={[0, vibY, 0.25]}>
          <mesh castShadow>
            <cylinderGeometry args={[0.28, 0.28, 6.8, 22]} />
            <meshStandardMaterial {...getPbrMaterialProps("larsenRustSteel", clippingPlanes, { highQuality })} />
          </mesh>
          {/* Localized liquefaction sand halo at pile toe */}
          <mesh position={[0, -3.1, 0]}>
            <cylinderGeometry args={[0.68, 0.52, 1.1, 18]} />
            <meshStandardMaterial color="#f59e0b" transparent opacity={0.38} roughness={0.6} clippingPlanes={clippingPlanes} />
          </mesh>
        </group>
      )}

      {showLabels && (
        <>
          <EngineeringLabelPin pos={[0, 4.0, 0.25]} text={`Búa rung cao tần (${freqHz} Hz) triệt ma sát thành`} tone="highlight" show={showLabels} />
          <EngineeringLabelPin pos={[0, vibY - 2.6, 0.7]} text="Vùng cát rời giảm ma sát cục bộ" tone="highlight" show={showLabels && !beforeMode} />
        </>
      )}
    </group>
  );
};

/* ============================================================================
 * 7. CH.4 (Mục 4.3): THI CÔNG CỌC THÉP HÌNH H & CỌC ỐNG THÉP
 * ============================================================================ */
export const Ch4SteelPileConstructionScene: React.FC<GeotechSceneProps> = ({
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
  const isPipe = Math.round(params.steel_type ?? 1) === 1;
  const batterRad = ((params.pile_batter_deg ?? 0) * Math.PI) / 180;

  return (
    <group>
      <GeologicalBlock
        cutoutMode="front_wide"
        groundwaterY={-0.6}
        showSoil={showSoil}
        showLabels={showLabels}
        highQuality={highQuality}
        clippingPlanes={clippingPlanes}
        onSelectPart={onSelectPart}
      />
      <SiteSurfaceContext highQuality={highQuality} clippingPlanes={clippingPlanes} onSelectPart={onSelectPart} />

      {!beforeMode && showEquipment && (
        <CrawlerCrane
          position={[-3.2, 0.02, -1.6]}
          rotationY={0.7}
          scale={0.95}
          hookLocalTarget={[0, 4.6, 3.8]}
          isPlaying={isPlaying}
          speed={speed}
          highQuality={highQuality}
          clippingPlanes={clippingPlanes}
          onSelectPart={onSelectPart}
        />
      )}

      {!beforeMode && showStructure && (
        <>
          {/* Two-tier steel temporary guide frame (Khung dẫn hướng thép trên mặt) */}
          <mesh position={[0.4, 0.45, 1.5]} castShadow>
            <boxGeometry args={[4.4, 0.18, 1.1]} />
            <meshStandardMaterial color="#ea580c" roughness={0.4} clippingPlanes={clippingPlanes} />
          </mesh>

          {/* 3 Driven Steel Pipe or Steel H Piles with splash-zone coating & concrete head plug */}
          {[-1.1, 0.4, 1.9].map((px, i) => (
            <group
              key={i}
              position={[px, -2.55, 1.5]}
              rotation={[0, 0, i === 2 ? -batterRad : 0]}
              onClick={(e) => {
                e.stopPropagation();
                onSelectPart({
                  id: `steel_pile_${i}`,
                  category: "Kết cấu",
                  name: isPipe ? "Cọc ống thép Ø800 mm mũi tăng cứng" : "Cọc thép hình H350 chịu uốn ngang lớn",
                  role: "Chịu tải nặng, lực xô ngang/nhổ lớn ở công trình cầu cảng, thủy lợi và xuyên tầng sỏi cuội",
                  specs: `Góc nghiêng: ${i === 2 ? params.pile_batter_deg ?? 0 : 0}° | Phủ sơn epoxy chống ăn mòn vùng mực nước thay đổi`,
                });
              }}
            >
              {isPipe ? (
                <mesh castShadow>
                  <cylinderGeometry args={[0.32, 0.32, 7.6, 22]} />
                  <meshStandardMaterial {...getPbrMaterialProps("larsenRustSteel", clippingPlanes, { highQuality })} />
                </mesh>
              ) : (
                <group>
                  <mesh castShadow>
                    <boxGeometry args={[0.48, 7.6, 0.06]} />
                    <meshStandardMaterial {...getPbrMaterialProps("larsenRustSteel", clippingPlanes, { highQuality })} />
                  </mesh>
                  <mesh position={[0, 0, 0.22]} castShadow>
                    <boxGeometry args={[0.48, 7.6, 0.06]} />
                    <meshStandardMaterial {...getPbrMaterialProps("larsenRustSteel", clippingPlanes, { highQuality })} />
                  </mesh>
                </group>
              )}
              {/* Protective Splash-Zone Epoxy Collar around Water Table */}
              <mesh position={[0, 1.9, 0]}>
                <cylinderGeometry args={[0.35, 0.35, 1.4, 18]} />
                <meshStandardMaterial color="#0284c7" roughness={0.3} clippingPlanes={clippingPlanes} />
              </mesh>
              {/* Backing-ring welded field splice at mid height */}
              <mesh position={[0, 0.2, 0]}>
                <cylinderGeometry args={[0.355, 0.355, 0.22, 18]} />
                <meshStandardMaterial color="#f59e0b" metalness={0.8} roughness={0.3} clippingPlanes={clippingPlanes} />
              </mesh>
              {/* Stage 4 Concrete Core Plug & Rebar Dowels */}
              {stageIndex >= 4 && (
                <mesh position={[0, 3.85, 0]} castShadow>
                  <cylinderGeometry args={[0.25, 0.25, 0.6, 14]} />
                  <meshStandardMaterial {...getPbrMaterialProps("pouredConcrete", clippingPlanes, { highQuality })} />
                </mesh>
              )}
            </group>
          ))}
        </>
      )}

      {showLabels && (
        <>
          <EngineeringLabelPin pos={[0.4, 2.2, 1.5]} text={isPipe ? "Cọc ống thép Ø800mm + Sơn Epoxy" : "Cọc thép hình H350"} tone="default" show={showLabels} />
          <EngineeringLabelPin pos={[1.9, -4.5, 1.6]} text="Mũi tăng cứng ngàm tầng đá" tone="highlight" show={showLabels && !beforeMode} />
        </>
      )}
    </group>
  );
};

/* ============================================================================
 * 8. CH.5 (Mục 5.2–5.3): TƯỜNG CỪ THÉP LARSEN & HỆ GIẰNG CHỐNG NGANG (STRUT)
 * ============================================================================ */
export const Ch5LarsenSheetPileStrutScene: React.FC<GeotechSceneProps> = ({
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
  const excStage = Math.min(3, Math.max(1, Math.round(params.exc_stage ?? stageIndex)));
  const tiers = Math.min(2, Math.max(1, Math.round(params.strut_tiers ?? 2)));
  const pitD = beforeMode ? 0 : excStage === 1 ? 0.8 : excStage === 2 ? 2.2 : 3.4;

  return (
    <group>
      <GeologicalBlock
        cutoutMode={beforeMode ? "none" : "central_pit"}
        pitDepth={pitD}
        groundwaterY={-1.05}
        pitDrawdownY={-pitD - 0.5}
        showSoil={showSoil}
        showLabels={showLabels}
        highQuality={highQuality}
        clippingPlanes={clippingPlanes}
        onSelectPart={onSelectPart}
      />
      <SiteSurfaceContext variant="urban" showCabin={false} highQuality={highQuality} clippingPlanes={clippingPlanes} onSelectPart={onSelectPart} />

      {!beforeMode && showEquipment && (
        <HydraulicExcavator
          position={[0.4, -pitD + 0.05, -0.4]}
          rotationY={-0.6}
          scale={0.75}
          isPlaying={isPlaying}
          speed={speed}
          highQuality={highQuality}
          clippingPlanes={clippingPlanes}
          onSelectPart={onSelectPart}
        />
      )}

      {!beforeMode && showStructure && (
        <>
          {/* Corrugated Larsen Sheet Pile Walls Left/Right/Back */}
          {[-2.8, 2.8].map((wx, sIdx) => (
            <group key={sIdx} position={[wx, -2.15, 0]}>
              {Array.from({ length: 10 }).map((_, pi) => (
                <mesh key={pi} position={[pi % 2 === 0 ? -0.09 : 0.09, 0, -2.25 + pi * 0.5]} castShadow>
                  <boxGeometry args={[0.16, 6.2, 0.48]} />
                  <meshStandardMaterial {...getPbrMaterialProps("larsenRustSteel", clippingPlanes, { highQuality })} />
                </mesh>
              ))}
            </group>
          ))}
          <mesh position={[0, -2.15, -2.6]} castShadow>
            <boxGeometry args={[5.75, 6.2, 0.24]} />
            <meshStandardMaterial {...getPbrMaterialProps("larsenRustSteel", clippingPlanes, { highQuality })} />
          </mesh>

          {/* Central H-Kingposts + Wale Perimeter Beams + Cross Struts + Corner Braces */}
          {excStage >= 2 && (
            <>
              <mesh position={[0, -2.4, 0.2]} castShadow>
                <boxGeometry args={[0.26, 6.4, 0.26]} />
                <meshStandardMaterial color="#1e293b" metalness={0.85} roughness={0.35} clippingPlanes={clippingPlanes} />
              </mesh>
              {[-0.85, -2.15].slice(0, tiers).map((sz, ti) => (
                <group key={ti} position={[0, sz, 0]}>
                  <mesh position={[-2.62, 0, 0]} castShadow>
                    <boxGeometry args={[0.26, 0.28, 5.1]} />
                    <meshStandardMaterial color="#ea580c" metalness={0.65} roughness={0.35} clippingPlanes={clippingPlanes} />
                  </mesh>
                  <mesh position={[2.62, 0, 0]} castShadow>
                    <boxGeometry args={[0.26, 0.28, 5.1]} />
                    <meshStandardMaterial color="#ea580c" metalness={0.65} roughness={0.35} clippingPlanes={clippingPlanes} />
                  </mesh>
                  {[-1.5, 0.1, 1.7].map((pz, bi) => (
                    <mesh key={bi} position={[0, 0, pz]} castShadow>
                      <boxGeometry args={[5.2, 0.26, 0.26]} />
                      <meshStandardMaterial color="#f59e0b" metalness={0.65} roughness={0.35} clippingPlanes={clippingPlanes} />
                    </mesh>
                  ))}
                </group>
              ))}
            </>
          )}
        </>
      )}

      {showLabels && (
        <>
          <EngineeringLabelPin pos={[-2.8, 0.9, 1.4]} text="Tường cừ thép Larsen khóa khớp kín" tone="default" show={showLabels} />
          <EngineeringLabelPin pos={[0, -0.75, 1.7]} text="Dầm văng (Wale) & Giằng chống chữ H + Kingpost" tone="highlight" show={showLabels && excStage >= 2} />
        </>
      )}
    </group>
  );
};

/* ============================================================================
 * 9. CH.5 (Mục 5.4): CỪ VÁN BTCT DỰ ỨNG LỰC (SW/SP) & XÓI NƯỚC HẠ CỪ
 * ============================================================================ */
export const Ch5PrestressedConcreteSheetPileScene: React.FC<GeotechSceneProps> = ({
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
  const jetOn = Math.round(params.jetting_active ?? 1) === 1;
  const count = Math.min(8, Math.max(2, Math.round(params.panel_count ?? 6)));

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
      <SiteSurfaceContext variant="urban" showCabin={false} highQuality={highQuality} clippingPlanes={clippingPlanes} onSelectPart={onSelectPart} />

      {!beforeMode && showEquipment && (
        <PileDriverAndStaticPress
          mode="vibro_hammer"
          position={[-3.2 + count * 0.72, 0.02, 0.9]}
          isPlaying={isPlaying}
          speed={speed}
          highQuality={highQuality}
          clippingPlanes={clippingPlanes}
          onSelectPart={onSelectPart}
        />
      )}

      {!beforeMode && showStructure && (
        <>
          {/* Two-tier Steel Guide Frame (Khung dẫn hướng 2 tầng) */}
          <mesh position={[0, 0.65, 1.6]} castShadow>
            <boxGeometry args={[7.4, 0.22, 0.95]} />
            <meshStandardMaterial color="#0284c7" roughness={0.38} clippingPlanes={clippingPlanes} />
          </mesh>

          {/* Row of Interlocking Prestressed Corrugated Concrete Sheet Piles (SW500) + Toe Jetting Pipes */}
          {Array.from({ length: count }).map((_, idx) => {
            const x = -3.0 + idx * 0.85;
            const isActive = idx === count - 1;
            const topY = isActive && stageIndex <= 2 ? 1.55 : -1.55;
            return (
              <group key={idx} position={[x, topY, 1.6]}>
                <mesh
                  castShadow
                  onClick={(e) => {
                    e.stopPropagation();
                    onSelectPart({
                      id: "pc_sheet_pile",
                      category: "Kết cấu",
                      name: "Cọc ván Bê tông Dự ứng lực SW/SP có khớp âm dương",
                      role: "Làm kè chắn đất vĩnh cửu không han gỉ; hạ bằng búa rung kết hợp 2 ống xói nước đầu mũi",
                      specs: "Dừng xói nước trước 1,0–1,5 m cuối để rung êm ngàm chắc chân; bơm vữa chèn rãnh mạch khóa nước",
                    });
                  }}
                >
                  <boxGeometry args={[0.78, 6.0, 0.34]} />
                  <meshStandardMaterial {...getPbrMaterialProps("pouredConcrete", clippingPlanes, { highQuality })} />
                </mesh>
                {/* Shear-key Grouted Joint Seal Strip between adjacent PC sheet piles */}
                {stageIndex >= 4 && idx < count - 1 && (
                  <mesh position={[0.42, 0, 0]}>
                    <cylinderGeometry args={[0.065, 0.065, 5.9, 10]} />
                    <meshStandardMaterial color="#10b981" roughness={0.6} clippingPlanes={clippingPlanes} />
                  </mesh>
                )}
                {/* Twin External High-Pressure Water Jetting Pipes attached to active panel */}
                {jetOn && isActive && (
                  <>
                    <mesh position={[-0.42, 0.2, 0]}>
                      <cylinderGeometry args={[0.04, 0.04, 6.4, 8]} />
                      <meshStandardMaterial color="#0ea5e9" roughness={0.3} clippingPlanes={clippingPlanes} />
                    </mesh>
                    <mesh position={[0.42, 0.2, 0]}>
                      <cylinderGeometry args={[0.04, 0.04, 6.4, 8]} />
                      <meshStandardMaterial color="#0ea5e9" roughness={0.3} clippingPlanes={clippingPlanes} />
                    </mesh>
                    <mesh position={[0, -3.1, 0]}>
                      <cylinderGeometry args={[0.75, 0.35, 0.45, 16]} />
                      <meshStandardMaterial color="#38bdf8" transparent opacity={0.55} clippingPlanes={clippingPlanes} />
                    </mesh>
                  </>
                )}
              </group>
            );
          })}
        </>
      )}

      {showLabels && (
        <>
          <EngineeringLabelPin pos={[0, 1.35, 1.9]} text="Khung dẫn hướng 2 tầng & Cừ BT DƯL (SW/SP)" tone="default" show={showLabels} />
          <EngineeringLabelPin pos={[-3.0 + count * 0.8, -3.5, 2.0]} text={jetOn ? "Ống xói nước mũi cừ (Cát chặt)" : "Chèn vữa khóa khớp nối"} tone="default" show={showLabels && !beforeMode} />
        </>
      )}
    </group>
  );
};

/* ============================================================================
 * 10. CH.5 (Mục 5.5): THI CÔNG TƯỜNG TRONG ĐẤT (TƯỜNG BARRETTE / DIAPHRAGM WALL)
 * ============================================================================ */
export const Ch5BarretteDiaphragmWallScene: React.FC<GeotechSceneProps> = ({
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
  const thick = params.panel_thickness_m ?? 0.8;
  const bothPanels = Math.round(params.panel_phase ?? 2) === 2;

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
      <SiteSurfaceContext variant="urban" showCabin={false} highQuality={highQuality} clippingPlanes={clippingPlanes} onSelectPart={onSelectPart} />

      {!beforeMode && showEquipment && (
        <>
          <DiaphragmGrabRig
            position={[1.4, 0.02, -0.7]}
            grabY={stageIndex <= 2 ? -2.4 : 0.7}
            isPlaying={isPlaying}
            speed={speed}
            highQuality={highQuality}
            clippingPlanes={clippingPlanes}
            onSelectPart={onSelectPart}
          />
          <GroutMixingStation position={[-4.9, 0.02, -1.2]} highQuality={highQuality} clippingPlanes={clippingPlanes} onSelectPart={onSelectPart} />
        </>
      )}

      {!beforeMode && showStructure && (
        <>
          {/* Reinforced Concrete Guide Walls */}
          {[-0.58, 0.58].map((dz, i) => (
            <mesh key={i} position={[0, 0.2, 1.55 + dz * thick]} castShadow>
              <boxGeometry args={[8.8, 0.44, 0.25]} />
              <meshStandardMaterial {...getPbrMaterialProps("pouredConcrete", clippingPlanes, { highQuality })} />
            </mesh>
          ))}

          {/* Primary Cast Concrete Barrette Panel + Dual Stop-end Tubes + Rebar Cage */}
          <mesh
            position={[-2.2, -3.15, 1.55]}
            castShadow
            onClick={(e) => {
              e.stopPropagation();
              onSelectPart({
                id: "barrette_primary_panel",
                category: "Kết cấu",
                name: `Tấm tường Barrette Primary (Dày ${thick.toFixed(1)} m, Chịu lực + Chống thấm)`,
                role: "Đổ bê tông đồng thời qua 2 ống Tremie trong bentonite, hai đầu có thanh cữ Stop-end & Waterstop",
                specs: "Thi công tuần tự tấm chẵn Primary -> tấm lẻ Secondary, độ thẳng đứng ≤ 1/300–1/500",
              });
            }}
          >
            <boxGeometry args={[2.9, 6.3, thick]} />
            <meshStandardMaterial {...getPbrMaterialProps("pouredConcrete", clippingPlanes, { highQuality })} />
          </mesh>

          {/* Circular Steel Stop-End Pipes & PVC Waterstop Joints */}
          {[-0.75, 2.25].map((sx, idx) => (
            <mesh key={idx} position={[sx, -3.1, 1.55]} castShadow>
              <cylinderGeometry args={[thick * 0.45, thick * 0.45, 6.7, 16]} />
              <meshStandardMaterial color="#dc2626" metalness={0.75} roughness={0.32} clippingPlanes={clippingPlanes} />
            </mesh>
          ))}

          {/* Active Trench under Bentonite + Steel Rebar Panel + Dual Tremie Pipes */}
          <mesh position={[0.75, -3.1, 1.55]}>
            <boxGeometry args={[2.8, 6.2, thick * 0.96]} />
            <meshStandardMaterial {...getPbrMaterialProps("bentoniteSlurry", clippingPlanes, { highQuality })} transparent opacity={0.72} />
          </mesh>
          {stageIndex >= 3 && (
            <group position={[0.75, -2.5, 1.55]}>
              <mesh>
                <boxGeometry args={[2.45, 5.4, thick * 0.55]} />
                <meshStandardMaterial {...getPbrMaterialProps("rebarDarkSteel", clippingPlanes, { highQuality })} wireframe />
              </mesh>
              {stageIndex >= 4 &&
                [-0.72, 0.72].map((tx, ti) => (
                  <mesh key={ti} position={[tx, 1.25, 0]} castShadow>
                    <cylinderGeometry args={[0.11, 0.11, 6.5, 12]} />
                    <meshStandardMaterial color="#f59e0b" metalness={0.6} roughness={0.35} clippingPlanes={clippingPlanes} />
                  </mesh>
                ))}
            </group>
          )}
          {bothPanels && stageIndex >= 4 && (
            <mesh position={[3.65, -3.15, 1.55]} castShadow>
              <boxGeometry args={[2.6, 6.3, thick]} />
              <meshStandardMaterial {...getPbrMaterialProps("pouredConcrete", clippingPlanes, { highQuality })} />
            </mesh>
          )}
        </>
      )}

      {showLabels && (
        <>
          <EngineeringLabelPin pos={[-2.2, 0.75, 1.7]} text="Tấm Primary BTCT + Băng Stop-end" tone="default" show={showLabels} />
          <EngineeringLabelPin pos={[0.75, 1.55, 1.6]} text="2 ống Tremie đổ đồng thời" tone="highlight" show={showLabels && stageIndex >= 4} />
        </>
      )}
    </group>
  );
};

/* ============================================================================
 * 11. CH.5 (Mục 5.6): THI CÔNG NEO TRONG ĐẤT DỰ ỨNG LỰC (GROUND ANCHORS)
 * ============================================================================ */
export const Ch5GroundAnchorsScene: React.FC<GeotechSceneProps> = ({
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
  const angleDeg = params.anchor_angle_deg ?? 22;
  const angRad = (angleDeg * Math.PI) / 180;
  const tensPct = params.tension_pct ?? 100;

  return (
    <group>
      <GeologicalBlock
        cutoutMode={beforeMode ? "none" : "central_pit"}
        pitDepth={3.4}
        groundwaterY={-1.2}
        showSoil={showSoil}
        showLabels={showLabels}
        highQuality={highQuality}
        clippingPlanes={clippingPlanes}
        onSelectPart={onSelectPart}
      />
      <SiteSurfaceContext variant="urban" showCabin={false} highQuality={highQuality} clippingPlanes={clippingPlanes} onSelectPart={onSelectPart} />

      {!beforeMode && showEquipment && (
        <InclinedAnchorDrillAndJackRig
          position={[-0.9, -2.55, 0.2]}
          angleDeg={angleDeg}
          isPlaying={isPlaying}
          speed={speed}
          highQuality={highQuality}
          clippingPlanes={clippingPlanes}
          onSelectPart={onSelectPart}
        />
      )}

      {!beforeMode && showStructure && (
        <>
          {/* Left Concrete Retaining Wall / Piles with Exposed Ground Anchors penetrating into soil behind */}
          <mesh position={[-2.85, -2.25, 0.0]} castShadow>
            <boxGeometry args={[0.35, 6.2, 5.4]} />
            <meshStandardMaterial {...getPbrMaterialProps("pouredConcrete", clippingPlanes, { highQuality })} />
          </mesh>

          {/* 2 Tiers of 3-Part Prestressed Ground Anchors (Head Plate + Coated Free Tendon + Grouted Bond Bulb) */}
          {[-1.35, -2.65].map((ay, ti) => (
            <group
              key={ti}
              position={[-2.95, ay, 1.35]}
              onClick={(e) => {
                e.stopPropagation();
                onSelectPart({
                  id: `ground_anchor_${ti}`,
                  category: "Kết cấu",
                  name: "Neo đất dự ứng lực 3 bộ phận (Đầu neo – Thân tự do – Bầu neo)",
                  role: "Giữ tường vây từ phía đất không chiếm không gian thi công bên trong hố móng",
                  specs: `Góc nghiêng ${angleDeg}° | Thử kéo kích rỗng tâm: ${tensPct}% Ptk (tiêu chuẩn 125% khi nghiệm thu)`,
                });
              }}
            >
              {/* Bearing plate & locking wedge head + hollow ram jack on Tier 1 */}
              <mesh position={[0.25, 0, 0]} castShadow>
                <boxGeometry args={[0.18, 0.38, 0.42]} />
                <meshStandardMaterial color="#1e293b" metalness={0.85} roughness={0.3} clippingPlanes={clippingPlanes} />
              </mesh>
              {ti === 0 && stageIndex >= 3 && (
                <mesh position={[0.52, -0.05, 0]} rotation={[0, 0, Math.PI / 2 - angRad]}>
                  <cylinderGeometry args={[0.18, 0.18, 0.55, 16]} />
                  <meshStandardMaterial color="#ea580c" metalness={0.55} roughness={0.3} clippingPlanes={clippingPlanes} />
                </mesh>
              )}
              {/* Inclined anchor assembly extending outward to -X */}
              <group rotation={[0, 0, Math.PI / 2 - angRad]}>
                {/* Free unbonded length sheathed in red HDPE tube */}
                <mesh position={[0, 1.45, 0]} castShadow>
                  <cylinderGeometry args={[0.045, 0.045, 2.9, 12]} />
                  <meshStandardMaterial color="#dc2626" roughness={0.4} clippingPlanes={clippingPlanes} />
                </mesh>
                {/* Grouted fixed bond bulb (Bầu neo vữa áp lực cao) */}
                {stageIndex >= 2 && (
                  <mesh position={[0, 3.65, 0]} castShadow>
                    <cylinderGeometry args={[0.21, 0.19, 2.2, 16]} />
                    <meshStandardMaterial {...getPbrMaterialProps("soilcrete", clippingPlanes, { highQuality })} />
                  </mesh>
                )}
              </group>
            </group>
          ))}
        </>
      )}

      {showLabels && (
        <>
          <EngineeringLabelPin pos={[-4.9, -2.5, 1.55]} text={`Bầu neo áp lực cao (góc ${angleDeg}°)`} tone="telemetry" show={showLabels && stageIndex >= 2} />
          <EngineeringLabelPin pos={[-2.4, -1.2, 1.55]} text={`Đầu neo & Kích rỗng tâm (${tensPct}%)`} tone="highlight" show={showLabels && !beforeMode} />
        </>
      )}
    </group>
  );
};

/* ============================================================================
 * 12. CH.5 (Mục 5.7): BIỆN PHÁP BẢO VỆ ĐÁY HỐ MÓNG (BÊ TÔNG BỊT ĐÁY DƯỚI NƯỚC)
 * ============================================================================ */
export const Ch5BottomSealingPlugScene: React.FC<GeotechSceneProps> = ({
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
  const sealState = Math.min(3, Math.max(1, Math.round(params.seal_step ?? (stageIndex >= 4 ? 3 : stageIndex === 3 ? 2 : 1))));
  const plugThick = (params.plug_thick_m ?? 1.2) * 0.72;
  const pitFlooded = sealState < 3;

  return (
    <group>
      <GeologicalBlock
        cutoutMode="central_pit"
        pitDepth={3.4}
        groundwaterY={-0.75}
        pitDrawdownY={pitFlooded ? -0.8 : -3.9}
        showSoil={showSoil}
        showLabels={showLabels}
        highQuality={highQuality}
        clippingPlanes={clippingPlanes}
        onSelectPart={onSelectPart}
      />
      <SiteSurfaceContext highQuality={highQuality} clippingPlanes={clippingPlanes} onSelectPart={onSelectPart} />

      {!beforeMode && showStructure && (
        <>
          {/* Deep Perimeter Cutoff Sheet-Pile Cofferdam enclosing pit */}
          {[-2.8, 2.8].map((wx, i) => (
            <mesh key={i} position={[wx, -2.5, 0]} castShadow>
              <boxGeometry args={[0.24, 6.8, 5.4]} />
              <meshStandardMaterial {...getPbrMaterialProps("larsenRustSteel", clippingPlanes, { highQuality })} />
            </mesh>
          ))}
          <mesh position={[0, -2.5, -2.6]} castShadow>
            <boxGeometry args={[5.7, 6.8, 0.24]} />
            <meshStandardMaterial {...getPbrMaterialProps("larsenRustSteel", clippingPlanes, { highQuality })} />
          </mesh>

          {/* Upward Artesian Buoyancy Arrows under clay floor */}
          <LoadArrow3D from={[-1.4, -4.6, 1.8]} to={[-1.4, -3.5, 1.8]} color="#ef4444" clippingPlanes={clippingPlanes} />
          <LoadArrow3D from={[1.4, -4.6, 1.8]} to={[1.4, -3.5, 1.8]} color="#ef4444" clippingPlanes={clippingPlanes} />

          {/* Underwater Tremie Anti-Washout Concrete Bottom Seal Plug */}
          {sealState >= 2 && (
            <mesh
              position={[0, -3.35 + plugThick * 0.5, 0]}
              receiveShadow
              onClick={(e) => {
                e.stopPropagation();
                onSelectPart({
                  id: "bottom_seal_plug",
                  category: "Kết cấu",
                  name: `Bản bê tông bịt đáy dưới nước (Dày ${(params.plug_thick_m ?? 1.2).toFixed(2)} m)`,
                  role: "Kháng lực đẩy bục áp lực nước ngầm đáy hố để bơm hút cạn thi công bệ móng khô ráo",
                  specs: "Dùng bê tông phụ gia chống phân tầng (Xypex/Silicafume), đổ qua lưới ống Tremie cách nhau ≤ 3,0–3,5 m",
                });
              }}
            >
              <boxGeometry args={[5.38, plugThick, 5.1]} />
              <meshStandardMaterial {...getPbrMaterialProps("pouredConcrete", clippingPlanes, { highQuality })} />
            </mesh>
          )}

          {/* Water body inside cofferdam when still flooded (State 1 & 2) */}
          {pitFlooded && (
            <mesh position={[0, -1.75, 0]}>
              <boxGeometry args={[5.35, 2.25, 5.05]} />
              <meshStandardMaterial color="#0284c7" transparent opacity={0.42} roughness={0.12} clippingPlanes={clippingPlanes} />
            </mesh>
          )}

          {/* Temporary work trestle + Multiple Simultaneous Tremie Pipes during Underwater Pour (State 2) */}
          {sealState === 2 && showEquipment && (
            <>
              <mesh position={[0, 0.25, 0]} castShadow>
                <boxGeometry args={[6.4, 0.2, 1.2]} />
                <meshStandardMaterial color="#b45309" metalness={0.5} roughness={0.5} clippingPlanes={clippingPlanes} />
              </mesh>
              {[-1.35, 0, 1.35].map((tx, ti) => (
                <group key={ti} position={[tx, -1.0, 0]}>
                  <mesh position={[0, 1.45, 0]}>
                    <coneGeometry args={[0.38, 0.5, 14]} />
                    <meshStandardMaterial color="#ea580c" roughness={0.4} clippingPlanes={clippingPlanes} />
                  </mesh>
                  <mesh position={[0, -0.45, 0]}>
                    <cylinderGeometry args={[0.1, 0.1, 3.8, 12]} />
                    <meshStandardMaterial color="#475569" metalness={0.75} roughness={0.3} clippingPlanes={clippingPlanes} />
                  </mesh>
                </group>
              ))}
            </>
          )}
        </>
      )}

      {showLabels && (
        <>
          <EngineeringLabelPin
            pos={[0, 0.85, 0.5]}
            text={sealState === 1 ? "Đào ngập nước giữ cân bằng áp" : sealState === 2 ? "Đổ 3 ống Tremie bịt đáy ngập nước" : "Đã bơm cạn khô ráo hố móng!"}
            tone={sealState === 3 ? "telemetry" : "default"}
            show={showLabels}
          />
          <EngineeringLabelPin pos={[0, -4.35, 1.85]} text="Áp lực đẩy bục nước ngầm đáy hố" tone="warning" show={showLabels && !beforeMode} />
        </>
      )}
    </group>
  );
};

/* ============================================================================
 * 13. CH.6 (Mục 6.3): MINH HỌA KHÁI NIỆM PHÂN TÍCH GIAI ĐOẠN PLAXIS FEM
 * ============================================================================ */
export const Ch6PlaxisStagedAnalysisScene: React.FC<GeotechSceneProps> = ({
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
  const femPhase = Math.min(4, Math.max(1, Math.round(params.fem_phase ?? stageIndex)));
  const showMesh = Math.round(params.show_mesh ?? 1) === 1;
  const pitD = beforeMode ? 0 : femPhase === 1 ? 0.2 : femPhase === 2 ? 1.6 : femPhase === 3 ? 2.9 : 3.4;
  const wallBulge = beforeMode ? 0 : femPhase <= 1 ? 0.04 : femPhase === 2 ? 0.18 : 0.28;

  const deformedColor = femPhase >= 3 ? "#ef4444" : "#f59e0b";

  return (
    <group>
      <GeologicalBlock
        cutoutMode={beforeMode ? "none" : "central_pit"}
        pitDepth={pitD}
        settlementCenterDepression={femPhase >= 3 ? 0.22 : 0}
        showSoil={showSoil}
        showLabels={showLabels}
        highQuality={highQuality}
        clippingPlanes={clippingPlanes}
        onSelectPart={onSelectPart}
      />

      {/* Educational FEM Triangular Mesh Overlay wireframe */}
      {showMesh && (
        <mesh position={[0, -3.5, 0]}>
          <boxGeometry args={[14.3, 6.9, 10.3, 10, 6, 8]} />
          <meshBasicMaterial color="#0284c7" wireframe transparent opacity={0.22} />
        </mesh>
      )}

      {!beforeMode && showStructure && (
        <>
          {/* Plate Elements representing Deflected Diaphragm Walls */}
          {[-2.8, 2.8].map((wx, si) => (
            <group key={si} position={[wx, -2.4, 0]}>
              <mesh
                position={[si === 0 ? wallBulge : -wallBulge, 0, 0]}
                onClick={(e) => {
                  e.stopPropagation();
                  onSelectPart({
                    id: "plaxis_plate",
                    category: "Quan trắc",
                    name: `Phần tử Plate tường vây (Pha tính ${femPhase} – Minh họa PLAXIS)`,
                    role: "Biểu diễn chuyển vị ngang bụng tường và đường cong lún máng sau tường mang tính giáo dục",
                    specs: "Chú ý: Biến dạng khuếch đại ×25 để sinh viên nhận diện quy luật ứng xử, không thay thế lời giải FEM thực",
                  });
                }}
              >
                <boxGeometry args={[0.25, 6.2, 5.2]} />
                <meshStandardMaterial color={deformedColor} transparent opacity={0.82} roughness={0.35} clippingPlanes={clippingPlanes} />
              </mesh>
            </group>
          ))}
          {femPhase >= 2 && (
            <mesh position={[0, -1.1, 0]}>
              <boxGeometry args={[5.4, 0.2, 0.25]} />
              <meshStandardMaterial color="#f59e0b" clippingPlanes={clippingPlanes} />
            </mesh>
          )}
          {femPhase >= 3 && (
            <mesh position={[0, -2.4, 0]}>
              <boxGeometry args={[5.4, 0.2, 0.25]} />
              <meshStandardMaterial color="#ea580c" clippingPlanes={clippingPlanes} />
            </mesh>
          )}
        </>
      )}

      {showLabels && (
        <>
          <EngineeringLabelPin pos={[0, 1.35, 0.2]} text={`Pha FEM ${femPhase}: Lưới biến dạng minh họa (Chưa phải PLAXIS thật)`} tone="warning" show={showLabels} />
          <EngineeringLabelPin pos={[-2.6, -2.1, 2.2]} text="Chuyển vị ngang bụng tường Plate u_x" tone="highlight" show={showLabels && !beforeMode} />
        </>
      )}
    </group>
  );
};
