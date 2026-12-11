import type React from "react";
import type { GeotechSceneProps } from "./types";
import {
  Ch1ThreePhaseAndFoundationsScene,
  Ch2OtherSoftGroundMethodsScene,
  Ch2PvdPreloadingVacuumScene,
  Ch2SoilCementDsmVsJetScene,
  Ch3GroutCurtainSleevePipeScene,
} from "./scenes/GroundImprovementAndDamScenes";
import {
  Ch4BoredPileScene,
  Ch4PrecastDrivenPressSteelScene,
  Ch5DeepExcavationUrbanScene,
  Ch6Bim4DIotDigitalTwinScene,
} from "./scenes/PileExcavationAndBimScenes";
import {
  Ch2BambooMelaleucaPilesScene,
  Ch2DsmDeepSoilMixingScene,
  Ch2DynamicCompactionScene,
  Ch2JetGroutingScene,
  Ch2SandPilesScene,
  Ch2SoilReplacementCushionScene,
  Ch2SurfaceCompactionScene,
  Ch2VacuumConsolidationScene,
  Ch2VibroCompactionScene,
} from "./scenes/Ch2ExtendedSoftGroundScenes";
import {
  Ch3BentoniteSlurryTrenchScene,
  Ch3RockGroutingCurtainScene,
  Ch3SleevePipeSandGravelScene,
  Ch4DrivenPrecastPileScene,
  Ch4StaticPilePressingScene,
  Ch4SteelPileConstructionScene,
  Ch4VibratoryPileDrivingScene,
  Ch5BarretteDiaphragmWallScene,
  Ch5BottomSealingPlugScene,
  Ch5GroundAnchorsScene,
  Ch5LarsenSheetPileStrutScene,
  Ch5PrestressedConcreteSheetPileScene,
  Ch6PlaxisStagedAnalysisScene,
} from "./scenes/Ch3To6ExtendedTechniqueScenes";
import {
  Ch1ShallowFoundationsStressScene,
  Ch1WeakVsPermeableSoilScene,
  Ch2PvdSandDrainageScene,
  Ch2PvdSurchargeEmbankmentScene,
  Ch2SoilCementQcScene,
  Ch3GroutingIncidentsTable37Scene,
  Ch3GroutingTopDownCirculatingScene,
  Ch4BoredPileDefectsScene,
  Ch4BoredPileDryMethodScene,
  Ch4BoredPileQcTestingScene,
  Ch4PrecastLiftingSplicingScene,
  Ch5ExcavationTopDownHazardsScene,
  Ch5OpenCutSlopeDewateringScene,
  Ch6IotDmsGisMonitoringScene,
} from "./scenes/Part2ExtendedScenes";

export type SimulationSceneComponent = React.FC<GeotechSceneProps>;

export const SIMULATION_SCENE_REGISTRY: Record<string, SimulationSceneComponent> = {
  "ch1-three-phase-soil-foundations": Ch1ThreePhaseAndFoundationsScene,
  "ch1-shallow-foundations-stress": Ch1ShallowFoundationsStressScene,
  "ch1-weak-vs-permeable-soil": Ch1WeakVsPermeableSoilScene,
  "ch2-surface-compaction": Ch2SurfaceCompactionScene,
  "ch2-dynamic-compaction": Ch2DynamicCompactionScene,
  "ch2-vibro-compaction": Ch2VibroCompactionScene,
  "ch2-soil-replacement-cushion": Ch2SoilReplacementCushionScene,
  "ch2-pvd-sand-drainage": Ch2PvdSandDrainageScene,
  "ch2-pvd-surcharge-embankment": Ch2PvdSurchargeEmbankmentScene,
  "ch2-pvd-preloading-vacuum": Ch2PvdPreloadingVacuumScene,
  "ch2-vacuum-consolidation": Ch2VacuumConsolidationScene,
  "ch2-sand-piles": Ch2SandPilesScene,
  "ch2-bamboo-melaleuca-piles": Ch2BambooMelaleucaPilesScene,
  "ch2-dsm-deep-soil-mixing": Ch2DsmDeepSoilMixingScene,
  "ch2-jet-grouting": Ch2JetGroutingScene,
  "ch2-soil-cement-qc": Ch2SoilCementQcScene,
  "ch2-soil-cement-dsm-vs-jet": Ch2SoilCementDsmVsJetScene,
  "ch2-other-soft-ground-methods": Ch2OtherSoftGroundMethodsScene,
  "ch3-rock-grouting-curtain": Ch3RockGroutingCurtainScene,
  "ch3-grouting-topdown-circulating": Ch3GroutingTopDownCirculatingScene,
  "ch3-sleeve-pipe-sand-gravel": Ch3SleevePipeSandGravelScene,
  "ch3-grouting-incidents-table37": Ch3GroutingIncidentsTable37Scene,
  "ch3-bentonite-slurry-trench": Ch3BentoniteSlurryTrenchScene,
  "ch3-grout-curtain-sleeve-pipe": Ch3GroutCurtainSleevePipeScene,
  "ch4-precast-lifting-splicing": Ch4PrecastLiftingSplicingScene,
  "ch4-driven-precast-pile": Ch4DrivenPrecastPileScene,
  "ch4-static-pile-pressing": Ch4StaticPilePressingScene,
  "ch4-vibratory-pile-driving": Ch4VibratoryPileDrivingScene,
  "ch4-bored-pile-construction": Ch4BoredPileScene,
  "ch4-bored-pile-dry-method": Ch4BoredPileDryMethodScene,
  "ch4-bored-pile-qc-testing": Ch4BoredPileQcTestingScene,
  "ch4-bored-pile-defects": Ch4BoredPileDefectsScene,
  "ch4-steel-pile-construction": Ch4SteelPileConstructionScene,
  "ch4-precast-driven-press-steel": Ch4PrecastDrivenPressSteelScene,
  "ch5-open-cut-slope-dewatering": Ch5OpenCutSlopeDewateringScene,
  "ch5-larsen-sheet-pile-strut": Ch5LarsenSheetPileStrutScene,
  "ch5-prestressed-concrete-sheet-pile": Ch5PrestressedConcreteSheetPileScene,
  "ch5-barrette-diaphragm-wall": Ch5BarretteDiaphragmWallScene,
  "ch5-ground-anchors": Ch5GroundAnchorsScene,
  "ch5-bottom-sealing-plug": Ch5BottomSealingPlugScene,
  "ch5-excavation-topdown-hazards": Ch5ExcavationTopDownHazardsScene,
  "ch5-deep-excavation-urban": Ch5DeepExcavationUrbanScene,
  "ch6-plaxis-staged-analysis": Ch6PlaxisStagedAnalysisScene,
  "ch6-iot-dms-gis-monitoring": Ch6IotDmsGisMonitoringScene,
  "ch6-bim4d-iot-digital-twin": Ch6Bim4DIotDigitalTwinScene,
};

export function resolveSimulationSceneComponent(slug: string): SimulationSceneComponent {
  if (SIMULATION_SCENE_REGISTRY[slug]) {
    return SIMULATION_SCENE_REGISTRY[slug];
  }
  if (slug.includes("ch1")) return Ch1ThreePhaseAndFoundationsScene;
  if (slug.includes("ch3")) return Ch3GroutCurtainSleevePipeScene;
  if (slug.includes("ch5")) return Ch5DeepExcavationUrbanScene;
  if (slug.includes("ch6")) return Ch6Bim4DIotDigitalTwinScene;
  return Ch4BoredPileScene;
}
