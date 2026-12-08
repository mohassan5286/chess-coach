import { useCallback, useEffect, useRef, useState } from "react";
import { Link, useMatch } from "react-router-dom";
import Icon from "@/components/ui/Icon";
import { useAuth } from "@/features/auth/AuthProvider";
import { useTheme } from "@/hooks/useTheme";
import { paths } from "@/lib/paths";
import "./account.css";

interface Props {
  placement: "rail" | "top";
}

export default function AccountMenu({ placement }: Props) {
  const { user, logout } = useAuth();
  const { theme, toggle } = useTheme();
  const [open, setOpen] = useState(false);
  const root = useRef<HTMLDivElement>(null);
  const trigger = useRef<HTMLButtonElement>(null);
  const onProfile = !!useMatch(paths.profile);

  const close = useCallback((refocus = false) => {
    setOpen(false);
    if (refocus) trigger.current?.focus();
  }, []);

  useEffect(() => {
    if (!open) return;

    const menuItems = () =>
      Array.from(root.current?.querySelectorAll<HTMLElement>('[role="menuitem"]') ?? []);
    menuItems()[0]?.focus();

    const onPointerDown = (event: PointerEvent) => {
      if (!root.current?.contains(event.target as Node)) setOpen(false);
    };

    const onKeyDown = (event: KeyboardEvent) => {
      if (event.key === "Escape") {
        close(true);
        return;
      }
      if (event.key !== "ArrowDown" && event.key !== "ArrowUp") return;
      event.preventDefault();
      const items = menuItems();
      const current = items.indexOf(document.activeElement as HTMLElement);
      const step = event.key === "ArrowDown" ? 1 : -1;
      items[(current + step + items.length) % items.length]?.focus();
    };

    document.addEventListener("pointerdown", onPointerDown);
    document.addEventListener("keydown", onKeyDown);
    return () => {
      document.removeEventListener("pointerdown", onPointerDown);
      document.removeEventListener("keydown", onKeyDown);
    };
  }, [open, close]);

  if (!user) return null;

  const initials = user.username.slice(0, 2).toUpperCase();
  const stats = [
    user.estimated_elo != null && `Elo ${user.estimated_elo}`,
    user.accuracy != null && `${user.accuracy}% accuracy`,
  ]
    .filter(Boolean)
    .join(" · ");
  const isDark = theme === "dark";

  return (
    <div
      className="account"
      ref={root}
      onBlur={(event) => {
        if (!event.currentTarget.contains(event.relatedTarget as Node | null)) setOpen(false);
      }}
    >
      <button
        ref={trigger}
        type="button"
        className="account-btn"
        aria-haspopup="menu"
        aria-expanded={open}
        aria-label={`Account menu for ${user.username}`}
        data-current={onProfile}
        onClick={() => setOpen((value) => !value)}
      >
        <span className="avatar" aria-hidden="true">
          {initials}
        </span>
        <span className="account-name" aria-hidden="true">
          <b>{user.username}</b>
          {user.estimated_elo != null ? <small>Elo {user.estimated_elo}</small> : null}
        </span>
      </button>

      {open && (
        <div
          className="account-pop"
          data-placement={placement}
          role="menu"
          aria-label="Account"
          tabIndex={-1}
        >
          <div className="account-id">
            <span className="avatar" aria-hidden="true">
              {initials}
            </span>
            <div>
              <b>{user.username}</b>
              {stats && <small>{stats}</small>}
            </div>
          </div>
          <Link to={paths.profile} role="menuitem" className="menu-item" onClick={() => close()}>
            <Icon name="user" size={18} />
            View profile
          </Link>
          <button type="button" role="menuitem" className="menu-item" onClick={toggle}>
            <Icon name={isDark ? "sun" : "moon"} size={18} />
            {isDark ? "Light theme" : "Dark theme"}
          </button>
          <div className="menu-sep" role="separator" />
          <button type="button" role="menuitem" className="menu-item danger" onClick={logout}>
            <Icon name="logout" size={18} />
            Log out
          </button>
        </div>
      )}
    </div>
  );
}
