import { browserTimeZone, post, request } from "./http";
import type * as T from "./types";

export const api = {
  signup: (username: string, password: string) => post("/auth/signup", { username, password }),
  login: (username: string, password: string) => post("/auth/login", { username, password }),
  logout: () => post("/auth/logout"),

  profile: () => request<{ profile: T.Profile }>("/profile").then((r) => r.profile),

  history: () => request<{ total: number; games: T.GameHistoryItem[] }>("/game_review/history"),

  review: (pgn: string, userColor: T.Color) =>
    post<{ status: string; review: T.GameReview }>("/game_review/review", { pgn, user_color: userColor }),

  coach: (question: string) => post<{ answer: string }>("/coach", { question, tz: browserTimeZone() }),

  progress: (query: T.ProgressQuery) => {
    const params = new URLSearchParams({ tz: browserTimeZone() });
    Object.entries(query).forEach(([key, value]) => {
      if (value != null && value !== "") params.set(key, String(value));
    });
    return request<{ progress: T.Progress }>(`/progress?${params}`).then((r) => r.progress);
  },

  nextMistakePuzzle: () => post<T.Puzzle | T.Unavailable>("/puzzle/next"),
  answerMistakePuzzle: (id: string, moves: string[]) =>
    post<T.AnswerResult>("/puzzle/answer", { puzzle_id: id, moves }),

  nextPractice: (focus: T.PracticeFocus, phase?: T.Phase) =>
    post<T.Puzzle | T.Unavailable>("/practice/next", { focus, phase: phase ?? null }),
  answerPractice: (id: string, moves: string[]) =>
    post<T.AnswerResult>("/practice/answer", { puzzle_id: id, moves }),
};

export const isUnavailable = (response: { status: string }): response is T.Unavailable =>
  response.status.endsWith("_not_available");
