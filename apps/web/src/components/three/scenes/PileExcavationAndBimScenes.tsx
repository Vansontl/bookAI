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
  ConcreteMixerTruck,
  CrawlerCrane,
  GroutMixingStation,
  HydraulicExcavator,
  PileDriverAndStaticPress,
  RotaryDrillingRig,
} from "../EquipmentModels";
import type { GeotechSceneProps } from "../types";

/** Helper to render an extruded U-shaped corrugated Larsen sheet-pile wall via InstancedMesh. */
const LarsenSheetPileWall: React.FC<{
  count: number;
  pitch?: number;
  height: number;
  position: [number, number, number];
  rotationY?: number;
  highQuality: boolean;
  clippingPlanes: THREE.Plane[];
  onClick?: (e: any) => void;
}> = ({ count, pitch = 0.42, height, position, rotationY = 0, highQuality, clippingPlanes, onClick }) => {
  const meshRef = useRef<THREE.InstancedMesh | null>(null);

  const uGeom = useMemo(() => {
    const shape = new THREE.Shape();
    const hw = pitch * 0.48;
    const d = 0.14;
    shape.moveTo(-hw, -d * 0.5);
    shape.lineTo(-hw * 0.65, -d * 0.5);
    shape.lineTo(-hw * 0.42, d * 0.5);
    shape.lineTo(hw * 0.42, d * 0.5);
    shape.lineTo(hw * 0.65, -d * 0.5);
    shape.lineTo(hw, -d * 0.5);
    shape.lineTo(hw, -d * 0.5 + 0.045);
    shape.lineTo(hw * 0.58, -d * 0.5 + 0.045);
    shape.lineTo(hw * 0.36, d * 0.5 + 0.045);
    shape.lineTo(-hw * 0.36, d * 0.5 + 0.045);
    shape.lineTo(-hw * 0.58, -d * 0.5 + 0.045);
    shape.lineTo(-hw, -d * 0.5 + 0.045);
    shape.closePath();

    const g = new THREE.ExtrudeGeometry(shape, { depth: height, bevelEnabled: false, steps: 1 });
    g.rotateX(Math.PI / 2);
    g.computeVertexNormals();
    return g;
  }, [pitch, height]);

  useEffect(() => {
    if (!meshRef.current) return;
    const dummy = new THREE.Object3D();
    for (let i = 0; i < count; i++) {
      const x = (i - (count - 1) * 0.5) * pitch;
      const flipZ = i % 2 === 1 ? Math.PI : 0;
      dummy.position.set(x, 0, i % 2 === 1 ? 0.04 : -0.04);
      dummy.rotation.set(0, flipZ, 0);
      dummy.updateMatrix();
      meshRef.current.setMatrixAt(i, dummy.matrix);
    }
    meshRef.current.instanceMatrix.needsUpdate = true;
  }, [count, pitch, height]);

  useEffect(() => () => uGeom.dispose(), [uGeom]);

  return (
    <instancedMesh
      ref={meshRef}
      args={[uGeom, undefined, count]}
      position={position}
      rotation={[0, rotationY, 0]}
      castShadow
      receiveShadow
      onClick={onClick}
    >
      <meshStandardMaterial {...getPbrMaterialProps("larsenRustSteel", clippingPlanes, { repeat: [1, 3], highQuality })} />
    </instancedMesh>
  );
};

/** Helper to render spiral rebar cage cleanly for bored piles */
const DetailedRebarCage: React.FC<{
  radius: number;
  length: number;
  position: [number, number, number];
  barCount?: number;
  withSonicTubes?: boolean;
  highQuality: boolean;
  clippingPlanes: THREE.Plane[];
  onClick?: (e: any) => void;
}> = ({ radius, length, position, barCount = 12, withSonicTubes = true, highQuality, clippingPlanes, onClick }) => {
  const barRef = useRef<THREE.InstancedMesh | null>(null);
  const hoopPositions = useMemo(() => {
    const n = Math.max(6, Math.floor(length / 0.36));
    return Array.from({ length: n }, (_, i) => -0.15 - (i / Math.max(1, n - 1)) * (length - 0.3));
  }, [length]);

  useEffect(() => {
    if (!barRef.current) return;
    const dummy = new THREE.Object3D();
    for (let i = 0; i < barCount; i++) {
      const a = (i / barCount) * Math.PI * 2;
      dummy.position.set(Math.cos(a) * radius, -length * 0.5, Math.sin(a) * radius);
      dummy.rotation.set(0, 0, 0);
      dummy.updateMatrix();
      barRef.current.setMatrixAt(i, dummy.matrix);
    }
    barRef.current.instanceMatrix.needsUpdate = true;
  }, [barCount, radius, length]);

  return (
    <group position={position} onClick={onClick}>
      <instancedMesh ref={barRef} args={[undefined, undefined, barCount]} castShadow>
        <cylinderGeometry args={[0.02, 0.02, length, 8]} />
        <meshStandardMaterial {...getPbrMaterialProps("rebarDarkSteel", clippingPlanes, { highQuality })} />
      </instancedMesh>

      {/* Spiral stiffener hoops */}
      {hoopPositions.map((hy, idx) => (
        <mesh key={idx} position={[0, hy, 0]} rotation={[Math.PI / 2, 0, 0]}>
          <torusGeometry args={[radius + 0.015, 0.012, 6, 20]} />
          <meshStandardMaterial {...getPbrMaterialProps("rebarDarkSteel", clippingPlanes, { highQuality })} />
        </mesh>
      ))}

      {/* Sonic Cross-Hole Logging (Siêu âm) steel/PVC inspection tubes */}
      {withSonicTubes &&
        [0, (2 * Math.PI) / 3, (4 * Math.PI) / 3].map((ang, i) => (
          <mesh key={i} position={[Math.cos(ang) * (radius * 0.72), -length * 0.48, Math.sin(ang) * (radius * 0.72)]}>
            <cylinderGeometry args={[0.024, 0.024, length + 0.35, 8]} />
            <meshStandardMaterial color="#0284c7" roughness={0.35} metalness={0.65} clippingPlanes={clippingPlanes} />
          </mesh>
        ))}

      {/* Precast concrete alignment spacer wheels (con kê định tâm) */}
      {[-length * 0.2, -length * 0.55, -length * 0.85].map((sy, idx) =>
        [0, Math.PI / 2, Math.PI, (3 * Math.PI) / 2].map((a, j) => (
          <mesh key={`${idx}_${j}`} position={[Math.cos(a) * (radius + 0.04), sy, Math.sin(a) * (radius + 0.04)]} rotation={[0, a, 0]}>
            <cylinderGeometry args={[0.055, 0.055, 0.03, 10]} />
            <meshStandardMaterial color="#cbd5e1" roughness={0.85} clippingPlanes={clippingPlanes} />
          </mesh>
        ))
      )}
    </group>
  );
};

