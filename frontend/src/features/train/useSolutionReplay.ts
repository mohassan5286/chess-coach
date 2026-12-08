import { useEffect, useMemo, useState } from "react";
import { buildLine } from "@/lib/moves";
import { REPLAY_INTERVAL_MS } from "./trainerConfig";

export function useSolutionReplay(
  startFen: string,
  line: string[],
  enabled: boolean,
  playSound: (san: string) => void,
) {
  const [step, setStep] = useState<number | null>(null);
  const [playing, setPlaying] = useState(false);

  const steps = useMemo(() => (enabled ? buildLine(startFen, line) : []), [enabled, startFen, line]);

  useEffect(() => {
    if (!playing) return;
    if (step === null || step >= steps.length) {
      setPlaying(false);
      return;
    }
    const timer = setTimeout(() => setStep(step + 1), REPLAY_INTERVAL_MS);
    return () => clearTimeout(timer);
  }, [playing, step, steps.length]);

  useEffect(() => {
    if (step !== null && step > 0 && steps[step - 1]) playSound(steps[step - 1].san);
  }, [step]);

  const play = () => {
    if (step === null || step >= steps.length) setStep(0);
    setPlaying(true);
  };

  const pause = () => setPlaying(false);

  const goTo = (target: number) => {
    setPlaying(false);
    setStep(Math.max(0, Math.min(steps.length, target)));
  };

  return { steps, step, playing, play, pause, goTo };
}
