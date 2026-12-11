export const paths = {
  dashboard: "/",
  history: "/history",
  analyze: "/analyze",
  review: (index: number | string) => `/review/${index}`,
  reviewPattern: "/review/:index",
  train: "/train",
  trainPhase: (phase: string) => `/train?mode=practice&phase=${phase}`,
  coach: "/coach",
  profile: "/profile",
} as const;
