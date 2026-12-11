import React, { useRef, useState } from "react";
import { Link } from "react-router-dom";
import { BookOpen, Boxes, CheckCircle2, Clock, Film, ShieldAlert } from "lucide-react";
import type { BookSummary, ResourceItem, SimulationItem, SimulationStep } from "../../types";
import { Book3DCoverCard } from "../Book3DCoverCard";
import { withMediaToken } from "../../lib/api";
import { Card, Progress } from "./Primitives";

export const BookCard: React.FC<{ book: BookSummary; viewMode?: "shelf" | "list" }> = ({
  book,
  viewMode = "shelf",
}) => <Book3DCoverCard book={book} viewMode={viewMode} />;

export const ResourceCard: React.FC<{
  resource: ResourceItem;
  onClick?: () => void;
}> = ({ resource, onClick }) => (
  <Card className="p-3.5 hover:border-sky-300 transition cursor-pointer">
    <div onClick={onClick} className="space-y-1.5">
      <div className="flex items-center justify-between gap-2">
        <span className="rounded-full bg-sky-50 px-2 py-0.5 text-[10px] font-bold text-[var(--tlu-primary)] uppercase">
          {resource.resource_type}
        </span>
        {resource.is_ai_generated && (
          <span className="rounded-full bg-amber-50 px-2 py-0.5 text-[10px] font-semibold text-amber-800">
            {resource.ai_label || "Học liệu AI"}
          </span>
        )}
      </div>
      <div className="text-xs font-bold text-[var(--tlu-text)] line-clamp-2">{resource.title}</div>
      {resource.description && (
        <p className="text-[11px] text-[var(--tlu-text-muted)] line-clamp-2">{resource.description}</p>
      )}
      {resource.source_citation && (
        <div className="text-[10px] font-medium text-slate-400">Nguồn: {resource.source_citation}</div>
      )}
    </div>
  </Card>
);

export const SimulationCard: React.FC<{
  simulation: SimulationItem;
  active?: boolean;
  onSelect: () => void;
}> = ({ simulation, active, onSelect }) => (
  <button
    type="button"
    onClick={onSelect}
    className={`w-full text-left rounded-2xl border overflow-hidden transition ${
      active
        ? "border-[var(--tlu-primary)] ring-2 ring-sky-200 bg-sky-50/40"
        : "border-[var(--tlu-border)] bg-[var(--tlu-surface)] hover:border-sky-300 hover:shadow-sm"
    }`}
  >
    <div className="relative h-32 w-full bg-slate-900 overflow-hidden">
      {simulation.thumbnail_url ? (
        <img
          src={simulation.thumbnail_url}
          alt={simulation.title}
          loading="lazy"
          className="h-full w-full object-cover"
        />
      ) : (
        <div className="flex h-full items-center justify-center text-slate-400">
          <Boxes className="h-7 w-7" />
        </div>
      )}
      <div className="absolute top-2 left-2 flex gap-1">
        {simulation.chapter_number && (
          <span className="rounded-md bg-slate-900/75 px-2 py-0.5 text-[10px] font-bold text-white">
            Chương {simulation.chapter_number}
          </span>
        )}
        {simulation.glb_url && (
          <span className="rounded-md bg-[#0B4F8A]/90 px-2 py-0.5 text-[10px] font-bold text-white">3D</span>
        )}
      </div>
      {simulation.expert_verified === false && (
        <span className="absolute bottom-2 left-2 rounded bg-amber-900/80 px-1.5 py-0.5 text-[9px] font-semibold text-amber-100">
          Chờ thẩm định chuyên môn
        </span>
      )}
    </div>
    <div className="p-3 space-y-1.5">
      <div className="text-xs font-extrabold text-[var(--tlu-text)] line-clamp-2">{simulation.title}</div>
      {simulation.description && (
        <p className="text-[11px] text-[var(--tlu-text-muted)] line-clamp-2">{simulation.description}</p>
      )}
      <div className="flex items-center justify-between pt-1 text-[10px] text-[var(--tlu-text-muted)]">
        <span className="inline-flex items-center gap-1">
          <BookOpen className="h-3 w-3" />
          {simulation.source_ref || "Giáo trình gốc"}
        </span>
        <span className="inline-flex items-center gap-1 font-semibold text-[var(--tlu-primary)]">
          <Film className="h-3 w-3" />
          {simulation.steps?.length || 0} bước
        </span>
      </div>
    </div>
  </button>
);

export const LearningTimeline: React.FC<{
  steps: SimulationStep[];
  currentIndex: number;
  onSelectStep: (idx: number) => void;
}> = ({ steps, currentIndex, onSelectStep }) => (
  <div className="space-y-2">
    <Progress value={currentIndex + 1} max={Math.max(1, steps.length)} label="Tiến trình các bước thi công" />
    <div className="flex flex-wrap gap-1.5">
      {steps.map((st, idx) => {
        const isCur = idx === currentIndex;
        const done = idx < currentIndex;
        return (
          <button
            key={st.step_index}
            type="button"
            onClick={() => onSelectStep(idx)}
            className={`inline-flex items-center gap-1 rounded-xl border px-2.5 py-1.5 text-[11px] font-semibold transition ${
              isCur
                ? "border-[var(--tlu-primary)] bg-[var(--tlu-primary)] text-white"
                : done
                ? "border-emerald-200 bg-emerald-50 text-emerald-800"
                : "border-[var(--tlu-border)] bg-[var(--tlu-surface)] text-[var(--tlu-text-muted)] hover:bg-[var(--tlu-surface-muted)]"
            }`}
          >
            {done ? <CheckCircle2 className="h-3 w-3" /> : <Clock className="h-3 w-3" />}
            <span>
              {st.step_index}. {st.title}
            </span>
          </button>
        );
      })}
    </div>
  </div>
);

export const MediaPlayer: React.FC<{
  src: string;
  vttUrl?: string;
  title?: string;
  loop?: boolean;
  poster?: string;
}> = ({ src, vttUrl, title, loop = false, poster }) => {
  const ref = useRef<HTMLVideoElement | null>(null);
  const [speed, setSpeed] = useState(1);
  const setRate = (r: number) => {
    setSpeed(r);
    if (ref.current) ref.current.playbackRate = r;
  };
  return (
    <div className="space-y-2">
      {title && (
        <div className="flex items-center justify-between text-xs font-bold text-[var(--tlu-text)]">
          <span>{title}</span>
          <div className="flex items-center gap-1">
            {[0.75, 1, 1.25, 1.5].map((r) => (
              <button
                key={r}
                type="button"
                onClick={() => setRate(r)}
                className={`rounded px-1.5 py-0.5 text-[10px] font-bold ${
                  speed === r ? "bg-[var(--tlu-primary)] text-white" : "bg-slate-100 text-slate-600"
                }`}
              >
                {r}x
              </button>
            ))}
          </div>
        </div>
      )}
      <video
        ref={ref}
        src={withMediaToken(src)}
        poster={poster ? withMediaToken(poster) : undefined}
        loop={loop}
        controls
        playsInline
        className="w-full rounded-xl bg-black max-h-[360px]"
      >
        {vttUrl && <track kind="captions" src={withMediaToken(vttUrl)} srcLang="vi" label="Tiếng Việt" default />}
      </video>
    </div>
  );
};
