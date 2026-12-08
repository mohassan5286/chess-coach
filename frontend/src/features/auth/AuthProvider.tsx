import { createContext, useContext, useEffect, type ReactNode } from "react";
import { useQuery, useQueryClient } from "@tanstack/react-query";
import { api } from "@/api/client";
import { UNAUTHORIZED_EVENT } from "@/api/http";
import { profileQueryOptions, queryKeys } from "@/api/queries";
import type { Profile } from "@/api/types";

interface AuthState {
  user: Profile | null;
  loading: boolean;
  refresh: () => Promise<unknown>;
  logout: () => Promise<void>;
}

const AuthContext = createContext<AuthState | null>(null);

export function useAuth(): AuthState {
  const context = useContext(AuthContext);
  if (!context) throw new Error("useAuth must be used inside AuthProvider");
  return context;
}

export function AuthProvider({ children }: { children: ReactNode }) {
  const queryClient = useQueryClient();
  const profile = useQuery(profileQueryOptions());

  useEffect(() => {
    const signOut = () => queryClient.setQueryData(queryKeys.me, null);
    window.addEventListener(UNAUTHORIZED_EVENT, signOut);
    return () => window.removeEventListener(UNAUTHORIZED_EVENT, signOut);
  }, [queryClient]);

  const logout = async () => {
    await api.logout().catch(() => undefined);
    queryClient.setQueryData(queryKeys.me, null);
    queryClient.removeQueries({ predicate: (query) => query.queryKey[0] !== queryKeys.me[0] });
  };

  return (
    <AuthContext.Provider
      value={{ user: profile.data ?? null, loading: profile.isLoading, refresh: profile.refetch, logout }}
    >
      {children}
    </AuthContext.Provider>
  );
}
