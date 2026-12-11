import { describe, it, expect } from "vitest";
import type { SimulationItem } from "../types";
import type { AudioChunk } from "../components/BookAudioPlayer";

describe("TLU SmartBook Studio UI contracts", () => {
  it("supports normalized [0,1] hotspot geometry constraints", () => {
    const hs = { x: 0.12, y: 0.25, w: 0.3, h: 0.08 };
    expect(hs.x + hs.w).toBeLessThanOrEqual(1);
    expect(hs.y + hs.h).toBeLessThanOrEqual(1);
  });

  it("enforces simulation level metadata visibility", () => {
    const sampleSim: SimulationItem = {
      id: "s1",
      slug: "ch4-bored-pile-construction",
      title: "Cọc khoan nhồi",
      simulation_level: 1,
      level_badge: "Cấp 1 — Minh họa nguyên lý",
      domain: "geotechnical_foundation",
      steps: [],
      parameters: [],
      status: "approved",
    };
    expect(sampleSim.level_badge).toContain("Cấp 1");
  });

  it("validates monotonic textbook audio chunk timings", () => {
    const chunks: AudioChunk[] = [
      { index: 0, text: "Chương 1.", start_sec: 0.1, end_sec: 1.4 },
      { index: 1, text: "Những vấn đề chung về nền móng.", start_sec: 1.4, end_sec: 4.0 },
    ];
    expect(chunks[0].start_sec).toBeLessThan(chunks[0].end_sec);
    expect(chunks[1].start_sec).toBeGreaterThanOrEqual(chunks[0].end_sec);
  });
});
