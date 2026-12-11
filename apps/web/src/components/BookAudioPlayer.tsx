import React, { useCallback, useEffect, useMemo, useRef, useState } from "react";
import {
  ChevronDown,
  ChevronUp,
  Download,
  FileAudio,
  Pause,
  Play,
  RotateCcw,
  RotateCw,
  SkipForward,
  Square,
  Volume2,
  X,
} from "lucide-react";
import { apiFetch, getAuthToken } from "../lib/api";

export interface AudioChunk {
  index: number;
  text: string;
  start_sec: number;
  end_sec: number;
}

export interface CustomSnippetRequest {
  id: number;
  text: string;
  pageNum?: number;
}

interface BookAudioPlayerProps {
  bookId: string;
  currentPage: number;
  printedPageNumber?: number | null;
  totalPages: number;
  onPageChange: (page: number) => void;
  playTrigger: number;
  customSnippet?: CustomSnippetRequest | null;
  onClearCustomSnippet?: () => void;
  onPlayingChange?: (playing: boolean) => void;
  onClose: () => void;
}

function formatAudioTime(sec: number): string {
  if (!Number.isFinite(sec) || sec < 0) return "0:00";
  const whole = Math.floor(sec);
  const mins = Math.floor(whole / 60);
  const secs = whole % 60;
  return `${mins}:${secs.toString().padStart(2, "0")}`;
}

