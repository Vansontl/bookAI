import React from "react";
import { useSearchParams } from "react-router-dom";
import { SmartClassroomPlayer } from "../components/classroom/SmartClassroomPlayer";

export const ClassroomPage: React.FC = () => {
  const [params] = useSearchParams();
  const bookId = params.get("book") || "cong-nghe-xu-ly-nen-mong";
  const chapterParam = parseInt(params.get("chapter") || "", 10);

  return (
    <div className="min-h-screen overflow-x-hidden bg-[var(--tlu-bg)] py-6 px-4">
      <div className="mx-auto max-w-7xl space-y-5">
        <div className="rounded-2xl border border-[var(--tlu-border)] bg-[var(--tlu-surface)] p-5 shadow-sm">
          <h1 className="text-xl font-extrabold text-[var(--tlu-text)]">
            Lớp học Thông minh — Bài giảng Đồng bộ Trợ giảng AI, Giáo trình & Mô hình 3D
          </h1>
          <p className="text-xs text-[var(--tlu-text-muted)] mt-0.5">
            Khi trợ giảng Minh Anh giảng tới phân đoạn nào, hệ thống tự động liên kết đúng trang sách và bước mô phỏng 3D tương ứng trên cùng một timeline thống nhất.
          </p>
        </div>

        <SmartClassroomPlayer
          initialBookId={bookId}
          initialChapter={Number.isFinite(chapterParam) ? chapterParam : undefined}
        />
      </div>
    </div>
  );
};
