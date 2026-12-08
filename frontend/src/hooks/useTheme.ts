import { useCallback, useState } from "react";
import { safeStorage } from "@/lib/storage";

type Theme = "light" | "dark";

const STORAGE_KEY = "cc:theme:v1";

const currentTheme = (): Theme => (document.documentElement.dataset.theme === "dark" ? "dark" : "light");

export function useTheme() {
  const [theme, setTheme] = useState<Theme>(currentTheme);

  const toggle = useCallback(() => {
    const next: Theme = currentTheme() === "dark" ? "light" : "dark";
    document.documentElement.dataset.theme = next;
    safeStorage.set(localStorage, STORAGE_KEY, next);
    setTheme(next);
  }, []);

  return { theme, toggle };
}
