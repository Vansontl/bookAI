import React, { Suspense, lazy } from "react";
import { BrowserRouter, Navigate, Route, Routes } from "react-router-dom";
import { AppProvider } from "./context/AppContext";
import { Navbar } from "./components/Navbar";
import { LoadingState } from "./components/ui";
import { LibraryPage } from "./pages/LibraryPage";

const BookDetailPage = lazy(() => import("./pages/BookDetailPage").then((m) => ({ default: m.BookDetailPage })));
const ReaderPage = lazy(() => import("./pages/ReaderPage").then((m) => ({ default: m.ReaderPage })));
const VirtualLabPage = lazy(() => import("./pages/VirtualLabPage").then((m) => ({ default: m.VirtualLabPage })));
const LearningHubPage = lazy(() => import("./pages/LearningHubPage").then((m) => ({ default: m.LearningHubPage })));
const AuthorStudioPage = lazy(() => import("./pages/AuthorStudioPage").then((m) => ({ default: m.AuthorStudioPage })));
const EquipmentLibraryPage = lazy(() => import("./pages/EquipmentLibraryPage").then((m) => ({ default: m.EquipmentLibraryPage })));
const Factory3DPage = lazy(() => import("./pages/Factory3DPage").then((m) => ({ default: m.Factory3DPage })));
const TeachingStudioPage = lazy(() => import("./pages/TeachingStudioPage").then((m) => ({ default: m.TeachingStudioPage })));
const AdminCenterPage = lazy(() => import("./pages/AdminCenterPage").then((m) => ({ default: m.AdminCenterPage })));
const AvatarStudioPage = lazy(() => import("./pages/AvatarStudioPage").then((m) => ({ default: m.AvatarStudioPage })));
const ClassroomPage = lazy(() => import("./pages/ClassroomPage").then((m) => ({ default: m.ClassroomPage })));

export const App: React.FC = () => {
  return (
    <AppProvider>
      <BrowserRouter>
        <div className="min-h-screen flex flex-col bg-slate-50 text-slate-900">
          <Navbar />
          <div className="flex-1 pb-16 md:pb-0">
            <Suspense
              fallback={
                <div className="mx-auto max-w-4xl px-4 py-12">
                  <LoadingState label="Đang tải phân hệ học tập..." />
                </div>
              }
            >
              <Routes>
                <Route path="/" element={<LibraryPage />} />
                <Route path="/books/:bookId" element={<BookDetailPage />} />
                <Route path="/books/:bookId/read" element={<ReaderPage />} />
                <Route path="/lab" element={<VirtualLabPage />} />
                <Route path="/equipment" element={<EquipmentLibraryPage />} />
                <Route path="/learning" element={<LearningHubPage />} />
                <Route path="/studio" element={<AuthorStudioPage />} />
                <Route path="/factory" element={<Factory3DPage />} />
                <Route path="/teaching" element={<TeachingStudioPage />} />
                <Route path="/classroom" element={<ClassroomPage />} />
                <Route path="/avatar-studio" element={<AvatarStudioPage />} />
                <Route path="/admin" element={<AdminCenterPage />} />
                <Route path="*" element={<Navigate to="/" replace />} />
              </Routes>
            </Suspense>
          </div>
        </div>
      </BrowserRouter>
    </AppProvider>
  );
};

export default App;
