export const routeChunks = {
  dashboard: () => import("@/features/dashboard/DashboardPage"),
  history: () => import("@/features/history/HistoryPage"),
  review: () => import("@/features/review/ReviewPage"),
  newReview: () => import("@/features/review/NewReviewPage"),
  train: () => import("@/features/train/TrainPage"),
  coach: () => import("@/features/coach/CoachPage"),
  profile: () => import("@/features/profile/ProfilePage"),
};

export type RouteChunk = keyof typeof routeChunks;

export const preloadChunk = (chunk: RouteChunk) => void routeChunks[chunk]();
