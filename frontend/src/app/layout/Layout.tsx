import { Suspense } from "react";
import { NavLink, Outlet } from "react-router-dom";
import Icon from "@/components/ui/Icon";
import Mark from "@/components/ui/Mark";
import { PageSkeleton } from "@/components/ui/Skeleton";
import { paths } from "@/lib/paths";
import { preloadChunk } from "../routeChunks";
import AccountMenu from "./AccountMenu";
import { NAV_ITEMS } from "./navigation";

function NavLinks() {
  return (
    <>
      {NAV_ITEMS.map((item) => (
        <NavLink
          key={item.to}
          to={item.to}
          end={item.to === paths.dashboard}
          className="navlink"
          onPointerEnter={() => preloadChunk(item.chunk)}
          onFocus={() => preloadChunk(item.chunk)}
        >
          <Icon name={item.icon} size={22} />
          <span>{item.label}</span>
        </NavLink>
      ))}
    </>
  );
}

export default function Layout() {
  return (
    <div className="shell">
      <aside className="rail">
        <div className="rail-brand">
          <Mark size={36} />
          <span className="wordmark">Chess Coach</span>
        </div>

        <nav aria-label="Main">
          <NavLinks />
        </nav>

        <div className="grow" />
        <AccountMenu placement="rail" />
      </aside>

      <div>
        <header className="topbar">
          <span className="wordmark">
            <Mark size={26} />
            Chess Coach
          </span>
          <AccountMenu placement="top" />
        </header>

        <main className="content">
          <Suspense fallback={<PageSkeleton />}>
            <Outlet />
          </Suspense>
        </main>

        <nav className="bottomnav" aria-label="Main">
          <NavLinks />
        </nav>
      </div>
    </div>
  );
}
