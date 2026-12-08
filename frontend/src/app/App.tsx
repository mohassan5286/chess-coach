import { lazy } from "react";
import { Navigate, Route, Routes } from "react-router-dom";
import Mark from "@/components/ui/Mark";
import { useAuth } from "@/features/auth/AuthProvider";
import LoginPage from "@/features/auth/LoginPage";
import { paths } from "@/lib/paths";
import Layout from "./layout/Layout";
import { routeChunks } from "./routeChunks";
import "./layout/layout.css";

const DashboardPage = lazy(routeChunks.dashboard);
const HistoryPage = lazy(routeChunks.history);
const ReviewPage = lazy(routeChunks.review);
const NewReviewPage = lazy(routeChunks.newReview);
const TrainPage = lazy(routeChunks.train);
const CoachPage = lazy(routeChunks.coach);
const ProfilePage = lazy(routeChunks.profile);

export default function App() {
  const { user, loading } = useAuth();

  if (loading) {
    return (
      <div className="boot" role="status" aria-label="Loading">
        <Mark size={40} />
      </div>
    );
  }

  if (!user) {
    return (
      <Routes>
        <Route path="*" element={<LoginPage />} />
      </Routes>
    );
  }

  return (
    <Routes>
      <Route element={<Layout />}>
        <Route path={paths.dashboard} element={<DashboardPage />} />
        <Route path={paths.history} element={<HistoryPage />} />
        <Route path={paths.analyze} element={<NewReviewPage />} />
        <Route path={paths.reviewPattern} element={<ReviewPage />} />
        <Route path={paths.train} element={<TrainPage />} />
        <Route path={paths.coach} element={<CoachPage />} />
        <Route path={paths.profile} element={<ProfilePage />} />
        <Route path="*" element={<Navigate to={paths.dashboard} />} />
      </Route>
    </Routes>
  );
}
