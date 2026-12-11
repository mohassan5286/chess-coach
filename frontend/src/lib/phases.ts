export interface PhaseScore {
  phase: string;
  value: number;
}

const PHASE_ORDER = ["opening", "middlegame", "endgame"];

const phaseRank = (phase: string) => {
  const index = PHASE_ORDER.indexOf(phase);
  return index < 0 ? PHASE_ORDER.length : index;
};

export function phaseScores(source: Record<string, number | null> | undefined): PhaseScore[] {
  const scores: PhaseScore[] = [];
  for (const phase in source) {
    const value = source[phase];
    if (typeof value === "number") scores.push({ phase, value });
  }
  return scores.sort((a, b) => phaseRank(a.phase) - phaseRank(b.phase));
}

export function lowestPhase(scores: PhaseScore[], minimumCount = 2): PhaseScore | null {
  if (scores.length < minimumCount) return null;
  return scores.reduce((lowest, score) => (score.value < lowest.value ? score : lowest));
}
