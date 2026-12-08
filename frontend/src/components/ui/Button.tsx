import type { ButtonHTMLAttributes, ReactNode } from "react";
import Icon, { type IconName } from "./Icon";

interface Props extends ButtonHTMLAttributes<HTMLButtonElement> {
  variant?: "primary" | "quiet" | "plain";
  icon?: IconName;
  loading?: boolean;
  wide?: boolean;
  children?: ReactNode;
}

export default function Button({
  variant = "primary",
  icon,
  loading,
  wide,
  children,
  className = "",
  disabled,
  ...rest
}: Props) {
  const classes = [
    "btn",
    variant === "primary" ? "" : variant,
    !children && icon ? "icon" : "",
    wide ? "wide" : "",
    className,
  ]
    .filter(Boolean)
    .join(" ");

  return (
    <button type="button" {...rest} className={classes} disabled={disabled || loading}>
      {loading ? <span className="spinner" aria-hidden="true" /> : icon && <Icon name={icon} size={18} />}
      {children}
    </button>
  );
}
