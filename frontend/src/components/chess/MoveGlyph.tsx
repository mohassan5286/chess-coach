import type { CSSProperties } from "react";
import type { Classification } from "@/api/types";
import { classMeta } from "@/lib/classification";

interface Props {
  classification: Classification | null;
  small?: boolean;
}

export default function MoveGlyph({ classification, small }: Props) {
  const meta = classMeta(classification);
  return (
    <span
      className={`glyph${small ? " sm" : ""}`}
      style={{ "--c": meta.color } as CSSProperties}
      role="img"
      aria-label={meta.label}
      title={meta.label}
    >
      {meta.glyph}
    </span>
  );
}
