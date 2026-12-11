import React, { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import {
  AlertTriangle,
  ArrowLeft,
  BookOpen,
  Boxes,
  CheckCircle2,
  FileCheck2,
  GraduationCap,
  QrCode,
  ShieldCheck,
} from "lucide-react";
import { apiFetch } from "../lib/api";
import { useApp } from "../context/AppContext";
import { AuthGateCard } from "../components/AuthGateCard";

export const BookDetailPage: React.FC = () => {
  const { bookId } = useParams<{ bookId: string }>();
  const { user, authLoading } = useApp();
  const [book, setBook] = useState<any>(null);
  const [loading, setLoading] = useState(true);
  const [requiresAuth, setRequiresAuth] = useState(false);
  const [qrSvg, setQrSvg] = useState<string | null>(null);
  const [showQr, setShowQr] = useState(false);

  useEffect(() => {
    if (authLoading) return;
    let active = true;
    setLoading(true);
    setRequiresAuth(false);
    const load = async () => {
      try {
        const data = await apiFetch(`/books/${bookId}`);
        if (active) setBook(data);
      } catch (e: any) {
        if (active && (!user || String(e?.message || "").includes("đăng nhập") || String(e?.message || "").includes("401"))) {
          setRequiresAuth(true);
        }
      } finally {
        if (active) setLoading(false);
      }
    };
    load();
    return () => {
      active = false;
    };
  }, [bookId, user, authLoading]);

  const openQr = async () => {
    setShowQr(true);
    if (!qrSvg) {
      try {
        const svg = await apiFetch<string>(
          `/teaching/qr?url=${encodeURIComponent(`${window.location.origin}/books/${bookId}/read`)}`
        );
        setQrSvg(svg);
      } catch (e) {
        console.error(e);
      }
    }
  };

  if (authLoading || loading) {
    return <div className="mx-auto max-w-6xl p-8 text-sm text-slate-500">Đang tải thông tin giáo trình...</div>;
  }
  if (requiresAuth || (!user && !book)) {
    return <AuthGateCard />;
  }
  if (!book) {
    return (
      <div className="mx-auto max-w-4xl p-8 text-center space-y-3">
        <p className="text-base font-bold text-slate-800">Không tìm thấy giáo trình hoặc bạn chưa được cấp quyền truy cập.</p>
        <Link to="/" className="inline-flex items-center gap-1 text-sm font-semibold text-sky-700">
          <ArrowLeft className="h-4 w-4" /> Về Thư viện số
        </Link>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-slate-50 py-6 px-4">
      <div className="mx-auto max-w-6xl space-y-6">
        <Link to="/" className="inline-flex items-center gap-1.5 text-xs font-semibold text-slate-600 hover:text-sky-700">
          <ArrowLeft className="h-3.5 w-3.5" /> Quay lại Thư viện giáo trình
        </Link>

        {/* Hero Book Overview Card */}
        <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm grid gap-6 md:grid-cols-12">
          <div className="md:col-span-3 flex flex-col items-center">
            <div className="relative">
              <img
                src={book.cover_image_url || "/tlu_logo.png"}
                alt={book.title}
                className="w-48 h-68 object-cover rounded-lg border border-slate-200 shadow-lg"
              />
              {!book.cover_is_official && (
                <span className="mt-2 block text-center rounded bg-amber-100 px-2 py-0.5 text-[10px] font-bold text-amber-900">
                  Bìa tạm học tập — chưa phải bìa in chính thức
                </span>
              )}
            </div>
          </div>

          <div className="md:col-span-9 space-y-4">
            <div className="flex flex-wrap items-center gap-2 text-xs">
              <span className="rounded-full bg-sky-100 px-2.5 py-0.5 font-bold text-sky-800">
                {book.domain}
              </span>
              <span className="rounded-full bg-emerald-50 px-2.5 py-0.5 font-semibold text-emerald-700 border border-emerald-200">
                Phiên bản {book.version.version_label} ({book.version.status})
              </span>
              <span className="rounded-full bg-slate-100 px-2.5 py-0.5 font-semibold text-slate-600">
                Quyền truy cập: {book.access_scope}
              </span>
            </div>

            <h1 className="text-2xl sm:text-3xl font-extrabold text-slate-900">{book.title}</h1>
            {book.subtitle && <p className="text-sm font-medium text-sky-800">{book.subtitle}</p>}

            <div className="text-xs text-slate-600 space-y-1">
              <div>
                <strong>Tác giả nguyên bản:</strong> {(book.authors || []).join(", ")}
              </div>
              {book.publisher_info?.publisher && (
                <div>
                  <strong>Xuất bản:</strong> {book.publisher_info.publisher} ({book.publisher_info.year || "2026"})
                </div>
              )}
              <div className="text-slate-500">{book.description}</div>
            </div>

            {/* Key Metrics */}
            <div className="grid grid-cols-2 sm:grid-cols-5 gap-2.5 rounded-xl bg-slate-50 p-3 border border-slate-200 text-center text-xs">
              <div>
                <div className="text-lg font-extrabold text-slate-900">{book.version.total_chapters}</div>
                <div className="text-slate-500">Chương</div>
              </div>
              <div>
                <div className="text-lg font-extrabold text-slate-900">{book.version.total_pdf_pages}</div>
                <div className="text-slate-500">Trang PDF</div>
              </div>
              <div>
                <div className="text-lg font-extrabold text-sky-800">{book.counts.figures}</div>
                <div className="text-slate-500">Hình ảnh gốc</div>
              </div>
              <div>
                <div className="text-lg font-extrabold text-indigo-700">{book.counts.tables + book.counts.equations}</div>
                <div className="text-slate-500">Bảng & Công thức</div>
              </div>
              <div>
                <div className="text-lg font-extrabold text-amber-700">{book.counts.review_questions}</div>
                <div className="text-slate-500">Câu hỏi ôn tập</div>
              </div>
            </div>

            {/* Action Buttons */}
            <div className="flex flex-wrap gap-2.5 pt-1">
              <Link
                to={`/books/${book.id}/read?page=${book.reading_progress?.last_pdf_page || 1}`}
                className="inline-flex items-center gap-2 rounded-xl bg-[#0B4F8A] px-5 py-2.5 text-sm font-bold text-white shadow hover:bg-sky-800"
              >
                <BookOpen className="h-4 w-4" />
                {book.reading_progress?.completion_pct > 0
                  ? `Đọc tiếp từ trang ${book.reading_progress.last_pdf_page}`
                  : "Mở sách 3D"}
              </Link>
              <Link
                to={`/lab?book=${book.id}`}
                className="inline-flex items-center gap-2 rounded-xl border border-sky-200 bg-sky-50 px-4 py-2.5 text-xs font-bold text-sky-800 hover:bg-sky-100"
              >
                <Boxes className="h-4 w-4" />
                Phòng mô phỏng & Thí nghiệm ảo
              </Link>
              <Link
                to={`/learning?book=${book.id}`}
                className="inline-flex items-center gap-2 rounded-xl border border-slate-200 bg-white px-4 py-2.5 text-xs font-bold text-slate-700 hover:bg-slate-50"
              >
                <GraduationCap className="h-4 w-4" />
                Ôn tập & Sơ đồ tư duy
              </Link>
              <button
                type="button"
                onClick={openQr}
                className="inline-flex items-center gap-1.5 rounded-xl border border-slate-200 bg-white px-3.5 py-2.5 text-xs font-semibold text-slate-700 hover:bg-slate-50"
              >
                <QrCode className="h-4 w-4" />
                Chia sẻ QR
              </button>
            </div>
          </div>
        </div>

        {/* Learning Objectives */}
        {book.learning_objectives && book.learning_objectives.length > 0 && (
          <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
            <h2 className="text-sm font-extrabold text-slate-900 mb-3">Mục tiêu học tập của giáo trình</h2>
            <ul className="grid sm:grid-cols-2 gap-2 text-xs text-slate-700">
              {book.learning_objectives.map((obj: string, i: number) => (
                <li key={i} className="flex items-start gap-2 rounded-lg bg-slate-50 p-2.5">
                  <CheckCircle2 className="h-4 w-4 text-emerald-600 shrink-0 mt-0.5" />
                  <span>{obj}</span>
                </li>
              ))}
            </ul>
          </div>
        )}

        {/* Clickable Table of Contents + Integrity Verification */}
        <div className="grid gap-6 lg:grid-cols-12">
          <div className="lg:col-span-8 rounded-2xl border border-slate-200 bg-white p-5 shadow-sm space-y-3">
            <h2 className="text-base font-extrabold text-slate-900">Mục lục nguyên bản & Liên kết trang</h2>
            <div className="space-y-3">
              {book.chapters.map((ch: any) => (
                <div key={ch.id} className="rounded-xl border border-slate-200 overflow-hidden">
                  <Link
                    to={`/books/${book.id}/read?page=${ch.pdf_page_start}`}
                    className="flex items-center justify-between bg-slate-50 px-4 py-2.5 hover:bg-sky-50 transition"
                  >
                    <div className="text-sm font-bold text-slate-900">
                      Chương {ch.chapter_number}: {ch.title}
                    </div>
                    <span className="text-xs font-semibold text-sky-700">
                      Trang PDF {ch.pdf_page_start}–{ch.pdf_page_end}
                    </span>
                  </Link>
                  {ch.sections && ch.sections.length > 0 && (
                    <div className="divide-y divide-slate-100 px-4 py-1.5 max-h-48 overflow-y-auto">
                      {ch.sections.map((sec: any) => (
                        <Link
                          key={sec.id}
                          to={`/books/${book.id}/read?page=${sec.pdf_page_index}`}
                          className="flex items-center justify-between py-1.5 text-xs text-slate-600 hover:text-sky-700"
                          style={{ paddingLeft: `${Math.max(0, (sec.level - 1) * 14)}px` }}
                        >
                          <span className="truncate">
                            <span className="font-mono font-semibold text-slate-500 mr-1.5">{sec.code}</span>
                            {sec.title}
                          </span>
                          <span className="ml-2 shrink-0 text-[11px] text-slate-400">tr. {sec.pdf_page_index}</span>
                        </Link>
                      ))}
                    </div>
                  )}
                </div>
              ))}
            </div>
          </div>

          <div className="lg:col-span-4 space-y-4">
            {/* Source File Provenance & SHA-256 */}
            <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm space-y-3">
              <div className="flex items-center gap-2 text-sm font-extrabold text-slate-900">
                <ShieldCheck className="h-4 w-4 text-emerald-600" />
                Bảo toàn tài liệu gốc (SHA-256)
              </div>
              <p className="text-[11px] text-slate-500">
                Mọi tệp nguồn Word/PDF được lưu bất biến và kiểm tra băm SHA-256. PDF hiển thị giữ nguyên câu chữ và thứ tự đánh số gốc.
              </p>
              <div className="space-y-2 max-h-56 overflow-y-auto text-[11px]">
                {book.source_files.map((sf: any) => (
                  <div key={sf.filename} className="rounded-lg bg-slate-50 p-2 border border-slate-100">
                    <div className="flex items-center gap-1.5 font-semibold text-slate-800">
                      <FileCheck2 className="h-3.5 w-3.5 text-emerald-600" />
                      {sf.filename}
                    </div>
                    <div className="font-mono text-[10px] text-slate-500 truncate mt-0.5" title={sf.sha256_hash}>
                      SHA256: {sf.sha256_hash}
                    </div>
                  </div>
                ))}
              </div>
              {book.counts.author_review_flags > 0 && (
                <Link
                  to={`/studio?book=${book.id}`}
                  className="flex items-start gap-2 rounded-lg bg-amber-50 p-2.5 text-[11px] text-amber-900 border border-amber-200 hover:bg-amber-100"
                >
                  <AlertTriangle className="h-4 w-4 shrink-0 text-amber-600" />
                  <span>
                    Có <strong>{book.counts.author_review_flags}</strong> điểm cần đề nghị tác giả rà soát được ghi nhận độc lập (không sửa trực tiếp vào sách gốc).
                  </span>
                </Link>
              )}
            </div>

            {/* Simulations Highlight */}
            {book.simulations && book.simulations.length > 0 && (
              <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm space-y-2.5">
                <h3 className="text-sm font-extrabold text-slate-900">Mô phỏng 3D tiêu biểu</h3>
                <div className="space-y-2">
                  {book.simulations.slice(0, 6).map((s: any) => (
                    <Link
                      key={s.id}
                      to={`/lab?sim=${s.slug}`}
                      className="block rounded-lg border border-slate-200 p-2.5 hover:bg-sky-50 transition"
                    >
                      <div className="text-xs font-bold text-slate-900">{s.title}</div>
                      <div className="text-[10px] text-indigo-700 font-semibold mt-0.5">{s.level_badge}</div>
                    </Link>
                  ))}
                </div>
              </div>
            )}
          </div>
        </div>
      </div>

      {/* QR Modal */}
      {showQr && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-slate-900/60 p-4">
          <div className="w-full max-w-sm rounded-2xl bg-white p-6 text-center space-y-4 shadow-xl">
            <h3 className="text-base font-bold text-slate-900">Mã QR truy cập nhanh giáo trình</h3>
            {qrSvg ? (
              <div className="mx-auto w-48 h-48 border border-slate-200 rounded-xl p-2 bg-white" dangerouslySetInnerHTML={{ __html: qrSvg }} />
            ) : (
              <div className="py-12 text-xs text-slate-500">Đang tạo mã QR...</div>
            )}
            <p className="text-xs text-slate-500 break-all">{`${window.location.origin}/books/${bookId}/read`}</p>
            <button
              type="button"
              onClick={() => setShowQr(false)}
              className="w-full rounded-lg bg-[#0B4F8A] py-2 text-xs font-bold text-white"
            >
              Đóng
            </button>
          </div>
        </div>
      )}
    </div>
  );
};
