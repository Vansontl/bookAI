import React from "react";
import { BrowserRouter, Navigate, Route, Routes } from "react-router-dom";
import { AppProvider } from "./context/AppContext";
import { Navbar } from "./components/Navbar";
import { LibraryPage } from "./pages/LibraryPage";
import { BookDetailPage } from "./pages/BookDetailPage";
import { ReaderPage } from "./pages/ReaderPage";
import { VirtualLabPage } from "./pages/VirtualLabPage";
import { LearningHubPage } from "./pages/LearningHubPage";
import { AuthorStudioPage } from "./pages/AuthorStudioPage";
import { EquipmentLibraryPage } from "./pages/EquipmentLibraryPage";
import { Factory3DPage } from "./pages/Factory3DPage";
import { TeachingStudioPage } from "./pages/TeachingStudioPage";
import { AdminCenterPage } from "./pages/AdminCenterPage";
import { AvatarStudioPage } from "./pages/AvatarStudioPage";
import { ClassroomPage } from "./pages/ClassroomPage";

export const App: React.FC = () => {
  return (
    <AppProvider>
      <BrowserRouter>
        <div className="min-h-screen flex flex-col bg-slate-50 text-slate-900">
          <Navbar />
          <div className="flex-1 pb-16 md:pb-0">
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
          </div>
        </div>
      </BrowserRouter>
    </AppProvider>
  );
};

export default App;
