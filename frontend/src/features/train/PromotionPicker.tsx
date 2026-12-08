import type { Color } from "@/api/types";
import Button from "@/components/ui/Button";
import { PROMOTIONS, type Promotion } from "./trainerConfig";

interface Props {
  color: Color;
  onPick: (piece: Promotion) => void;
  onCancel: () => void;
}

export default function PromotionPicker({ color, onPick, onCancel }: Props) {
  return (
    <div className="promo" role="group" aria-label="Promote to">
      {PROMOTIONS.map((piece) => (
        <Button
          key={piece.value}
          variant="quiet"
          aria-label={piece.label}
          title={piece.label}
          onClick={() => onPick(piece.value)}
        >
          <span className="piece">{color === "white" ? piece.white : piece.black}</span>
        </Button>
      ))}
      <Button variant="plain" icon="close" aria-label="Cancel" onClick={onCancel} />
    </div>
  );
}