// ===========================================================================
// 1. CHAPTER 4: BORED PILE CONSTRUCTION (5 TEXTBOOK STAGES)
// ===========================================================================
export const Ch4BoredPileScene: React.FC<GeotechSceneProps> = ({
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
  const pileDia = params.pile_diameter_m ?? params.diameter_m ?? 1.0;
  const pileLenM = params.pile_length_m ?? params.length_m ?? 18.0;
  const scenePileDepth = Math.min(6.4, Math.max(4.0, pileLenM * 0.3));
  const pileR = Math.max(0.32, Math.min(0.68, pileDia * 0.45));
  const casingDepth = Math.min(2.3, Math.max(1.2, (params.casing_length_m ?? 4.0) * 0.42));

  const tremieGroupRef = useRef<THREE.Group | null>(null);
  const concreteRef = useRef<THREE.Mesh | null>(null);
  const phaseRef = useRef(0);

  useFrame((_, delta) => {
    if (isPlaying) phaseRef.current += delta * speed;
    const t = phaseRef.current;

    if (tremieGroupRef.current && stageIndex >= 4) {
      // Gentle surging motion of Tremie during concrete pour
      tremieGroupRef.current.position.y = stageIndex >= 5 ? 0.35 + Math.sin(t * 1.4) * 0.25 : 0;
    }
    if (concreteRef.current && stageIndex >= 5) {
      const animFrac = isPlaying ? 0.45 + 0.52 * (Math.sin(t * 0.7 - Math.PI / 2) * 0.5 + 0.5) : 0.96;
      const hCur = Math.max(0.4, scenePileDepth * animFrac);
      concreteRef.current.scale.y = hCur / scenePileDepth;
      concreteRef.current.position.y = -scenePileDepth + hCur * 0.5;
    }
  });

  const showCasing = !beforeMode && showStructure && stageIndex >= 1;
  const showSlurry = !beforeMode && showStructure && stageIndex >= 2;
  const showCage = !beforeMode && showStructure && stageIndex >= 3;
  const showTremie = !beforeMode && showStructure && stageIndex >= 4;
  const showConcrete = !beforeMode && showStructure && stageIndex >= 5;

  const cageDropY = stageIndex === 3 && isPlaying ? 0.7 : 0.05;

  return (
    <group>
      <GeologicalBlock
        cutoutMode="front_borehole"
        groundwaterY={-1.15}
        showSoil={showSoil}
        showLabels={showLabels}
        highQuality={highQuality}
        clippingPlanes={clippingPlanes}
        onSelectPart={onSelectPart}
      />

      <SiteSurfaceContext
        variant="standard"
        highQuality={highQuality}
        clippingPlanes={clippingPlanes}
        onSelectPart={onSelectPart}
      />

      {/* Bentonite Slurry Reservoir Tank & Mud Pumps behind borehole */}
      {showEquipment && stageIndex >= 2 && stageIndex <= 5 && (
        <GroutMixingStation
          position={[4.2, 0.02, -2.9]}
          rotationY={-0.35}
          scale={0.85}
          highQuality={highQuality}
          clippingPlanes={clippingPlanes}
          onSelectPart={(p) =>
            onSelectPart({
              ...p,
              id: "bentonite_plant",
              name: "Trạm trộn & Bể tuần hoàn dung dịch Bentonite",
              role: "Cấp dung dịch giữ thành hố khoan (tỷ trọng 1.05–1.15 g/cm³) cao hơn MNN ≥ 1.5–2 m",
            })
          }
        />
      )}

      {/* Stage 1-2: Rotary Drilling Rig actively boring shaft */}
      {showEquipment && stageIndex <= 2 && (
        <RotaryDrillingRig
          position={[0, 0.02, -2.15]}
          activeDrilling={stageIndex === 2}
          drillTargetDepth={scenePileDepth}
          bucketRadius={pileR * 0.92}
          isPlaying={isPlaying}
          speed={speed}
          highQuality={highQuality}
          clippingPlanes={clippingPlanes}
          onSelectPart={onSelectPart}
        />
      )}

      {/* Stage 3-4: Crawler Lattice Service Crane lowering Rebar Cage & Tremie */}
      {showEquipment && (stageIndex === 3 || stageIndex === 4) && (
        <CrawlerCrane
          position={[-3.35, 0.02, -2.35]}
          rotationY={0.94}
          hookLocalTarget={[0, stageIndex === 3 ? 2.4 : 2.9, 4.15]}
          highQuality={highQuality}
          clippingPlanes={clippingPlanes}
          onSelectPart={onSelectPart}
        />
      )}

      {/* Stage 5: Concrete Mixer Truck Discharging into Tremie Hopper */}
      {showEquipment && stageIndex >= 5 && (
        <ConcreteMixerTruck
          position={[2.75, 0.02, -0.35]}
          rotationY={-Math.PI / 2}
          isPouring
          isPlaying={isPlaying}
          speed={speed}
          highQuality={highQuality}
          clippingPlanes={clippingPlanes}
          onSelectPart={onSelectPart}
        />
      )}

      {/* Steel Casing Sleeve Collar (Ống vách thép) */}
      {showCasing && (
        <group
          position={[0, 0, 0]}
          onClick={(e) => {
            e.stopPropagation();
            onSelectPart({
              id: "steel_casing",
              category: "Kết cấu",
              name: `Ống vách thép đầu cọc (Casing Ø${(pileDia * 1000).toFixed(0)} mm)`,
              role: "Giữ ổn định đất mặt, định vị tâm cọc và tạo cột áp thủy tĩnh dung dịch giữ thành",
              specs: `Đỉnh ống nhô cao hơn mặt đất ≥ 0.3m; chiều sâu hạ ${casingDepth.toFixed(1)}m mô hình`,
            });
          }}
        >
          <mesh position={[0, -casingDepth * 0.5 + 0.35, 0]} castShadow>
            <cylinderGeometry args={[pileR + 0.08, pileR + 0.08, casingDepth, 28, 1, true]} />
            <meshStandardMaterial {...getPbrMaterialProps("machineryYellow", clippingPlanes, { tint: "#ea580c", highQuality })} />
          </mesh>
          {/* Top Flange Collar Ring */}
          <mesh position={[0, 0.35, 0]} rotation={[Math.PI / 2, 0, 0]}>
            <torusGeometry args={[pileR + 0.11, 0.038, 8, 28]} />
            <meshStandardMaterial {...getPbrMaterialProps("machineryYellow", clippingPlanes, { tint: "#ea580c", highQuality })} />
          </mesh>
          <EngineeringLabelPin pos={[pileR + 0.5, 0.55, 0.2]} text="Ống vách thép (Casing)" show={showLabels} />
        </group>
      )}

      {/* Bentonite Slurry Column inside Borehole (Translucent Fluid) */}
      {showSlurry && (
        <mesh position={[0, -scenePileDepth * 0.5 + 0.1, 0]}>
          <cylinderGeometry args={[pileR - 0.02, pileR - 0.02, scenePileDepth, 24]} />
          <meshStandardMaterial {...getPbrMaterialProps("bentoniteSlurry", clippingPlanes, { opacity: stageIndex >= 5 ? 0.25 : 0.48, highQuality })} />
        </mesh>
      )}

      {/* Spiral Rebar Cage + Sonic Logging Tubes */}
      {showCage && (
        <DetailedRebarCage
          radius={pileR * 0.78}
          length={scenePileDepth - 0.2}
          position={[0, cageDropY, 0]}
          barCount={12}
          highQuality={highQuality}
          clippingPlanes={clippingPlanes}
          onClick={(e) => {
            e.stopPropagation();
            onSelectPart({
              id: "rebar_cage",
              category: "Kết cấu",
              name: "Lồng cốt thép cọc khoan nhồi & Ống siêu âm",
              role: "Chịu mô-men uốn, lực cắt và bố trí 3 ống siêu âm kiểm tra khuyết tật thân cọc",
              specs: "Con kê định tâm đảm bảo lớp bảo vệ 5–7 cm; ống siêu âm Ø49–60mm bịt kín đáy",
            });
          }}
        />
      )}

      {/* Tremie Pipe Sections & Pouring Funnel Hopper */}
      {showTremie && (
        <group
          ref={tremieGroupRef}
          onClick={(e) => {
            e.stopPropagation();
            onSelectPart({
              id: "tremie_pipe",
              category: "Thiết bị",
              name: "Ống đổ bê tông Tremie & Phễu tiếp liệu",
              role: "Dẫn bê tông dẻo trực tiếp xuống đáy hố khoan theo nguyên lý vữa dâng đẩy dung dịch Bentonite",
              specs: "Đường kính D219–250mm; luôn duy trì chân ống ngập sâu trong bê tông tươi ≥ 1.5–2.0 m",
            });
          }}
        >
          <mesh position={[0, -scenePileDepth * 0.46 + 0.8, 0]} castShadow>
            <cylinderGeometry args={[0.11, 0.11, scenePileDepth + 1.1, 16]} />
            <meshStandardMaterial {...getPbrMaterialProps("tluBlueSteel", clippingPlanes, { highQuality })} />
          </mesh>
          {/* Joint Flange Collars along Tremie */}
          {[-0.2, -1.6, -3.0].map((fy, idx) => (
            <mesh key={idx} position={[0, fy, 0]}>
              <cylinderGeometry args={[0.145, 0.145, 0.09, 14]} />
              <meshStandardMaterial color="#f59e0b" roughness={0.4} metalness={0.6} clippingPlanes={clippingPlanes} />
            </mesh>
          ))}
          {/* Top Pouring Cone Hopper */}
          <mesh position={[0, 1.55, 0]} castShadow>
            <cylinderGeometry args={[0.46, 0.14, 0.65, 20]} />
            <meshStandardMaterial {...getPbrMaterialProps("machineryYellow", clippingPlanes, { tint: "#ea580c", highQuality })} />
          </mesh>
          <EngineeringLabelPin pos={[0.55, 1.65, 0.1]} text="Phễu & Ống Tremie" show={showLabels} />
        </group>
      )}

      {/* Cast-in-Place Concrete Core Rising from Bottom Up */}
      {showConcrete && (
        <mesh
          ref={concreteRef}
          position={[0, -scenePileDepth * 0.5, 0]}
          castShadow
          onClick={(e) => {
            e.stopPropagation();
            onSelectPart({
              id: "bored_pile_concrete",
              category: "Kết cấu",
              name: `Thân cọc BTCT đổ tại chỗ (Ø${(pileDia * 1000).toFixed(0)}mm)`,
              role: "Truyền tải trọng công trình qua lớp bùn yếu tới tầng chịu lực bằng ma sát thành và sức kháng mũi",
              specs: "Bê tông mác ≥ C30/B30, độ sụt 18–22 cm, đổ liên tục không gián đoạn",
            });
          }}
        >
          <cylinderGeometry args={[pileR - 0.015, pileR - 0.015, scenePileDepth, 28]} />
          <meshStandardMaterial {...getPbrMaterialProps("pouredConcrete", clippingPlanes, { repeat: [2, 5], highQuality })} />
        </mesh>
      )}

      {showLabels && showStructure && !beforeMode && (
        <>
          <EngineeringLabelPin pos={[-1.0, -2.5, 0.5]} text={`Cọc Ø${pileDia.toFixed(1)}m L=${pileLenM.toFixed(0)}m`} show />
          {stageIndex >= 5 && <EngineeringLabelPin pos={[0, -1.8, 0.65]} text="Bê tông dâng đẩy Bentonite" show tone="highlight" />}
        </>
      )}
    </group>
  );
};

// ===========================================================================
// 2. CHAPTER 4: PRECAST DRIVEN, STATIC PRESSED & STEEL PILES
// ===========================================================================
export const Ch4PrecastDrivenPressSteelScene: React.FC<GeotechSceneProps> = ({
  stageIndex,
  isPlaying,
  speed,
  beforeMode,
  highQuality,
  showSoil,
  showEquipment,
  showStructure,
  showLabels,
  clippingPlanes,
  onSelectPart,
}) => {
  return (
    <group>
      <GeologicalBlock
        cutoutMode="front_wide"
        groundwaterY={-1.15}
        showSoil={showSoil}
        showLabels={showLabels}
        highQuality={highQuality}
        clippingPlanes={clippingPlanes}
        onSelectPart={onSelectPart}
      />

      <SiteSurfaceContext
        variant="standard"
        highQuality={highQuality}
        clippingPlanes={clippingPlanes}
        onSelectPart={onSelectPart}
      />

      {/* LEFT SIDE: Diesel Hammer Driving Square Precast RC Pile */}
      {showEquipment && (
        <PileDriverAndStaticPress
          position={[-2.9, 0.02, 0.25]}
          mode={stageIndex >= 3 ? "vibro_hammer" : "diesel_hammer"}
          isPlaying={isPlaying}
          speed={speed}
          highQuality={highQuality}
          clippingPlanes={clippingPlanes}
          onSelectPart={onSelectPart}
        />
      )}

      {/* RIGHT SIDE: Hydraulic Static Pile Press Pressing Cylindrical Spun Concrete Pile (PHC) */}
      {showEquipment && (
        <PileDriverAndStaticPress
          position={[2.75, 0.02, 0.25]}
          mode="static_press"
          isPlaying={isPlaying}
          speed={speed}
          highQuality={highQuality}
          clippingPlanes={clippingPlanes}
          onSelectPart={onSelectPart}
        />
      )}

      {showStructure && !beforeMode && (
        <group>
          {/* Square Precast RC Pile with Welded Splice Plate & Pyramidal Shoe */}
          <group
            position={[-2.9, 0, 0.25]}
            onClick={(e) => {
              e.stopPropagation();
              onSelectPart({
                id: "precast_square_pile",
                category: "Kết cấu",
                name: "Cọc BTCT đúc sẵn tiết diện vuông (400×400 mm) nối bản mã hàn",
                role: "Hạ bằng búa đóng Diesel / búa rung tới tầng cát/sét cứng chịu lực",
                specs: "Gồm mũi cọc vát nhọn thép bảo vệ, móc cẩu, và mối nối hàn 4 mặt bản mã thép",
              });
            }}
          >
            <mesh position={[0, -1.85, 0]} castShadow>
              <boxGeometry args={[0.42, 4.8, 0.42]} />
              <meshStandardMaterial {...getPbrMaterialProps("pouredConcrete", clippingPlanes, { repeat: [1, 4], highQuality })} />
            </mesh>
            {/* Welded Steel Splice Joint Box */}
            <mesh position={[0, -0.85, 0]}>
              <boxGeometry args={[0.45, 0.26, 0.45]} />
              <meshStandardMaterial {...getPbrMaterialProps("larsenRustSteel", clippingPlanes, { highQuality })} />
            </mesh>
            {/* Pointed Pile Tip */}
            <mesh position={[0, -4.45, 0]} rotation={[0, Math.PI / 4, 0]}>
              <coneGeometry args={[0.3, 0.45, 4]} />
              <meshStandardMaterial color="#334155" metalness={0.8} roughness={0.35} clippingPlanes={clippingPlanes} />
            </mesh>
          </group>

          {/* Spun Hollow PHC Cylindrical Pile inside Static Press */}
          <group
            position={[2.75, 0, 0.25]}
            onClick={(e) => {
              e.stopPropagation();
              onSelectPart({
                id: "spun_phc_pile",
                category: "Kết cấu",
                name: "Cọc ống BTCT ly tâm ứng suất trước (PHC D500)",
                role: "Hạ bằng máy ép tĩnh thủy lực đọc đồng hồ lực ép Pép theo thời gian thực",
                specs: "Bê tông cường độ cao (C60–C80), chống nứt khi vận chuyển & cẩu lắp",
              });
            }}
          >
            <mesh position={[0, -1.75, 0]} castShadow>
              <cylinderGeometry args={[0.26, 0.26, 5.2, 20]} />
              <meshStandardMaterial {...getPbrMaterialProps("pouredConcrete", clippingPlanes, { repeat: [1, 4], highQuality })} />
            </mesh>
            {/* Steel Collar Splice */}
            <mesh position={[0, -0.5, 0]}>
              <cylinderGeometry args={[0.275, 0.275, 0.22, 20]} />
              <meshStandardMaterial {...getPbrMaterialProps("tluBlueSteel", clippingPlanes, { highQuality })} />
            </mesh>
          </group>

          {/* Steel H-Pile in center comparison slot */}
          <group
            position={[-0.1, 0, 0.35]}
            onClick={(e) => {
              e.stopPropagation();
              onSelectPart({
                id: "steel_h_pile",
                category: "Kết cấu",
                name: "Cọc thép hình chữ H (Steel H-Pile)",
                role: "Xuyên tầng cuội sỏi / đất chặt khó xuyên, chiều dài cọc linh hoạt, chịu kéo nhổ tốt",
                specs: "H350×350×12×19 mm; sơn phủ bảo vệ chống ăn mòn điện hóa trong nước ngầm",
              });
            }}
          >
            {[
              [-0.16, 0],
              [0.16, 0],
            ].map(([fx, idx]) => (
              <mesh key={idx} position={[fx, -2.1, 0]} castShadow>
                <boxGeometry args={[0.04, 4.9, 0.34]} />
                <meshStandardMaterial {...getPbrMaterialProps("larsenRustSteel", clippingPlanes, { highQuality })} />
              </mesh>
            ))}
            <mesh position={[0, -2.1, 0]} castShadow>
              <boxGeometry args={[0.32, 4.9, 0.04]} />
              <meshStandardMaterial {...getPbrMaterialProps("larsenRustSteel", clippingPlanes, { highQuality })} />
            </mesh>
          </group>
        </group>
      )}

      {showLabels && (
        <>
          <EngineeringLabelPin pos={[-2.9, 4.2, 0.3]} text="Đóng cọc vuông (Búa Diesel/Rung)" show />
          <EngineeringLabelPin pos={[-0.1, 0.65, 0.4]} text="Cọc thép chữ H" show />
          <EngineeringLabelPin pos={[2.75, 3.25, 0.3]} text="Ép tĩnh thủy lực (Cọc PHC)" show tone="highlight" />
        </>
      )}
    </group>
  );
};

// ===========================================================================
// 3. CHAPTER 5: URBAN DEEP EXCAVATION & RETAINING SUPPORT NEXT TO BUILDING
// ===========================================================================
export const Ch5DeepExcavationUrbanScene: React.FC<GeotechSceneProps> = ({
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
  const depthParam = params.excavation_depth_m ?? 6.5;
  const stagePitFrac = beforeMode ? 0.0 : stageIndex <= 1 ? 0.35 : stageIndex === 2 ? 0.72 : 1.0;
  const pitDepth = Math.min(3.8, Math.max(0.4, (depthParam * 0.46) * stagePitFrac));
  const pitDrawdown = !beforeMode && stageIndex >= 2 ? -pitDepth - 0.55 : -1.15;

  const showWalls = !beforeMode && showStructure && stageIndex >= 1;
  const showStrutsAndAnchors = !beforeMode && showStructure && stageIndex >= 2;
  const showSealPlug = !beforeMode && showStructure && stageIndex >= 3;

  return (
    <group>
      <GeologicalBlock
        cutoutMode={beforeMode ? "none" : "central_pit"}
        pitDepth={pitDepth}
        groundwaterY={-1.15}
        pitDrawdownY={pitDrawdown}
        showSoil={showSoil}
        showLabels={showLabels}
        highQuality={highQuality}
        clippingPlanes={clippingPlanes}
        onSelectPart={onSelectPart}
      />

      <SiteSurfaceContext
        variant="urban"
        showCabin={false}
        highQuality={highQuality}
        clippingPlanes={clippingPlanes}
        onSelectPart={onSelectPart}
      />

      {/* REALISTIC 4-STOREY URBAN RESIDENTIAL BUILDING ON LEFT BANK (Ch.5 Urban Case Study) */}
      <group
        position={[-5.05, 0.02, -1.6]}
        onClick={(e) => {
          e.stopPropagation();
          onSelectPart({
            id: "adjacent_urban_building",
            category: "Kết cấu",
            name: "Công trình nhà dân lân cận (4 tầng móng nông sát mép hố đào)",
            role: "Đối tượng nhạy cảm với chuyển vị ngang tường vây và hạ mực nước ngầm gây lún cố kết",
            specs: "Khoảng cách tới mép tường cừ ~ 2.2 m; yêu cầu quan trắc lún, nghiêng & vết nứt liên tục",
          });
        }}
      >
        {/* Shallow concrete strip footing protruding down into Soil Layer 1 */}
        <mesh position={[0, -0.45, 0]} castShadow>
          <boxGeometry args={[3.2, 0.85, 5.2]} />
          <meshStandardMaterial {...getPbrMaterialProps("pouredConcrete", clippingPlanes, { highQuality })} />
        </mesh>
        {/* Main 4-storey stucco superstructure */}
        <mesh position={[0, 3.0, 0]} castShadow receiveShadow>
          <boxGeometry args={[3.0, 6.0, 5.0]} />
          <meshStandardMaterial color="#efe8dc" roughness={0.8} clippingPlanes={clippingPlanes} />
        </mesh>
        {/* Floor slab cornice bands & recessed glass windows on Pit-facing (+X) & Front (+Z) facades */}
        {[0, 1, 2, 3].map((fl) => (
          <group key={fl} position={[0, 0.75 + fl * 1.42, 0]}>
            <mesh position={[0, -0.62, 0]}>
              <boxGeometry args={[3.14, 0.14, 5.14]} />
              <meshStandardMaterial color="#cbd5e1" roughness={0.7} clippingPlanes={clippingPlanes} />
            </mesh>
            {[-1.4, 0, 1.4].map((wz, wi) => (
              <mesh key={wi} position={[1.51, 0.08, wz]}>
                <boxGeometry args={[0.04, 0.72, 0.85]} />
                <meshStandardMaterial color="#1e3a5f" metalness={0.5} roughness={0.18} clippingPlanes={clippingPlanes} />
              </mesh>
            ))}
            {[-0.75, 0.75].map((wx, wi) => (
              <mesh key={wi} position={[wx, 0.08, 2.51]}>
                <boxGeometry args={[0.85, 0.72, 0.04]} />
                <meshStandardMaterial color="#1e3a5f" metalness={0.5} roughness={0.18} clippingPlanes={clippingPlanes} />
              </mesh>
            ))}
          </group>
        ))}
        {/* Rooftop parapet & stainless steel water tank */}
        <mesh position={[0, 6.1, 0]} castShadow>
          <boxGeometry args={[3.16, 0.24, 5.16]} />
          <meshStandardMaterial color="#64748b" roughness={0.65} clippingPlanes={clippingPlanes} />
        </mesh>
        <mesh position={[-0.6, 6.65, -0.8]} rotation={[0, 0, Math.PI / 2]} castShadow>
          <cylinderGeometry args={[0.42, 0.42, 1.1, 14]} />
          <meshStandardMaterial color="#e2e8f0" metalness={0.82} roughness={0.22} clippingPlanes={clippingPlanes} />
        </mesh>
      </group>

      {/* Excavator Working Inside/Beside Pit */}
      {showEquipment && !beforeMode && (
        <HydraulicExcavator
          position={[4.25, 0.02, -0.3]}
          rotationY={Math.PI * 0.52}
          bucketType="backhoe"
          isPlaying={isPlaying}
          speed={speed}
          highQuality={highQuality}
          clippingPlanes={clippingPlanes}
          onSelectPart={onSelectPart}
        />
      )}

      {/* Corrugated U-profile Larsen Steel Sheet Pile Retaining Perimeter + Rear Concrete Barrette */}
      {showWalls && (
        <group>
          {/* Left wall facing building (12 U-piles) */}
          <LarsenSheetPileWall
            count={13}
            pitch={0.42}
            height={5.6}
            position={[-2.82, 0.35, 0]}
            rotationY={Math.PI / 2}
            highQuality={highQuality}
            clippingPlanes={clippingPlanes}
            onClick={(e) => {
              e.stopPropagation();
              onSelectPart({
                id: "larsen_sheet_wall",
                category: "Kết cấu",
                name: "Tường cừ thép Larsen định hình (Sheet Pile Wall)",
                role: "Chống sạt lở vách hố đào và kéo dài đường thấm chống bùng đáy/xói ngầm",
                specs: "Khóa khớp âm-dương liên hoàn; chiều sâu cắm cừ vượt đáy hố đào để đảm bảo ổn định",
              });
            }}
          />
          {/* Right wall */}
          <LarsenSheetPileWall
            count={13}
            pitch={0.42}
            height={5.6}
            position={[2.82, 0.35, 0]}
            rotationY={Math.PI / 2}
            highQuality={highQuality}
            clippingPlanes={clippingPlanes}
          />
          {/* Rear wall: Diaphragm Concrete Wall / Barrette Panel Cutaway for comparison */}
          <mesh
            position={[0, -2.35, -2.75]}
            castShadow
            onClick={(e) => {
              e.stopPropagation();
              onSelectPart({
                id: "barrette_wall",
                category: "Kết cấu",
                name: "Tường chắn trong đất Barrette / Cọc vây BTCT dày 600–800mm",
                role: "Giải pháp độ cứng cao thay thế cừ thép khi hố đào sâu trong nền đất yếu sát nhà cao tầng",
                specs: "Độ cứng chống uốn EI lớn gấp nhiều lần cừ thép, hạn chế tối đa chuyển vị ngang δmax",
              });
            }}
          >
            <boxGeometry args={[5.75, 5.4, 0.34]} />
            <meshStandardMaterial {...getPbrMaterialProps("pouredConcrete", clippingPlanes, { repeat: [3, 3], highQuality })} />
          </mesh>
        </group>
      )}

      {/* Stage >= 2: 2 Tiers of Steel H-Beam Wales & Struts + Inclined Ground Anchors */}
      {showStrutsAndAnchors && (
        <group
          onClick={(e) => {
            e.stopPropagation();
            onSelectPart({
              id: "bracing_and_anchors",
              category: "Kết cấu",
              name: "Hệ giằng chống thép chữ H & Neo đất dự ứng lực (Struts & Ground Anchors)",
              role: "Chống lực đẩy chủ động của đất + áp lực nước ngầm vào tường chắn theo từng đợt đào",
              specs: "Dầm văng (Wales) phân tải sang các thanh chống ngang H350; bầu neo vữa khoan vào tầng cát/sét chặt",
            });
          }}
        >
          {[-0.85, -2.25].map((sy, tierIdx) => (
            <group key={tierIdx}>
              {/* Left & Right Wales */}
              {[-2.62, 2.62].map((wx, wi) => (
                <mesh key={wi} position={[wx, sy, 0]} castShadow>
                  <boxGeometry args={[0.24, 0.28, 5.4]} />
                  <meshStandardMaterial {...getPbrMaterialProps("machineryYellow", clippingPlanes, { tint: "#ea580c", highQuality })} />
                </mesh>
              ))}
              {/* Cross-Pit Steel H-Struts */}
              {[-1.7, 0.0, 1.7].map((sz, si) => (
                <mesh key={si} position={[0, sy, sz]} castShadow>
                  <boxGeometry args={[5.2, 0.24, 0.24]} />
                  <meshStandardMaterial {...getPbrMaterialProps("machineryYellow", clippingPlanes, { highQuality })} />
                </mesh>
              ))}
            </group>
          ))}

          {/* Right-side Inclined Prestressed Ground Anchors + Grouted Anchor Bulbs */}
          {[-1.2, 0.8].map((az, ai) => (
            <group key={ai} position={[2.85, -1.85, az]} rotation={[0, 0, -0.42]}>
              {/* Free Tendon Length */}
              <mesh position={[1.45, 0, 0]} rotation={[0, 0, Math.PI / 2]}>
                <cylinderGeometry args={[0.045, 0.045, 2.9, 10]} />
                <meshStandardMaterial {...getPbrMaterialProps("rebarDarkSteel", clippingPlanes, { highQuality })} />
              </mesh>
              {/* Grouted Fixed Anchor Bulb */}
              <mesh position={[3.3, 0, 0]} rotation={[0, 0, Math.PI / 2]}>
                <cylinderGeometry args={[0.16, 0.14, 1.7, 14]} />
                <meshStandardMaterial color="#059669" roughness={0.65} clippingPlanes={clippingPlanes} />
              </mesh>
            </group>
          ))}
        </group>
      )}

      {/* Stage 3: Concrete Bottom Seal Plug against Uplift (Mục 5.7.2) + Dewatering Pipe */}
      {showSealPlug && (
        <group>
          <mesh
            position={[0, -pitDepth + 0.16, 0]}
            receiveShadow
            onClick={(e) => {
              e.stopPropagation();
              onSelectPart({
                id: "seal_plug",
                category: "Kết cấu",
                name: "Bản bê tông bịt đáy hố móng chống đẩy nổi & Bơm tiêu nước",
                role: "Cân bằng áp lực đẩy nổi thủy tĩnh trước khi rút cạn hoàn toàn nước trong hố móng",
                specs: "Chiều dày hchọn kiểm tra theo trọng lượng bản thân + ma sát thành cọc (Mục 5.7.2)",
              });
            }}
          >
            <boxGeometry args={[5.45, 0.32, 5.1]} />
            <meshStandardMaterial {...getPbrMaterialProps("pouredConcrete", clippingPlanes, { repeat: [3, 3], highQuality })} />
          </mesh>
          {/* Dewatering header manifold pipe on right crest */}
          <mesh position={[3.15, 0.16, 0]} rotation={[Math.PI / 2, 0, 0]}>
            <cylinderGeometry args={[0.09, 0.09, 5.2, 12]} />
            <meshStandardMaterial color="#0284c7" roughness={0.35} metalness={0.5} clippingPlanes={clippingPlanes} />
          </mesh>
        </group>
      )}

      {showLabels && !beforeMode && (
        <>
          <EngineeringLabelPin pos={[-5.05, 6.8, -1.4]} text="Nhà 4 tầng lân cận (Rủi ro lún!)" show tone="warning" />
          <EngineeringLabelPin pos={[-2.8, 0.9, 1.2]} text="Tường cừ thép Larsen" show />
          {stageIndex >= 2 && <EngineeringLabelPin pos={[0, -0.5, 0.4]} text="Hệ giằng chống chữ H" show tone="highlight" />}
          {stageIndex >= 2 && <EngineeringLabelPin pos={[5.2, -3.1, 0.8]} text="Neo đất + Bầu neo vữa" show />}
        </>
      )}
    </group>
  );
};

// ===========================================================================
// 4. CHAPTER 6: BIM 4D CONSTRUCTION & IOT DIGITAL TWIN TELEMETRY
// ===========================================================================
export const Ch6Bim4DIotDigitalTwinScene: React.FC<GeotechSceneProps> = ({
  stageIndex,
  isPlaying,
  speed,
  beforeMode,
  highQuality,
  showSoil,
  showStructure,
  showLabels,
  params,
  clippingPlanes,
  onSelectPart,
}) => {
  const day = params.timeline_day ?? (stageIndex === 1 ? 18 : stageIndex === 2 ? 48 : 82);
  const pulseRef = useRef<THREE.Mesh | null>(null);
  const clashRef = useRef<THREE.Mesh | null>(null);
  const tRef = useRef(0);

  useFrame((_, delta) => {
    if (isPlaying) tRef.current += delta * speed;
    const p = 0.55 + 0.45 * Math.sin(tRef.current * 4.0);
    if (pulseRef.current) pulseRef.current.scale.setScalar(0.9 + p * 0.45);
    if (clashRef.current) clashRef.current.scale.setScalar(0.95 + p * 0.25);
  });

  const phasePiles = day >= 10;
  const phaseCapActive = day >= 30;
  const phaseSuperstructure = day >= 65;

  return (
    <group>
      <GeologicalBlock
        cutoutMode="front_wide"
        groundwaterY={-1.2}
        showSoil={showSoil}
        showLabels={showLabels}
        highQuality={highQuality}
        clippingPlanes={clippingPlanes}
        onSelectPart={onSelectPart}
      />

      <SiteSurfaceContext
        variant="standard"
        highQuality={highQuality}
        clippingPlanes={clippingPlanes}
        onSelectPart={onSelectPart}
      />

      {showStructure && !beforeMode && (
        <group>
          {/* Left Perimeter Retaining Secant Piles (Completed BIM Phase - Greenish Grey) */}
          <LarsenSheetPileWall
            count={10}
            pitch={0.42}
            height={4.8}
            position={[-3.2, 0.25, 0]}
            rotationY={Math.PI / 2}
            highQuality={highQuality}
            clippingPlanes={clippingPlanes}
          />

          {/* BIM 4D Substructure Piles (Completed Phase) */}
          {phasePiles &&
            [-1.3, 1.3].map((px) =>
              [-1.2, 1.2].map((pz) => (
                <mesh
                  key={`${px}_${pz}`}
                  position={[px, -2.6, pz]}
                  castShadow
                  onClick={(e) => {
                    e.stopPropagation();
                    onSelectPart({
                      id: "bim_piles",
                      category: "Kết cấu",
                      name: "Hệ cọc đài móng (BIM LOD 350 — Đã nghiệm thu hoàn thành)",
                      role: "Giai đoạn 1 trên đường găng tiến độ BIM 4D (Ngày 1–28)",
                      specs: "Liên kết hồ sơ nhật ký đổ bê tông & kết quả thử tải PDA trong DMS",
                    });
                  }}
                >
                  <cylinderGeometry args={[0.32, 0.32, 5.2, 18]} />
                  <meshStandardMaterial {...getPbrMaterialProps("pouredConcrete", clippingPlanes, { highQuality })} />
                </mesh>
              ))
            )}

          {/* Active BIM 4D Pile Cap Work Package (Cyan Highlight when actively under construction) */}
          {phaseCapActive && (
            <mesh
              position={[0, -0.05, 0]}
              castShadow
              onClick={(e) => {
                e.stopPropagation();
                onSelectPart({
                  id: "bim_cap_active",
                  category: "Kết cấu",
                  name: `Đài móng BTCT đang thi công (Tiến độ BIM 4D: Ngày ${day})`,
                  role: phaseSuperstructure ? "Đã hoàn công bản đài" : "Gói công việc ĐANG THI CÔNG (Active 4D Color Code)",
                  specs: "Kích thước đài 4.2×4.0×0.9m; kiểm tra xung đột thép cột chờ và ống kỹ thuật",
                });
              }}
            >
              <boxGeometry args={[4.2, 0.9, 4.0]} />
              <meshStandardMaterial
                color={phaseSuperstructure ? "#94a3b8" : "#0ea5e9"}
                transparent={!phaseSuperstructure}
                opacity={phaseSuperstructure ? 1 : 0.72}
                roughness={0.55}
                clippingPlanes={clippingPlanes}
              />
            </mesh>
          )}

          {/* Superstructure Columns & Clash Detection Marker */}
          {[-1.2, 1.2].map((cx) =>
            [-1.1, 1.1].map((cz) => (
              <mesh key={`${cx}_${cz}`} position={[cx, 1.55, cz]} castShadow>
                <boxGeometry args={[0.52, 2.4, 0.52]} />
                <meshStandardMaterial
                  color={phaseSuperstructure ? "#64748b" : "#818cf8"}
                  transparent={!phaseSuperstructure}
                  opacity={phaseSuperstructure ? 1 : 0.35}
                  wireframe={!phaseSuperstructure}
                  clippingPlanes={clippingPlanes}
                />
              </mesh>
            ))
          )}

          {/* BIM Clash Detection Marker between Pile Cap Starter Rebar & MEP Conduit */}
          <mesh
            ref={clashRef}
            position={[1.2, 0.55, 1.1]}
            onClick={(e) => {
              e.stopPropagation();
              onSelectPart({
                id: "bim_clash_04",
                category: "Quan trắc",
                name: "Điểm kiểm tra Xung đột BIM (#Clash-04)",
                role: "Phát hiện giao cắt sớm giữa ống thoát nước hạ tầng và cốt thép đầu cột trước khi đổ bê tông",
                specs: "Cho phép điều chỉnh cao độ ống ngay trên mô hình 3D, tránh đục phá hiện trường",
              });
            }}
          >
            <sphereGeometry args={[0.32, 16, 16]} />
            <meshStandardMaterial color="#f59e0b" emissive="#d97706" emissiveIntensity={0.6} transparent opacity={0.8} clippingPlanes={clippingPlanes} />
          </mesh>

          {/* SIMULATED IoT SENSOR NETWORK: Inclinometer + Piezometer + Settlement Prism + Solar Gateway */}
          <group
            onClick={(e) => {
              e.stopPropagation();
              onSelectPart({
                id: "iot_sensors_network",
                category: "Quan trắc",
                name: "Hệ thống Quan trắc IoT & Digital Twin (Dữ liệu mô phỏng giáo dục)",
                role: "Theo dõi chuyển vị ngang tường vây (Inclinometer), áp lực nước lỗ rỗng (Piezometer) và lún bề mặt",
                specs: `SIMULATED EDUCATIONAL TELEMETRY (Ngày ${day}): không phải số liệu cảm biến thực hay kết quả PLAXIS`,
              });
            }}
          >
            {/* Inclinometer yellow guide casing behind sheet pile wall */}
            <mesh position={[-3.65, -2.0, 0.3]}>
              <cylinderGeometry args={[0.075, 0.075, 4.9, 12]} />
              <meshStandardMaterial color="#eab308" roughness={0.35} clippingPlanes={clippingPlanes} />
            </mesh>
            <mesh ref={pulseRef} position={[-3.65, 0.52, 0.3]}>
              <sphereGeometry args={[0.14, 14, 14]} />
              <meshStandardMaterial color="#10b981" emissive="#059669" emissiveIntensity={0.85} clippingPlanes={clippingPlanes} />
            </mesh>

            {/* Solar LoRaWAN Gateway Mast */}
            <group position={[-4.5, 0.02, -2.2]}>
              <mesh position={[0, 1.4, 0]}>
                <cylinderGeometry args={[0.04, 0.05, 2.8, 10]} />
                <meshStandardMaterial color="#334155" metalness={0.8} roughness={0.3} clippingPlanes={clippingPlanes} />
              </mesh>
              <mesh position={[0, 2.45, 0.12]} rotation={[0.55, 0, 0]}>
                <boxGeometry args={[0.75, 0.04, 0.5]} />
                <meshStandardMaterial color="#1d4ed8" metalness={0.6} roughness={0.2} clippingPlanes={clippingPlanes} />
              </mesh>
            </group>

            {/* Vibrating-Wire Piezometer buried in saturated sand layer */}
            <mesh position={[2.8, -2.5, 0.9]}>
              <cylinderGeometry args={[0.08, 0.08, 0.45, 12]} />
              <meshStandardMaterial color="#0284c7" emissive="#0369a1" emissiveIntensity={0.6} clippingPlanes={clippingPlanes} />
            </mesh>
          </group>
        </group>
      )}

      {showLabels && (
        <>
          <EngineeringLabelPin pos={[-3.65, 1.15, 0.3]} text="Ống Inclinometer + IoT Gateway" show tone="telemetry" />
          <EngineeringLabelPin pos={[1.2, 1.2, 1.1]} text="Kiểm tra Xung đột BIM (#CR-04)" show tone="highlight" />
          <EngineeringLabelPin pos={[2.8, -1.9, 0.9]} text="Piezometer (Áp lực nước - Giả lập)" show tone="telemetry" />
        </>
      )}
    </group>
  );
};
