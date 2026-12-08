interface SkeletonProps {
  h?: number | string;
  w?: number | string;
}

export function Skeleton({ h = 20, w = "100%" }: SkeletonProps) {
  return <span className="skeleton" style={{ height: h, width: w }} aria-hidden="true" />;
}

export function PageSkeleton() {
  return (
    <div className="stack" role="status" aria-label="Loading">
      <Skeleton h={44} w="40%" />
      <Skeleton h={140} />
      <Skeleton h={320} />
    </div>
  );
}
