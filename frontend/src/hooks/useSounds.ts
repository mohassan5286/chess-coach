import { useCallback, useEffect, useRef } from "react";

type SoundKind = "move" | "capture" | "checkmate";
type Synth = (ctx: AudioContext, time: number) => void;

const MASTER_VOLUME = 0.5;

const SOUND_FILES: Partial<Record<SoundKind, string>> = {
  move: "/sounds/move.mp3",
  capture: "/sounds/capture.mp3",
};

export const soundFor = (san: string): SoundKind =>
  san.includes("#") ? "checkmate" : san.includes("x") ? "capture" : "move";

function tone(
  ctx: AudioContext,
  time: number,
  freq: number,
  endFreq: number,
  duration: number,
  type: OscillatorType,
  volume: number,
) {
  const oscillator = ctx.createOscillator();
  const gain = ctx.createGain();
  oscillator.type = type;
  oscillator.frequency.setValueAtTime(freq, time);
  oscillator.frequency.exponentialRampToValueAtTime(endFreq, time + duration);
  gain.gain.setValueAtTime(volume * MASTER_VOLUME, time);
  gain.gain.exponentialRampToValueAtTime(0.0001, time + duration);
  oscillator.connect(gain).connect(ctx.destination);
  oscillator.start(time);
  oscillator.stop(time + duration);
}

function click(ctx: AudioContext, time: number, duration: number, volume: number, cutoff: number) {
  const length = Math.floor(ctx.sampleRate * duration);
  const buffer = ctx.createBuffer(1, length, ctx.sampleRate);
  const data = buffer.getChannelData(0);
  for (let i = 0; i < length; i++) data[i] = (Math.random() * 2 - 1) * (1 - i / length) ** 2;

  const source = ctx.createBufferSource();
  source.buffer = buffer;
  const filter = ctx.createBiquadFilter();
  filter.type = "bandpass";
  filter.frequency.value = cutoff;
  filter.Q.value = 1.2;
  const gain = ctx.createGain();
  gain.gain.value = volume * MASTER_VOLUME;
  source.connect(filter).connect(gain).connect(ctx.destination);
  source.start(time);
}

const SYNTHS: Record<SoundKind, Synth> = {
  move(ctx, time) {
    click(ctx, time, 0.025, 0.6, 2600);
    tone(ctx, time, 700, 450, 0.045, "sine", 0.15);
  },
  capture(ctx, time) {
    click(ctx, time, 0.035, 0.9, 3200);
    tone(ctx, time, 520, 320, 0.06, "sine", 0.2);
    click(ctx, time + 0.03, 0.02, 0.5, 2200);
  },
  checkmate(ctx, time) {
    click(ctx, time, 0.03, 0.6, 2600);
    [523, 659, 784].forEach((freq, i) => tone(ctx, time + 0.12 + i * 0.12, freq, freq, 0.8, "sine", 0.1));
  },
};

export function useSounds() {
  const contextRef = useRef<AudioContext | null>(null);
  const audioRef = useRef<Partial<Record<SoundKind, HTMLAudioElement>>>({});

  useEffect(() => {
    const elements: Partial<Record<SoundKind, HTMLAudioElement>> = {};
    for (const [kind, src] of Object.entries(SOUND_FILES) as [SoundKind, string][]) {
      const element = new Audio(src);
      element.preload = "auto";
      elements[kind] = element;
    }
    audioRef.current = elements;
    return () => {
      void contextRef.current?.close();
      contextRef.current = null;
      audioRef.current = {};
    };
  }, []);

  const synthesize = useCallback((kind: SoundKind) => {
    try {
      if (!contextRef.current) {
        const Ctor =
          window.AudioContext ??
          (window as unknown as { webkitAudioContext?: typeof AudioContext }).webkitAudioContext;
        if (!Ctor) return;
        contextRef.current = new Ctor();
      }
      const ctx = contextRef.current;
      if (ctx.state === "suspended") void ctx.resume();
      SYNTHS[kind](ctx, ctx.currentTime);
    } catch {
      return;
    }
  }, []);

  return useCallback(
    (san: string) => {
      const kind = soundFor(san);
      const element = audioRef.current[kind];
      if (element && !element.error && element.readyState > 0) {
        element.currentTime = 0;
        element.play().catch(() => synthesize(kind));
        return;
      }
      synthesize(kind);
    },
    [synthesize],
  );
}
