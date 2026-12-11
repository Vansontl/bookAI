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
  const [subtitle, setSubtitle] = useState<string>("");
  const [prerenderedUrl, setPrerenderedUrl] = useState<string | null>(null);
  const activeStreamIdRef = useRef<string | null>(null);

  useEffect(() => {
    const ctrl = controllerRef.current!;
    ctrl.onStateChange = setState;
    ctrl.onSubtitleCue = (cue: SubtitleCue | null) => setSubtitle(cue?.text || "");
    ctrl.onPrerenderedUrlChange = setPrerenderedUrl;
    ctrl.attach(videoARef.current, videoBRef.current, canvasRef.current);
    ctrl.preloadVisemeBank().catch(() => undefined);
    return () => {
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
    const sid = activeStreamIdRef.current;
    activeStreamIdRef.current = null;
    controllerRef.current?.stop("interrupted");
    if (sid) {
      await apiFetch(`/avatar/stream/${sid}/cancel`, { method: "POST" }).catch(() => undefined);
    }
    setTimeout(() => controllerRef.current?.setState("idle"), 450);
  }, []);

  const speakText = useCallback(
    async (
      text: string,
      opts?: {
        mode?: "auto" | "prerender" | "viseme";
        bookId?: string;
        rate?: number;
        speakingState?: AvatarStateName;
      }
    ) => {
      const ctrl = controllerRef.current!;
      reattach();
      ctrl.setState("preparing");
      setSubtitle("Đang chuẩn bị giọng giảng tiếng Việt...");
      try {
        const res = await apiFetch<AvatarSpeakPayload>("/avatar/speak", {
          method: "POST",
          body: JSON.stringify({
            text,
            mode: opts?.mode || "viseme",
            book_id: opts?.bookId,
            rate: opts?.rate || 1.0,
          }),
        });
        setSubtitle(res.spoken_text);
        await ctrl.playPayload(res, getAuthToken(), opts?.speakingState || "speaking");
        return res;
      } catch (err) {
        ctrl.setState("error");
        throw err;
      }
    },
    [reattach]
  );

  const playStreamAnswer = useCallback(
    async (text: string, bookId?: string) => {
      const ctrl = controllerRef.current!;
      reattach();
      ctrl.setState("thinking");
      const res = await apiFetch<{ session_id: string; segments: AvatarSpeakPayload[] }>("/avatar/stream", {
        method: "POST",
        body: JSON.stringify({ text, book_id: bookId, use_musetalk_chunks: false }),
      });
      activeStreamIdRef.current = res.session_id;
      await ctrl.playStream(res.segments, getAuthToken());
      activeStreamIdRef.current = null;
    },
    [reattach]
  );

  const handlePrerenderEnded = useCallback(() => {
    controllerRef.current?.stop("idle");
  }, []);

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