export const BookAudioPlayer: React.FC<BookAudioPlayerProps> = ({
  bookId,
  currentPage,
  printedPageNumber,
  totalPages,
  onPageChange,
  playTrigger,
  customSnippet,
  onClearCustomSnippet,
  onPlayingChange,
  onClose,
}) => {
  const [voice, setVoice] = useState<"female" | "male">("female");
  const [speed, setSpeed] = useState<number>(1.0);
  const [autoAdvance, setAutoAdvance] = useState<boolean>(true);
  const [showTranscript, setShowTranscript] = useState<boolean>(false);

  const [loading, setLoading] = useState<boolean>(false);
  const [isPlaying, setIsPlaying] = useState<boolean>(false);
  const [engineMode, setEngineMode] = useState<"neural_mp3" | "browser_speech">("neural_mp3");
  const [errorMsg, setErrorMsg] = useState<string | null>(null);

  const [audioUrl, setAudioUrl] = useState<string | null>(null);
  const [chunks, setChunks] = useState<AudioChunk[]>([]);
  const [normalizedText, setNormalizedText] = useState<string>("");
  const [durationSec, setDurationSec] = useState<number>(0);
  const [currentTime, setCurrentTime] = useState<number>(0);
  const [activeTitle, setActiveTitle] = useState<string>("");

  const audioRef = useRef<HTMLAudioElement | null>(null);
  const shouldPlayNextRef = useRef<boolean>(false);
  const loadedKeyRef = useRef<string>("");
  const prefetchedKeyRef = useRef<string>("");
  const activeTranscriptItemRef = useRef<HTMLButtonElement | null>(null);
  const speechIntervalRef = useRef<number | null>(null);

  // Silently pre-warm the next page's MP3 while the user listens to the current page
  useEffect(() => {
    if (!isPlaying || engineMode !== "neural_mp3" || customSnippet || !autoAdvance) return;
    const nextPg = currentPage + 1;
    if (nextPg > totalPages) return;
    const pfKey = `${bookId}:${nextPg}:${voice}`;
    if (prefetchedKeyRef.current === pfKey) return;
    prefetchedKeyRef.current = pfKey;
    const tok = getAuthToken();
    const q = tok ? `&access_token=${encodeURIComponent(tok)}` : "";
    fetch(`/api/v1/books/${bookId}/pages/${nextPg}/audio?voice=${voice}${q}`).catch(() => undefined);
  }, [isPlaying, engineMode, customSnippet, autoAdvance, bookId, currentPage, totalPages, voice]);

  const stopBrowserSpeech = useCallback(() => {
    if (speechIntervalRef.current !== null) {
      window.clearInterval(speechIntervalRef.current);
      speechIntervalRef.current = null;
    }
    if (typeof window !== "undefined" && "speechSynthesis" in window) {
      try {
        window.speechSynthesis.cancel();
      } catch {
        // ignore
      }
    }
  }, []);

  useEffect(() => {
    onPlayingChange?.(isPlaying);
  }, [isPlaying, onPlayingChange]);

  // Apply playbackRate immediately whenever speed changes
  useEffect(() => {
    if (audioRef.current) {
      audioRef.current.playbackRate = speed;
    }
  }, [speed]);

  const startBrowserFallback = useCallback(
    (textToRead: string, estDur: number) => {
      stopBrowserSpeech();
      if (typeof window === "undefined" || !("speechSynthesis" in window) || !textToRead) {
        setErrorMsg("Trình duyệt không hỗ trợ phát giọng nói khi ngoại tuyến.");
        setIsPlaying(false);
        return;
      }
      setEngineMode("browser_speech");
      setErrorMsg(null);
      const utt = new SpeechSynthesisUtterance(textToRead);
      const voices = window.speechSynthesis.getVoices();
      const viVoice = voices.find((v) => v.lang.toLowerCase().startsWith("vi"));
      if (viVoice) utt.voice = viVoice;
      utt.lang = "vi-VN";
      utt.rate = speed;

      const totalEst = Math.max(2, estDur || textToRead.length / 13.5);
      setDurationSec(totalEst);
      setCurrentTime(0);
      setIsPlaying(true);

      const startedAt = Date.now();
      speechIntervalRef.current = window.setInterval(() => {
        const elapsed = ((Date.now() - startedAt) / 1000) * speed;
        setCurrentTime(Math.min(totalEst, elapsed));
      }, 250);

      utt.onend = () => {
        stopBrowserSpeech();
        setIsPlaying(false);
        setCurrentTime(totalEst);
        if (customSnippet) {
          onClearCustomSnippet?.();
        } else if (autoAdvance && currentPage < totalPages) {
          shouldPlayNextRef.current = true;
          onPageChange(currentPage + 1);
        }
      };
      utt.onerror = () => {
        stopBrowserSpeech();
        setIsPlaying(false);
      };

      window.speechSynthesis.speak(utt);
    },
    [autoAdvance, currentPage, customSnippet, onClearCustomSnippet, onPageChange, speed, stopBrowserSpeech, totalPages]
  );

  // Handle explicit Play button click from outer Reader bar
  useEffect(() => {
    if (playTrigger <= 0 || customSnippet) return;
    shouldPlayNextRef.current = true;
    const expectedKey = `${bookId}:${currentPage}:${voice}`;
    if (
      loadedKeyRef.current === expectedKey &&
      audioUrl &&
      audioRef.current &&
      audioRef.current.readyState >= 2
    ) {
      shouldPlayNextRef.current = false;
      audioRef.current.playbackRate = speed;
      audioRef.current.play().then(
        () => setIsPlaying(true),
        () => undefined
      );
    }
  }, [playTrigger]);

  // Load page script & audio metadata whenever bookId / page / voice changes (unless playing a custom snippet)
  useEffect(() => {
    if (customSnippet) return;
    let cancelled = false;
    loadedKeyRef.current = "";
    stopBrowserSpeech();
    setLoading(true);
    setErrorMsg(null);
    setCurrentTime(0);

    const loadPageScript = async () => {
      if (!shouldPlayNextRef.current) {
        setIsPlaying(false);
      }
      try {
        const res = await apiFetch<any>(
          `/books/${bookId}/pages/${currentPage}/audio-script?voice=${voice}`
        );
        if (cancelled) return;
        const tok = getAuthToken();
        const urlWithTok = res.audio_url
          ? `${res.audio_url}${res.audio_url.includes("?") ? "&" : "?"}access_token=${encodeURIComponent(tok || "")}`
          : null;
        loadedKeyRef.current = `${bookId}:${currentPage}:${voice}`;
        setChunks(res.chunks || []);
        setNormalizedText(res.normalized_text || "");
        setDurationSec(res.duration_sec || 0);
        setActiveTitle(
          `Trang PDF ${currentPage}${printedPageNumber ? ` (Tr. in ${printedPageNumber})` : ""}`
        );
        setAudioUrl(urlWithTok);
        setEngineMode("neural_mp3");
        setLoading(false);
      } catch (err: any) {
        if (!cancelled) {
          setLoading(false);
          setErrorMsg(err?.message || "Không tải được kịch bản đọc âm thanh.");
        }
      }
    };
    loadPageScript();

    return () => {
      cancelled = true;
    };
  }, [bookId, currentPage, printedPageNumber, voice, customSnippet, stopBrowserSpeech]);

  // Handle highlighted snippet synthesis & playback ("Đọc đoạn này")
  useEffect(() => {
    if (!customSnippet) return;
    let cancelled = false;
    stopBrowserSpeech();
    if (audioRef.current) {
      audioRef.current.pause();
    }
    setLoading(true);
    setErrorMsg(null);
    setCurrentTime(0);

    const runSnippet = async () => {
      try {
        const res = await apiFetch<any>(`/books/${bookId}/audio/synthesize-snippet`, {
          method: "POST",
          body: JSON.stringify({ text: customSnippet.text, voice }),
        });
        if (cancelled) return;
        setChunks(res.chunks || []);
        setNormalizedText(res.normalized_text || customSnippet.text);
        setDurationSec(res.duration_sec || 0);
        setActiveTitle(
          `Đoạn trích${customSnippet.pageNum ? ` (Trang ${customSnippet.pageNum})` : ""}`
        );
        setLoading(false);

        if (res.audio_url) {
          const tok = getAuthToken();
          const urlWithTok = `${res.audio_url}${res.audio_url.includes("?") ? "&" : "?"}access_token=${encodeURIComponent(tok || "")}`;
          shouldPlayNextRef.current = true;
          setAudioUrl(urlWithTok);
          setEngineMode("neural_mp3");
        } else {
          startBrowserFallback(res.normalized_text || customSnippet.text, res.duration_sec || 0);
        }
      } catch {
        if (!cancelled) {
          setLoading(false);
          startBrowserFallback(customSnippet.text, customSnippet.text.length / 13.5);
        }
      }
    };
    runSnippet();
    return () => {
      cancelled = true;
    };
  }, [customSnippet, bookId, voice, stopBrowserSpeech, startBrowserFallback]);

  // Cleanup on unmount
  useEffect(() => {
    return () => {
      stopBrowserSpeech();
      if (audioRef.current) {
        audioRef.current.pause();
      }
    };
  }, [stopBrowserSpeech]);

  const activeChunkIdx = useMemo(() => {
    if (!chunks.length) return -1;
    const found = chunks.findIndex((c) => currentTime >= c.start_sec && currentTime <= c.end_sec + 0.2);
    if (found >= 0) return found;
    // Closest previous chunk
    for (let i = chunks.length - 1; i >= 0; i--) {
      if (currentTime >= chunks[i].start_sec) return i;
    }
    return 0;
  }, [chunks, currentTime]);

  useEffect(() => {
    if (showTranscript && activeTranscriptItemRef.current) {
      activeTranscriptItemRef.current.scrollIntoView({ block: "nearest", behavior: "smooth" });
    }
  }, [activeChunkIdx, showTranscript]);

  const togglePlayPause = () => {
    if (engineMode === "browser_speech") {
      if (isPlaying) {
        stopBrowserSpeech();
        setIsPlaying(false);
      } else {
        startBrowserFallback(normalizedText, durationSec);
      }
      return;
    }

    const el = audioRef.current;
    if (!el || !audioUrl) return;
    if (isPlaying) {
      el.pause();
      setIsPlaying(false);
    } else {
      el.playbackRate = speed;
      el.play().then(
        () => setIsPlaying(true),
        () => startBrowserFallback(normalizedText, durationSec)
      );
    }
  };

  const stopPlayback = () => {
    shouldPlayNextRef.current = false;
    stopBrowserSpeech();
    if (audioRef.current) {
      audioRef.current.pause();
      audioRef.current.currentTime = 0;
    }
    setCurrentTime(0);
    setIsPlaying(false);
    if (customSnippet) {
      onClearCustomSnippet?.();
    }
  };

  const seekBy = (deltaSec: number) => {
    const el = audioRef.current;
    if (!el || engineMode !== "neural_mp3") return;
    const next = Math.max(0, Math.min(el.duration || durationSec || 0, el.currentTime + deltaSec));
    el.currentTime = next;
    setCurrentTime(next);
  };

  const seekToChunk = (sec: number) => {
    const el = audioRef.current;
    if (!el || engineMode !== "neural_mp3") return;
    el.currentTime = Math.max(0, sec);
    setCurrentTime(sec);
    if (!isPlaying) {
      el.playbackRate = speed;
      el.play().then(
        () => setIsPlaying(true),
        () => undefined
      );
    }
  };

  const handleVoiceChange = (nextVoice: "female" | "male") => {
    shouldPlayNextRef.current = isPlaying;
    setVoice(nextVoice);
  };

  return (
    <div
      data-testid="book-audio-player"
      className="relative z-30 border-t border-sky-200 bg-white/95 backdrop-blur shadow-[0_-8px_24px_rgba(15,23,42,0.1)]"
    >
      {/* Hidden native audio element */}
      <audio
        ref={audioRef}
        src={audioUrl || undefined}
        preload="auto"
        onLoadedMetadata={() => {
          if (audioRef.current && Number.isFinite(audioRef.current.duration) && audioRef.current.duration > 0) {
            setDurationSec(audioRef.current.duration);
          }
        }}
        onCanPlay={() => {
          if (shouldPlayNextRef.current && audioRef.current) {
            shouldPlayNextRef.current = false;
            audioRef.current.playbackRate = speed;
            audioRef.current.play().then(
              () => setIsPlaying(true),
              () => setIsPlaying(false)
            );
          }
        }}
        onTimeUpdate={() => {
          if (audioRef.current) {
            setCurrentTime(audioRef.current.currentTime);
          }
        }}
        onEnded={() => {
          setIsPlaying(false);
          if (customSnippet) {
            onClearCustomSnippet?.();
          } else if (autoAdvance && currentPage < totalPages) {
            shouldPlayNextRef.current = true;
            setTimeout(() => onPageChange(currentPage + 1), 450);
          }
        }}
        onError={() => {
          if (isPlaying || shouldPlayNextRef.current) {
            shouldPlayNextRef.current = false;
            if (normalizedText) {
              startBrowserFallback(normalizedText, durationSec);
            }
          }
        }}
      />

      {/* Expandable Synchronized Transcript Drawer */}
      {showTranscript && (
        <div className="max-h-44 overflow-y-auto border-b border-slate-200 bg-slate-50/90 px-4 py-2.5 text-xs space-y-1.5">
          <div className="flex items-center justify-between text-[11px] font-bold text-slate-600 mb-1">
            <span>
              Nội dung đang đọc ({engineMode === "neural_mp3" ? "Giọng đọc AI tiếng Việt" : "Giọng đọc trình duyệt"})
              {chunks.length > 0 ? " • Kích câu để tua nhanh" : ""}
            </span>
            {audioUrl && (
              <a
                href={`${audioUrl}&download=1`}
                className="inline-flex items-center gap-1 text-sky-700 hover:underline"
              >
                <Download className="h-3 w-3" /> Tải MP3 trang này
              </a>
            )}
          </div>
          {chunks.length > 0 ? (
            <div className="flex flex-wrap gap-1.5 leading-relaxed">
              {chunks.map((c, idx) => {
                const isActive = idx === activeChunkIdx;
                return (
                  <button
                    key={c.index}
                    ref={isActive ? activeTranscriptItemRef : undefined}
                    type="button"
                    onClick={() => seekToChunk(c.start_sec)}
                    className={`text-left rounded px-1.5 py-0.5 transition ${
                      isActive
                        ? "bg-sky-600 text-white font-semibold shadow-sm"
                        : "text-slate-700 hover:bg-sky-100"
                    }`}
                  >
                    {c.text}
                  </button>
                );
              })}
            </div>
          ) : (
            <p className="text-slate-600 leading-relaxed">{normalizedText}</p>
          )}
        </div>
      )}

      {/* Compact Control Dock */}
      <div className="flex flex-wrap items-center justify-between gap-2 px-3 py-2 text-xs">
        {/* Left: Status & Page Info */}
        <div className="flex items-center gap-2 min-w-[175px]">
          <span
            className={`inline-flex h-8 w-8 items-center justify-center rounded-lg ${
              isPlaying
                ? "bg-emerald-600 text-white animate-pulse"
                : "bg-[#0B4F8A]/10 text-[#0B4F8A]"
            }`}
          >
            <Volume2 className="h-4 w-4" />
          </span>
          <div className="leading-tight">
            <div className="font-extrabold text-slate-900 flex items-center gap-1.5">
              <span>{activeTitle || `Trang PDF ${currentPage}`}</span>
              {customSnippet && (
                <button
                  type="button"
                  onClick={() => {
                    stopPlayback();
                    onClearCustomSnippet?.();
                  }}
                  className="rounded bg-amber-100 px-1.5 py-0.5 text-[10px] font-bold text-amber-800 hover:bg-amber-200"
                >
                  Đọc cả trang ↺
                </button>
              )}
            </div>
            <div className="text-[11px] text-slate-500">
              {loading
                ? "Đang chuẩn bị giọng đọc tiếng Việt..."
                : errorMsg
                ? errorMsg
                : engineMode === "browser_speech"
                ? "Giọng đọc ngoại tuyến trình duyệt"
                : isPlaying
                ? "Đang phát âm thanh đọc sách"
                : "Sẵn sàng phát âm thanh"}
            </div>
          </div>
        </div>

        {/* Center: Transport + Scrub Bar */}
        <div className="flex flex-1 flex-wrap items-center justify-center gap-1.5 max-w-xl">
          <button
            type="button"
            title="Tua lùi 10 giây"
            onClick={() => seekBy(-10)}
            disabled={engineMode !== "neural_mp3"}
            className="rounded-lg border border-slate-200 p-1.5 text-slate-600 hover:bg-slate-100 disabled:opacity-40"
          >
            <RotateCcw className="h-3.5 w-3.5" />
          </button>

          <button
            type="button"
            aria-label={isPlaying ? "Tạm dừng đọc sách" : "Phát âm thanh đọc sách"}
            onClick={togglePlayPause}
            disabled={loading}
            className={`inline-flex items-center gap-1.5 rounded-xl px-3.5 py-1.5 font-extrabold text-white shadow transition ${
              isPlaying ? "bg-amber-600 hover:bg-amber-700" : "bg-[#0B4F8A] hover:bg-sky-800"
            } disabled:opacity-50`}
          >
            {isPlaying ? <Pause className="h-3.5 w-3.5" /> : <Play className="h-3.5 w-3.5" />}
            <span>{isPlaying ? "Tạm dừng" : "Đọc trang"}</span>
          </button>

          <button
            type="button"
            title="Dừng hẳn"
            aria-label="Dừng đọc sách"
            onClick={stopPlayback}
            className="rounded-lg border border-slate-200 p-1.5 text-slate-600 hover:bg-rose-50 hover:text-rose-700"
          >
            <Square className="h-3.5 w-3.5" />
          </button>

          <button
            type="button"
            title="Tua tới 10 giây"
            onClick={() => seekBy(10)}
            disabled={engineMode !== "neural_mp3"}
            className="rounded-lg border border-slate-200 p-1.5 text-slate-600 hover:bg-slate-100 disabled:opacity-40"
          >
            <RotateCw className="h-3.5 w-3.5" />
          </button>

          <div className="flex items-center gap-1.5 flex-1 min-w-[140px] px-1">
            <span className="font-mono text-[10px] text-slate-500 w-8 text-right">
              {formatAudioTime(currentTime)}
            </span>
            <input
              type="range"
              aria-label="Tiến độ đọc âm thanh"
              min={0}
              max={Math.max(1, durationSec)}
              step={0.5}
              value={Math.min(currentTime, Math.max(1, durationSec))}
              disabled={engineMode !== "neural_mp3"}
              onChange={(e) => seekToChunk(parseFloat(e.target.value))}
              className="flex-1 h-1.5 accent-[#0B4F8A] cursor-pointer"
            />
            <span className="font-mono text-[10px] text-slate-500 w-8">
              {formatAudioTime(durationSec)}
            </span>
          </div>
        </div>

        {/* Right: Voice, Speed, Auto-advance, Transcript & Close */}
        <div className="flex flex-wrap items-center gap-1.5">
          <select
            aria-label="Chọn giọng đọc"
            value={voice}
            onChange={(e) => handleVoiceChange(e.target.value as "female" | "male")}
            className="rounded-lg border border-slate-200 bg-slate-50 px-2 py-1 text-[11px] font-semibold text-slate-700"
          >
            <option value="female">Giọng nữ (Hoài My)</option>
            <option value="male">Giọng nam (Nam Minh)</option>
          </select>

          <select
            aria-label="Tốc độ đọc"
            value={speed}
            onChange={(e) => setSpeed(parseFloat(e.target.value))}
            className="rounded-lg border border-slate-200 bg-slate-50 px-1.5 py-1 text-[11px] font-bold text-slate-700"
          >
            <option value={0.85}>0.85x</option>
            <option value={1.0}>1.0x</option>
            <option value={1.25}>1.25x</option>
            <option value={1.5}>1.5x</option>
          </select>

          <button
            type="button"
            onClick={() => setAutoAdvance(!autoAdvance)}
            title="Tự động lật sang trang tiếp theo khi đọc xong trang hiện tại"
            className={`inline-flex items-center gap-1 rounded-lg border px-2 py-1 text-[11px] font-semibold transition ${
              autoAdvance
                ? "border-emerald-300 bg-emerald-50 text-emerald-800"
                : "border-slate-200 text-slate-500"
            }`}
          >
            <SkipForward className="h-3 w-3" />
            <span className="hidden sm:inline">Tự chuyển trang</span>
          </button>

          <button
            type="button"
            onClick={() => setShowTranscript(!showTranscript)}
            className={`inline-flex items-center gap-1 rounded-lg border px-2 py-1 text-[11px] font-semibold transition ${
              showTranscript
                ? "border-sky-300 bg-sky-50 text-sky-800"
                : "border-slate-200 text-slate-600 hover:bg-slate-50"
            }`}
          >
            <FileAudio className="h-3 w-3" />
            <span>Lời đọc</span>
            {showTranscript ? <ChevronDown className="h-3 w-3" /> : <ChevronUp className="h-3 w-3" />}
          </button>

          <button
            type="button"
            aria-label="Đóng trình đọc âm thanh"
            onClick={() => {
              stopPlayback();
              onClose();
            }}
            className="rounded-lg p-1 text-slate-400 hover:bg-slate-100 hover:text-slate-700"
          >
            <X className="h-4 w-4" />
          </button>
        </div>
      </div>
    </div>
  );
};
