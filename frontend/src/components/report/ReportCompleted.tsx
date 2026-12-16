"use client";

import ReportConsulting from "./ReportConsulting";

import {
  CheckCircle2,
  FileText,
  Download,
} from "lucide-react";

interface Props {
  orderId: string;
  fileName: string;
  downloadUrl: string;
}

export default function ReportCompleted({
  orderId,
  fileName,
  downloadUrl,
}: Props) {
  return (
    <section className="qr-completed">
      <div className="qr-state-hero">
        <div className="qr-state-icon success">
          <CheckCircle2 size={40} />
        </div>

        <h2>AI 진단 리포트가 완성되었어요!</h2>

        <p>
          내 웹사이트를 위한 맞춤형 개선 가이드를 확인해 보세요.
        </p>
        
        <p className="qr-order-number">
          주문번호 : {orderId}
        </p>     
      </div>

      <div className="qr-download-card">
        <div className="qr-download-file">
          <div className="qr-pdf-icon">
            <FileText size={30} />
          </div>

          <div>
            <h3>QualiPage 상세 진단 리포트</h3>
            <a
              href={downloadUrl}
              target="_blank"
              rel="noopener noreferrer"
            >          
                <span title={fileName}>
                   <Download size={20} /> {fileName}
                </span></a>  
            <small>PDF Document</small>
          </div>
        </div>
      </div>

      <ReportConsulting
        improvementUrl="/contact"
        creationUrl="/contact"
      />
    </section>
  );
}