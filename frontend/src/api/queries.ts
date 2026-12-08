import { queryOptions, useQuery } from "@tanstack/react-query";
import { api } from "./client";
import type { ProgressQuery } from "./types";

export const queryKeys = {
  me: ["me"] as const,
  history: ["history"] as const,
  progress: (query: ProgressQuery) => ["progress", query.metric, query.period, query.color] as const,
};

export const profileQueryOptions = () =>
  queryOptions({ queryKey: queryKeys.me, queryFn: api.profile, retry: false });

export const historyQueryOptions = () => queryOptions({ queryKey: queryKeys.history, queryFn: api.history });

export const useHistory = () => useQuery(historyQueryOptions());

export const useProgress = (query: ProgressQuery) =>
  useQuery({
    queryKey: queryKeys.progress(query),
    queryFn: () => api.progress(query),
    retry: false,
  });
