import * as THREE from "three";

export type ProceduralMaterialKind =
  | "topsoil"
  | "softMud"
  | "siltySand"
  | "coarseGravel"
  | "bedrock"
  | "grassPad"
  | "compactedGravelPad"
  | "asphaltRoad"
  | "pouredConcrete"
  | "soilcrete"
  | "machineryYellow"
  | "tluBlueSteel"
  | "larsenRustSteel"
  | "rebarDarkSteel"
  | "waterSurface"
  | "bentoniteSlurry";

export interface ProceduralTextureBundle {
  map: THREE.Texture | null;
  bumpMap: THREE.Texture | null;
  roughnessMap: THREE.Texture | null;
  defaultRoughness: number;
  defaultMetalness: number;
  defaultBumpScale: number;
  fallbackColor: string;
}

interface RawCanvasSet {
  albedo: HTMLCanvasElement;
  bump: HTMLCanvasElement;
  rough: HTMLCanvasElement;
}

const rawCanvasCache = new Map<ProceduralMaterialKind, RawCanvasSet>();
const textureBundleCache = new Map<string, ProceduralTextureBundle>();

function mulberry32(seed: number): () => number {
  let a = seed >>> 0;
  return () => {
    a |= 0;
    a = (a + 0x6d2b79f5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

function clampByte(v: number): number {
  return v < 0 ? 0 : v > 255 ? 255 : v | 0;
}

function smoothstep(t: number): number {
  return t * t * (3 - 2 * t);
}

/**
 * Tileable 2D value noise on [0,1) x [0,1) with integer period `period`.
 */
function makeTileableNoise(seed: number, maxPeriod = 64) {
  const rand = mulberry32(seed);
  const table = new Float32Array(maxPeriod * maxPeriod);
  for (let i = 0; i < table.length; i++) {
    table[i] = rand();
  }

  const sample = (u: number, v: number, period: number): number => {
    const p = Math.min(period, maxPeriod);
    const x = ((u % 1) + 1) % 1 * p;
    const y = ((v % 1) + 1) % 1 * p;
    const x0 = Math.floor(x);
    const y0 = Math.floor(y);
    const tx = smoothstep(x - x0);
    const ty = smoothstep(y - y0);
    const x1 = (x0 + 1) % p;
    const y1 = (y0 + 1) % p;

    const v00 = table[(y0 % maxPeriod) * maxPeriod + (x0 % maxPeriod)];
    const v10 = table[(y0 % maxPeriod) * maxPeriod + (x1 % maxPeriod)];
    const v01 = table[(y1 % maxPeriod) * maxPeriod + (x0 % maxPeriod)];
    const v11 = table[(y1 % maxPeriod) * maxPeriod + (x1 % maxPeriod)];

    const a = v00 + (v10 - v00) * tx;
    const b = v01 + (v11 - v01) * tx;
    return a + (b - a) * ty;
  };

  const fbm = (u: number, v: number, basePeriod = 8, octaves = 4): number => {
    let sum = 0;
    let amp = 0.5;
    let norm = 0;
    let per = basePeriod;
    for (let o = 0; o < octaves; o++) {
      sum += sample(u, v, per) * amp;
      norm += amp;
      amp *= 0.5;
      per *= 2;
    }
    return sum / norm;
  };

  return { sample, fbm, rand };
}

const MATERIAL_META: Record<
  ProceduralMaterialKind,
  {
    seed: number;
    rgb: [number, number, number];
    fallbackColor: string;
    roughness: number;
    metalness: number;
    bumpScale: number;
  }
> = {
  topsoil: {
    seed: 1011,
    rgb: [132, 102, 71],
    fallbackColor: "#846647",
    roughness: 0.9,
    metalness: 0.03,
    bumpScale: 0.045,
  },
  softMud: {
    seed: 2027,
    rgb: [84, 77, 70],
    fallbackColor: "#544d46",
    roughness: 0.62,
    metalness: 0.05,
    bumpScale: 0.03,
  },
  siltySand: {
    seed: 3039,
    rgb: [188, 152, 104],
    fallbackColor: "#bc9868",
    roughness: 0.85,
    metalness: 0.02,
    bumpScale: 0.04,
  },
  coarseGravel: {
    seed: 4051,
    rgb: [148, 136, 120],
    fallbackColor: "#948878",
    roughness: 0.88,
    metalness: 0.04,
    bumpScale: 0.075,
  },
  bedrock: {
    seed: 5077,
    rgb: [104, 109, 115],
    fallbackColor: "#686d73",
    roughness: 0.82,
    metalness: 0.08,
    bumpScale: 0.07,
  },
  grassPad: {
    seed: 6089,
    rgb: [94, 134, 72],
    fallbackColor: "#5e8648",
    roughness: 0.92,
    metalness: 0.01,
    bumpScale: 0.035,
  },
  compactedGravelPad: {
    seed: 7013,
    rgb: [158, 156, 149],
    fallbackColor: "#9e9c95",
    roughness: 0.88,
    metalness: 0.04,
    bumpScale: 0.05,
  },
  asphaltRoad: {
    seed: 7529,
    rgb: [56, 60, 66],
    fallbackColor: "#383c42",
    roughness: 0.84,
    metalness: 0.06,
    bumpScale: 0.03,
  },
  pouredConcrete: {
    seed: 8017,
    rgb: [182, 188, 194],
    fallbackColor: "#b6bcc2",
    roughness: 0.76,
    metalness: 0.06,
    bumpScale: 0.035,
  },
  soilcrete: {
    seed: 8543,
    rgb: [154, 158, 150],
    fallbackColor: "#9a9e96",
    roughness: 0.86,
    metalness: 0.04,
    bumpScale: 0.06,
  },
  machineryYellow: {
    seed: 9011,
    rgb: [232, 162, 18],
    fallbackColor: "#e8a212",
    roughness: 0.38,
    metalness: 0.42,
    bumpScale: 0.018,
  },
  tluBlueSteel: {
    seed: 9319,
    rgb: [18, 92, 158],
    fallbackColor: "#125c9e",
    roughness: 0.36,
    metalness: 0.48,
    bumpScale: 0.018,
  },
  larsenRustSteel: {
    seed: 9623,
    rgb: [118, 79, 62],
    fallbackColor: "#764f3e",
    roughness: 0.58,
    metalness: 0.58,
    bumpScale: 0.055,
  },
  rebarDarkSteel: {
    seed: 9817,
    rgb: [74, 80, 88],
    fallbackColor: "#4a5058",
    roughness: 0.44,
    metalness: 0.74,
    bumpScale: 0.05,
  },
  waterSurface: {
    seed: 9931,
    rgb: [22, 146, 208],
    fallbackColor: "#1692d0",
    roughness: 0.14,
    metalness: 0.18,
    bumpScale: 0.028,
  },
  bentoniteSlurry: {
    seed: 9973,
    rgb: [122, 138, 102],
    fallbackColor: "#7a8a66",
    roughness: 0.28,
    metalness: 0.08,
    bumpScale: 0.02,
  },
};

function createCanvas(size: number): HTMLCanvasElement {
  const c = document.createElement("canvas");
  c.width = size;
  c.height = size;
  return c;
}

function buildRawCanvases(kind: ProceduralMaterialKind): RawCanvasSet | null {
  if (typeof document === "undefined") return null;
  const cached = rawCanvasCache.get(kind);
  if (cached) return cached;

  const size = 256;
  const meta = MATERIAL_META[kind];
  const { fbm, sample, rand } = makeTileableNoise(meta.seed, 64);

  const albedo = createCanvas(size);
  const bump = createCanvas(size);
  const rough = createCanvas(size);

  const aCtx = albedo.getContext("2d");
  const bCtx = bump.getContext("2d");
  const rCtx = rough.getContext("2d");
  if (!aCtx || !bCtx || !rCtx) return null;

  const aImg = aCtx.createImageData(size, size);
  const bImg = bCtx.createImageData(size, size);
  const rImg = rCtx.createImageData(size, size);

  const [baseR, baseG, baseB] = meta.rgb;

  // Pre-generate pebbles for coarseGravel & compactedGravelPad
  const pebbles: { x: number; y: number; rx: number; ry: number; shade: number; warm: number }[] = [];
  if (kind === "coarseGravel" || kind === "compactedGravelPad") {
    const count = kind === "coarseGravel" ? 135 : 190;
    for (let i = 0; i < count; i++) {
      pebbles.push({
        x: rand(),
        y: rand(),
        rx: (kind === "coarseGravel" ? 0.022 : 0.014) + rand() * (kind === "coarseGravel" ? 0.032 : 0.018),
        ry: (kind === "coarseGravel" ? 0.017 : 0.012) + rand() * (kind === "coarseGravel" ? 0.025 : 0.016),
        shade: (rand() - 0.45) * 65,
        warm: (rand() - 0.5) * 28,
      });
    }
  }

  for (let y = 0; y < size; y++) {
    const v = y / size;
    for (let x = 0; x < size; x++) {
      const u = x / size;
      const idx = (y * size + x) * 4;

      const nBroad = fbm(u, v, 6, 4); // [0..1]
      const nFine = sample(u, v, 48); // [0..1]
      const micro = (rand() - 0.5) * 0.14;

      let dr = (nBroad - 0.5) * 42 + (nFine - 0.5) * 22 + micro * 35;
      let dg = dr;
      let db = dr;
      let hVal = 128 + (nBroad - 0.5) * 80 + (nFine - 0.5) * 45;
      let roughByte = Math.round(meta.roughness * 255);

      switch (kind) {
        case "topsoil": {
          const clod = fbm(u * 1.5, v * 1.5, 10, 3);
          const rootStreak = Math.sin((u * 6 + nBroad * 2.2) * Math.PI * 2) * 0.5 + 0.5;
          dr += (clod - 0.5) * 34;
          dg += (clod - 0.5) * 28 + (rootStreak > 0.88 ? 10 : 0);
          db += (clod - 0.5) * 20;
          hVal = 120 + (clod - 0.5) * 110 + (nFine - 0.5) * 55;
          roughByte = 215 + Math.round((nBroad - 0.5) * 35);
          break;
        }
        case "softMud": {
          // Horizontal organic varves & wet sheen patches
          const varve = Math.sin((v * 14 + nBroad * 1.4) * Math.PI * 2);
          const wetPatch = fbm(u, v, 5, 3);
          const delta = varve * 10 + (wetPatch - 0.5) * 26;
          dr += delta - 4;
          dg += delta - 2;
          db += delta + 2;
          hVal = 128 + varve * 24 + (wetPatch - 0.5) * 45;
          roughByte = wetPatch > 0.56 ? 105 : 178;
          break;
        }
        case "siltySand": {
          // Sedimentary cross-bedding & quartz grain sparkle
          const bed = Math.sin((v * 18 + Math.sin(u * Math.PI * 2) * 0.45 + nBroad * 0.9) * Math.PI * 2);
          const grain = (rand() - 0.5) * 32;
          dr += bed * 13 + grain;
          dg += bed * 11 + grain * 0.92;
          db += bed * 7 + grain * 0.78;
          hVal = 128 + bed * 26 + grain * 1.4;
          roughByte = 205 + Math.round((nFine - 0.5) * 30);
          break;
        }
        case "coarseGravel":
        case "compactedGravelPad": {
          // Sandy/crushed matrix
          const grain = (rand() - 0.5) * 26;
          dr += grain;
          dg += grain;
          db += grain;
          hVal = 102 + (nFine - 0.5) * 45;
          break;
        }
        case "bedrock": {
          // Fractured rock joints & mineral veins
          const f1 = Math.abs(Math.sin((u * 3 + v * 5 + nBroad * 1.7) * Math.PI));
          const f2 = Math.abs(Math.sin((u * 6 - v * 2 + fbm(u + 0.3, v, 8, 3) * 1.5) * Math.PI));
          const crack = f1 < 0.055 || f2 < 0.045;
          const strata = Math.sin((v * 9 + nBroad * 0.8) * Math.PI * 2) * 11;
          if (crack) {
            dr -= 44;
            dg -= 42;
            db -= 38;
            hVal = 36;
            roughByte = 240;
          } else {
            dr += strata + (nFine - 0.5) * 18;
            dg += strata + (nFine - 0.5) * 18;
            db += strata + (nFine - 0.5) * 20;
            hVal = 145 + strata * 2.2 + (nBroad - 0.5) * 60;
            roughByte = 195 + Math.round((nBroad - 0.5) * 35);
          }
          break;
        }
        case "grassPad": {
          const blade = (rand() - 0.5) * 28;
          const patch = fbm(u, v, 7, 3);
          dr += (patch - 0.5) * 38 + blade * 0.7;
          dg += (patch - 0.5) * 46 + blade;
          db += (patch - 0.5) * 22 + blade * 0.5;
          hVal = 128 + blade * 1.8 + (patch - 0.5) * 40;
          roughByte = 230;
          break;
        }
        case "asphaltRoad": {
          const speckle = (rand() - 0.48) * 34;
          const track = Math.exp(-Math.pow((u - 0.32) * 10, 2)) + Math.exp(-Math.pow((u - 0.68) * 10, 2));
          dr = speckle - track * 7;
          dg = speckle - track * 7;
          db = speckle - track * 5;
          hVal = 128 + speckle * 1.5;
          roughByte = Math.round(215 - track * 40);
          break;
        }
        case "pouredConcrete": {
          // Formwork panel joints + subtle aggregate mottling
          const seamU = u < 0.014 || Math.abs(u - 0.5) < 0.007;
          const seamV = v < 0.014 || Math.abs(v - 0.5) < 0.007;
          const mottle = (nBroad - 0.5) * 24 + (nFine - 0.5) * 12;
          if (seamU || seamV) {
            dr = mottle - 26;
            dg = mottle - 26;
            db = mottle - 24;
            hVal = 78;
          } else {
            dr = mottle;
            dg = mottle;
            db = mottle + 2;
            hVal = 134 + mottle * 1.6;
          }
          roughByte = 192 + Math.round((nBroad - 0.5) * 28);
          break;
        }
        case "soilcrete": {
          // Helical auger mixing rings & rough cement-soil texture
          const ring = Math.sin((v * 22 + nBroad * 0.8) * Math.PI * 2);
          const grit = (rand() - 0.5) * 28;
          dr += ring * 14 + grit;
          dg += ring * 14 + grit;
          db += ring * 12 + grit;
          hVal = 128 + ring * 44 + grit * 1.3;
          roughByte = 218;
          break;
        }
        case "machineryYellow":
        case "tluBlueSteel": {
          // Brushed painted steel with subtle panel seam & edge grime
          const brush = (sample(u * 2, v * 0.25, 32) - 0.5) * 14;
          const panelBorder = u < 0.016 || v < 0.016;
          dr = brush - (panelBorder ? 28 : 0);
          dg = brush - (panelBorder ? 28 : 0);
          db = brush - (panelBorder ? 28 : 0);
          hVal = panelBorder ? 85 : 135 + brush * 1.5;
          roughByte = panelBorder ? 165 : 92 + Math.round((nBroad - 0.5) * 24);
          break;
        }
        case "larsenRustSteel": {
          // Vertical U-trough sheet pile ribs + weathered rust patina
          const rib = Math.sin(u * Math.PI * 2 * 6);
          const rust = fbm(u, v, 9, 4);
          dr = rib * 22 + (rust - 0.45) * 48;
          dg = rib * 18 + (rust - 0.5) * 24;
          db = rib * 16 - (rust - 0.45) * 18;
          hVal = 128 + rib * 68 + (rust - 0.5) * 35;
          roughByte = rust > 0.55 ? 185 : 122;
          break;
        }
        case "rebarDarkSteel": {
          // Diagonal transverse rebar ribs
          const ribWave = Math.sin((u * 4 + v * 20) * Math.PI * 2);
          const isRib = ribWave > 0.55;
          dr = (isRib ? 18 : -8) + (nFine - 0.5) * 12;
          dg = dr;
          db = dr + 3;
          hVal = isRib ? 215 : 105;
          roughByte = isRib ? 98 : 124;
          break;
        }
        case "waterSurface": {
          const w1 = Math.sin((u * 7 + v * 5 + nBroad * 1.4) * Math.PI * 2);
          const w2 = Math.sin((u * 4 - v * 9 + nFine * 0.8) * Math.PI * 2);
          const wave = (w1 + w2) * 0.5;
          dr = wave * 14;
          dg = wave * 20;
          db = wave * 26;
          hVal = 128 + wave * 64;
          roughByte = 34 + Math.round((wave + 1) * 12);
          break;
        }
        case "bentoniteSlurry": {
          const swirl = Math.sin((u * 4 + v * 6 + nBroad * 2.5) * Math.PI * 2);
          dr = swirl * 12 + (nBroad - 0.5) * 18;
          dg = swirl * 14 + (nBroad - 0.5) * 20;
          db = swirl * 9 + (nBroad - 0.5) * 14;
          hVal = 128 + swirl * 32;
          roughByte = 72;
          break;
        }
      }

      aImg.data[idx] = clampByte(baseR + dr);
      aImg.data[idx + 1] = clampByte(baseG + dg);
      aImg.data[idx + 2] = clampByte(baseB + db);
      aImg.data[idx + 3] = 255;

      const bByte = clampByte(hVal);
      bImg.data[idx] = bByte;
      bImg.data[idx + 1] = bByte;
      bImg.data[idx + 2] = bByte;
      bImg.data[idx + 3] = 255;

      const rByte = clampByte(roughByte);
      rImg.data[idx] = rByte;
      rImg.data[idx + 1] = rByte;
      rImg.data[idx + 2] = rByte;
      rImg.data[idx + 3] = 255;
    }
  }

  aCtx.putImageData(aImg, 0, 0);
  bCtx.putImageData(bImg, 0, 0);
  rCtx.putImageData(rImg, 0, 0);

  // Overlay crisp 2D vector details (pebbles, tie-rod dots, rivets) wrapped across tile edges
  if (pebbles.length > 0) {
    for (const p of pebbles) {
      for (const ox of [-1, 0, 1]) {
        for (const oy of [-1, 0, 1]) {
          const cx = (p.x + ox) * size;
          const cy = (p.y + oy) * size;
          const rx = p.rx * size;
          const ry = p.ry * size;
          if (cx + rx < 0 || cx - rx > size || cy + ry < 0 || cy - ry > size) continue;

          const grad = aCtx.createRadialGradient(cx - rx * 0.25, cy - ry * 0.25, rx * 0.1, cx, cy, Math.max(rx, ry));
          const rCol = clampByte(baseR + p.shade + p.warm + 18);
          const gCol = clampByte(baseG + p.shade + 14);
          const bCol = clampByte(baseB + p.shade - p.warm * 0.5 + 10);
          grad.addColorStop(0, `rgb(${rCol},${gCol},${bCol})`);
          grad.addColorStop(0.82, `rgb(${clampByte(rCol - 26)},${clampByte(gCol - 26)},${clampByte(bCol - 24)})`);
          grad.addColorStop(1, `rgba(55,48,40,0.85)`);

          aCtx.beginPath();
          aCtx.ellipse(cx, cy, rx, ry, (p.shade * 0.05) % Math.PI, 0, Math.PI * 2);
          aCtx.fillStyle = grad;
          aCtx.fill();

          const bGrad = bCtx.createRadialGradient(cx, cy, rx * 0.1, cx, cy, Math.max(rx, ry));
          bGrad.addColorStop(0, "rgb(235,235,235)");
          bGrad.addColorStop(1, "rgb(75,75,75)");
          bCtx.beginPath();
          bCtx.ellipse(cx, cy, rx, ry, (p.shade * 0.05) % Math.PI, 0, Math.PI * 2);
          bCtx.fillStyle = bGrad;
          bCtx.fill();
        }
      }
    }
  }

  if (kind === "pouredConcrete") {
    // Tie-rod cone dimples (lỗ ty cốp pha) on formwork panels
    const tieCoords = [
      [0.14, 0.16],
      [0.36, 0.16],
      [0.64, 0.16],
      [0.86, 0.16],
      [0.14, 0.34],
      [0.36, 0.34],
      [0.64, 0.34],
      [0.86, 0.34],
      [0.14, 0.66],
      [0.36, 0.66],
      [0.64, 0.66],
      [0.86, 0.66],
      [0.14, 0.84],
      [0.36, 0.84],
      [0.64, 0.84],
      [0.86, 0.84],
    ];
    for (const [tu, tv] of tieCoords) {
      aCtx.beginPath();
      aCtx.arc(tu * size, tv * size, 2.6, 0, Math.PI * 2);
      aCtx.fillStyle = "rgba(88, 94, 102, 0.72)";
      aCtx.fill();

      bCtx.beginPath();
      bCtx.arc(tu * size, tv * size, 2.8, 0, Math.PI * 2);
      bCtx.fillStyle = "rgb(52, 52, 52)";
      bCtx.fill();
    }
  }

  const set: RawCanvasSet = { albedo, bump, rough };
  rawCanvasCache.set(kind, set);
  return set;
}

export function getProceduralTextureBundle(
  kind: ProceduralMaterialKind,
  repeatX = 2,
  repeatY = 2
): ProceduralTextureBundle {
  const key = `${kind}:${repeatX.toFixed(2)}:${repeatY.toFixed(2)}`;
  const existing = textureBundleCache.get(key);
  if (existing) return existing;

  const meta = MATERIAL_META[kind];
  const raw = buildRawCanvases(kind);
  if (!raw) {
    return {
      map: null,
      bumpMap: null,
      roughnessMap: null,
      defaultRoughness: meta.roughness,
      defaultMetalness: meta.metalness,
      defaultBumpScale: meta.bumpScale,
      fallbackColor: meta.fallbackColor,
    };
  }

  const configureTex = (canvas: HTMLCanvasElement, isColor: boolean): THREE.CanvasTexture => {
    const tex = new THREE.CanvasTexture(canvas);
    tex.wrapS = THREE.RepeatWrapping;
    tex.wrapT = THREE.RepeatWrapping;
    tex.repeat.set(repeatX, repeatY);
    tex.anisotropy = 4;
    if (isColor) {
      tex.colorSpace = THREE.SRGBColorSpace;
    }
    tex.needsUpdate = true;
    return tex;
  };

  const bundle: ProceduralTextureBundle = {
    map: configureTex(raw.albedo, true),
    bumpMap: configureTex(raw.bump, false),
    roughnessMap: configureTex(raw.rough, false),
    defaultRoughness: meta.roughness,
    defaultMetalness: meta.metalness,
    defaultBumpScale: meta.bumpScale,
    fallbackColor: meta.fallbackColor,
  };

  textureBundleCache.set(key, bundle);
  return bundle;
}

export interface PbrMatOptions {
  repeat?: [number, number];
  tint?: string;
  opacity?: number;
  roughness?: number;
  metalness?: number;
  bumpScale?: number;
  emissive?: string;
  emissiveIntensity?: number;
  highQuality?: boolean;
  side?: THREE.Side;
  unclipped?: boolean;
}

export function getPbrMaterialProps(
  kind: ProceduralMaterialKind,
  clippingPlanes: THREE.Plane[],
  opts: PbrMatOptions = {}
) {
  const [rx, ry] = opts.repeat ?? [2, 2];
  const bundle = getProceduralTextureBundle(kind, rx, ry);
  const opacity = opts.opacity ?? 1;
  const useDetailMaps = opts.highQuality !== false;

  return {
    map: bundle.map ?? undefined,
    bumpMap: useDetailMaps ? bundle.bumpMap ?? undefined : undefined,
    bumpScale: useDetailMaps ? opts.bumpScale ?? bundle.defaultBumpScale : 0,
    roughnessMap: useDetailMaps ? bundle.roughnessMap ?? undefined : undefined,
    color: opts.tint ?? (bundle.map ? "#ffffff" : bundle.fallbackColor),
    roughness: opts.roughness ?? bundle.defaultRoughness,
    metalness: opts.metalness ?? bundle.defaultMetalness,
    emissive: opts.emissive ?? "#000000",
    emissiveIntensity: opts.emissiveIntensity ?? 0,
    transparent: opacity < 1,
    opacity,
    clippingPlanes: opts.unclipped ? [] : clippingPlanes,
    clipShadows: !opts.unclipped,
    side: opts.side ?? (THREE.DoubleSide as THREE.Side),
  };
}

export function disposeProceduralTextures(): void {
  for (const bundle of textureBundleCache.values()) {
    bundle.map?.dispose();
    bundle.bumpMap?.dispose();
    bundle.roughnessMap?.dispose();
  }
  textureBundleCache.clear();
  rawCanvasCache.clear();
}
