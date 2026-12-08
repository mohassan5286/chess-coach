import Button from "@/components/ui/Button";
import type { Step } from "@/lib/moves";

interface Props {
  steps: Step[];
  step: number | null;
  playing: boolean;
  onPlay: () => void;
  onPause: () => void;
  onGoTo: (step: number) => void;
}

export default function ReplayControls({ steps, step, playing, onPlay, onPause, onGoTo }: Props) {
  const atStart = step === null || step === 0;
  const playLabel = playing ? "Pause" : "Play";

  return (
    <div className="replay" role="group" aria-label="Replay solution">
      <Button
        variant="quiet"
        icon="restart"
        aria-label="Restart"
        title="Restart"
        onClick={() => onGoTo(0)}
        disabled={atStart}
      />
      <Button
        variant="quiet"
        icon="prev"
        aria-label="Previous move"
        title="Previous move"
        onClick={() => onGoTo((step ?? 0) - 1)}
        disabled={atStart}
      />
      <Button
        icon={playing ? "pause" : "play"}
        aria-label={playLabel}
        title={playLabel}
        onClick={playing ? onPause : onPlay}
      />
      <Button
        variant="quiet"
        icon="next"
        aria-label="Next move"
        title="Next move"
        onClick={() => onGoTo((step ?? -1) + 1)}
        disabled={step !== null && step >= steps.length}
      />
      {step !== null ? (
        <span className="replay-pos muted">
          {step}/{steps.length}
          {step > 0 ? ` · ${steps[step - 1].san}` : ""}
        </span>
      ) : null}
    </div>
  );
}
