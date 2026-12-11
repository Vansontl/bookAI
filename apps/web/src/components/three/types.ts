import type * as THREE from "three";

export interface ViewerPartInfo {
  id: string;
  name: string;
  role: string;
  specs: string;
  category?: "Địa tầng" | "Thiết bị" | "Kết cấu" | "Quan trắc";
}

export interface GeotechSceneProps {
  slug: string;
  stageIndex: number;
  maxStage: number;
  isPlaying: boolean;
  speed: number;
  beforeMode: boolean;
  highQuality: boolean;
  showSoil: boolean;
  showEquipment: boolean;
  showStructure: boolean;
  showLabels: boolean;
  params: Record<string, number>;
  clippingPlanes: THREE.Plane[];
  onSelectPart: (part: ViewerPartInfo) => void;
}
