import { useState } from "react";
import { Link, useParams } from "react-router-dom";
import { useHistory } from "@/api/queries";
import EmptyState from "@/components/ui/EmptyState";
import Icon from "@/components/ui/Icon";
import SegmentedControl from "@/components/ui/SegmentedControl";
import { PageSkeleton } from "@/components/ui/Skeleton";
import { formatDate } from "@/lib/format";
import { gameOutcome } from "@/lib/game";
import { paths } from "@/lib/paths";
import AnalysisTab from "./AnalysisTab";
import ReportTab from "./ReportTab";

type Tab = "report" | "analysis";

const TABS = [
  { value: "report" as const, label: "Report" },
  { value: "analysis" as const, label: "Analysis" },
];

export default function ReviewPage() {
  const { index } = useParams();
  const [tab, setTab] = useState<Tab>("report");
  const { data, isLoading } = useHistory();
  const game = data?.games[Number(index)];

  if (isLoading) return <PageSkeleton />;
  if (!game) {
    return (
      <EmptyState
        title="Game not found"
        action={
          <Link className="btn quiet" to={paths.history}>
            Back to history
          </Link>
        }
      />
    );
  }

  const { summary, moves } = game.review;
  const { color } = gameOutcome(game);

  return (
    <>
      <div className="page-head">
        <div>
          <Link to={paths.history} className="back">
            <Icon name="back" size={16} />
            Game history
          </Link>
          <h1>{summary.opening.name}</h1>
          <p>
            {formatDate(game.created_at, "long")}
            {summary.opening.eco ? `, ECO ${summary.opening.eco}` : ""}
          </p>
        </div>
        <SegmentedControl
          kind="tabs"
          arrowKeys={false}
          label="Review view"
          value={tab}
          options={TABS}
          onChange={setTab}
        />
      </div>
      {tab === "report" ? (
        <ReportTab summary={summary} mine={color} />
      ) : (
        <AnalysisTab moves={moves} mine={color} />
      )}
    </>
  );
}
