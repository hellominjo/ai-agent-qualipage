"use client";

import { useEffect, useRef } from "react";
import { X, ExternalLink } from "lucide-react";

interface Props {
  open: boolean;
  auditType: "website" | "vibe";
  onClose: () => void;
}

export default function ReportSample({
  open,
  auditType,
  onClose,
}: Props) {
  const dialogRef = useRef<HTMLDialogElement>(null);

  const sampleUrl =
    auditType === "vibe"
      ? "/samples/vibe-report.pdf"
      : "/samples/website-report.pdf";

  useEffect(() => {
    const dialog = dialogRef.current;

    if (!dialog) return;

    if (open && !dialog.open) {
      dialog.showModal();
    } else if (!open && dialog.open) {
      dialog.close();
    }
  }, [open]);

  return (
    <dialog
      ref={dialogRef}
      className="qr-sample-modal"
      aria-labelledby="sample-report-title"
      onCancel={(e) => {
        e.preventDefault();
        onClose();
      }}
      onClick={(e) => {
        if (e.target === e.currentTarget) {
          onClose();
        }
      }}
    >
      <div className="qr-modal-content">
        <div className="qr-modal-header">
          <div>
            <h3 id="sample-report-title">
              샘플 리포트
            </h3>
            <p>실제 제공되는 리포트의 구성 예시입니다.</p>
          </div>

          <button
            type="button"
            className="qr-modal-close"
            onClick={onClose}
            aria-label="닫기"
          >
            <X size={22} />
          </button>
        </div>

        {open && (
          <iframe
            src={sampleUrl}
            title="QualiPage 샘플 리포트"
            className="qr-sample-frame"
          />
        )}

        <div className="qr-modal-footer">
          <a
            href={sampleUrl}
            target="_blank"
            rel="noopener noreferrer"
          >
            새 창에서 보기
            <ExternalLink size={15} />
          </a>
        </div>
      </div>
    </dialog>
  );
}