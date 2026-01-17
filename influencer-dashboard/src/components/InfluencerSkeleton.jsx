// components/InfluencerSkeleton.jsx
import Skeleton from "./Skeleton";

export default function InfluencerSkeleton() {
  return (
    <div className="border rounded p-4 space-y-3">
      <Skeleton className="h-4 w-1/2" />
      <Skeleton className="h-3 w-full" />
      <Skeleton className="h-3 w-2/3" />
      <Skeleton className="h-3 w-1/3" />
    </div>
  );
}
