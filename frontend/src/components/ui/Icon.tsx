const PATHS = {
  dashboard: "M4 13h6V4H4v9Zm0 7h6v-5H4v5Zm10 0h6v-9h-6v9Zm0-16v5h6V4h-6Z",
  history: "M4 6h16M4 12h16M4 18h10",
  train:
    "M12 3a9 9 0 1 0 0 18 9 9 0 0 0 0-18ZM12 7a5 5 0 1 0 0 10 5 5 0 0 0 0-10ZM12 11a1 1 0 1 0 0 2 1 1 0 0 0 0-2Z",
  coach: "M4 5h16v11h-8.5L7 20v-4H4V5ZM8 9.5h8M8 12.5h5",
  review: "M10.5 4a6.5 6.5 0 1 0 0 13 6.5 6.5 0 0 0 0-13ZM15.5 15.5 20 20M7.5 12.5l2-2.2 1.6 1.2 2.4-3",
  sun: "M12 8a4 4 0 1 0 0 8 4 4 0 0 0 0-8Zm0-5v2m0 14v2M3 12h2m14 0h2M5.6 5.6 7 7m10 10 1.4 1.4M5.6 18.4 7 17m10-10 1.4-1.4",
  moon: "M20 14.5A8 8 0 0 1 9.5 4 8 8 0 1 0 20 14.5Z",
  logout: "M10 4H5v16h5m4-4 4-4-4-4m4 4H9",
  first: "M6 5v14M18 6l-8 6 8 6V6Z",
  prev: "m15 6-6 6 6 6",
  next: "m9 6 6 6-6 6",
  last: "M18 5v14M6 6l8 6-8 6V6Z",
  flip: "M7 4 3 8l4 4M3 8h14M17 20l4-4-4-4m4 4H7",
  alert: "M12 4 3 20h18L12 4Zm0 6v4m0 3v.5",
  back: "m11 6-6 6 6 6M5 12h14",
  user: "M12 12a4 4 0 1 0 0-8 4 4 0 0 0 0 8Zm-7 8c0-3.5 3-6 7-6s7 2.5 7 6",
  play: "M7 5v14l12-7L7 5Z",
  pause: "M9 5v14M15 5v14",
  restart: "M3 12a9 9 0 1 0 9-9 9.75 9.75 0 0 0-6.74 2.74L3 8M3 3v5h5",
  check: "m5 12 5 5L20 7",
  close: "M6 6l12 12M18 6 6 18",
  plus: "M12 5v14M5 12h14",
  arrowUp: "M12 19V5M5 12l7-7 7 7",
} as const;

export type IconName = keyof typeof PATHS;

interface Props {
  name: IconName;
  size?: number;
}

export default function Icon({ name, size = 20 }: Props) {
  return (
    <svg
      width={size}
      height={size}
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth="1.8"
      strokeLinecap="round"
      strokeLinejoin="round"
      aria-hidden="true"
    >
      <path d={PATHS[name]} />
    </svg>
  );
}
