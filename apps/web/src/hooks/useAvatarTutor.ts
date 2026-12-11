import { useCallback, useEffect, useRef, useState } from "react";
import { apiFetch, getAuthToken } from "../lib/api";
import { AvatarController, type AvatarSpeakPayload, type SubtitleCue } from "../lib/AvatarController";
import type { AvatarPlacement, AvatarStateName } from "../types";

export function useAvatarTutor(initialPlacement: AvatarPlacement = "sidebar") {
  const controllerRef = useRef<AvatarController | null>(null);
  if (!controllerRef.current) {
    controllerRef.current = new AvatarController();
  }
  const videoARef = useRef<HTMLVideoElement | null>(null);
  const videoBRef = useRef<HTMLVideoElement | null>(null);
  const canvasRef = useRef<HTMLCanvasElement | null>(null);

  const [state, setState] = useState<AvatarStateName>("idle");
  const [placement, setPlacement] = useState<AvatarPlacement>(initialPlacement);
  const placementRef = useRef(placement);
  placementRef.current = placement;
  const [subtitle, setSubtitle] = useState<string>("");
  const [prerenderedUrl, setPrerenderedUrl] = useState<string | null>(null);
  const activeStreamIdRef = useRef<string | null>(null);
  const requestRef = useRef<AbortController | null>(null);
  const generationRef = useRef(0);

  useEffect(() => {
    const ctrl = controllerRef.current!;
    ctrl.onStateChange = setState;
    ctrl.onSubtitleCue = (cue: SubtitleCue | null) => setSubtitle(cue?.text || "");
    ctrl.onPrerenderedUrlChange = setPrerenderedUrl;
    ctrl.attach(videoARef.current, videoBRef.current, canvasRef.current);
    ctrl.preloadVisemeBank().catch(() => undefined);
    return () => {
      generationRef.current += 1;
      requestRef.current?.abort();
      ctrl.stop("idle");
    };
  }, []);

  useEffect(() => {
    const ctrl = controllerRef.current!;
    ctrl.attach(videoARef.current, videoBRef.current, canvasRef.current);
  }, [prerenderedUrl, placement]);

  const reattach = useCallback(() => {
    controllerRef.current?.attach(videoARef.current, videoBRef.current, canvasRef.current);
  }, []);

  const interrupt = useCallback(async () => {
    generationRef.current += 1;
    requestRef.current?.abort();
    requestRef.current = null;
    const sid = activeStreamIdRef.current;
    activeStreamIdRef.current = null;
    controllerRef.current?.stop("interrupted");
    if (sid) {
      await apiFetch(`/avatar/stream/${sid}/cancel`, { method: "POST" }).catch(() => undefined);
    }
    // No delayed state reset: it can overwrite the next question.
  }, []);

  const speakText = useCallback(
    async (
      text: string,
      opts?: {
        mode?: "auto" | "prerender" | "viseme";
        bookId?: string;
        rate?: number;
        speakingState?: AvatarStateName;
        onReady?: (payload: AvatarSpeakPayload) => void;
      }
    ) => {
      const ctrl = controllerRef.current!;
      requestRef.current?.abort();
      const request = new AbortController();
      requestRef.current = request;
      const generation = ++generationRef.current;
      ctrl.stop("preparing");
      reattach();
      ctrl.setState("preparing");
      setSubtitle("Đang chuẩn bị giọng giảng tiếng Việt...");
      try {
        const res = await apiFetch<AvatarSpeakPayload>("/avatar/speak", {
          method: "POST",
          signal: request.signal,
          body: JSON.stringify({
            text,
            mode: ["audio_only", "hidden", "collapsed"].includes(placementRef.current) ? "viseme" : (opts?.mode || "viseme"),
            book_id: opts?.bookId,
            rate: opts?.rate || 1.0,
          }),
        });
        if (request.signal.aborted || generation !== generationRef.current) return null;
        opts?.onReady?.(res);
        setSubtitle(res.spoken_text);
        const playable = ["audio_only", "hidden", "collapsed"].includes(placementRef.current) && res.mode === "prerender" ? { ...res, mode: "viseme_bank" as const, video_url: null } : res;
        const completed = await ctrl.playPayload(playable, getAuthToken(), opts?.speakingState || "speaking");
        return completed && generation === generationRef.current ? res : null;
      } catch (err) {
        if (request.signal.aborted || generation !== generationRef.current) return null;
        ctrl.setState("error");
        throw err;
      } finally {
        if (requestRef.current === request) requestRef.current = null;
      }
    },
    [reattach]
  );

  const playStreamAnswer = useCallback(
    async (text: string, bookId?: string) => {
      const ctrl = controllerRef.current!;
      requestRef.current?.abort();
      const request = new AbortController();
      requestRef.current = request;
      const generation = ++generationRef.current;
      ctrl.stop("thinking");
      reattach();
      try {
        const res = await apiFetch<{ session_id: string; segments: AvatarSpeakPayload[] }>("/avatar/stream", {
          method: "POST", signal: request.signal,
          body: JSON.stringify({ text, book_id: bookId, use_musetalk_chunks: false }),
        });
        if (generation !== generationRef.current || request.signal.aborted) return;
        activeStreamIdRef.current = res.session_id;
        await ctrl.playStream(res.segments, getAuthToken());
      } catch (err) {
        if (!request.signal.aborted && generation === generationRef.current) throw err;
      } finally {
        if (generation === generationRef.current) activeStreamIdRef.current = null;
        if (requestRef.current === request) requestRef.current = null;
      }
    },
    [reattach]
  );

  const handlePrerenderEnded = useCallback((ok = true) => {
    controllerRef.current?.completePrerender(ok);
  }, []);

  useEffect(() => {
    if (prerenderedUrl && ["audio_only", "hidden", "collapsed"].includes(placement)) {
      controllerRef.current?.completePrerender(false);
    }
  }, [placement, prerenderedUrl]);

  return {
    controller: controllerRef.current!,
    videoARef,
    videoBRef,
    canvasRef,
    state,
    setState: (st: AvatarStateName) => controllerRef.current?.setState(st),
    placement,
    setPlacement,
    subtitle,
    setSubtitle,
    prerenderedUrl,
    handlePrerenderEnded,
    reattach,
    interrupt,
    speakText,
    playStreamAnswer,
  };
}
