import type { IconName } from "@/components/ui/Icon";
import { paths } from "@/lib/paths";
import type { RouteChunk } from "../routeChunks";

export interface NavItem {
  to: string;
  label: string;
  icon: IconName;
  chunk: RouteChunk;
}

export const NAV_ITEMS: NavItem[] = [
  { to: paths.dashboard, label: "Dashboard", icon: "dashboard", chunk: "dashboard" },
  { to: paths.history, label: "History", icon: "history", chunk: "history" },
  { to: paths.analyze, label: "Game Review", icon: "review", chunk: "newReview" },
  { to: paths.train, label: "Train", icon: "train", chunk: "train" },
  { to: paths.coach, label: "Coach", icon: "coach", chunk: "coach" },
];
