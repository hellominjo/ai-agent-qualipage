import {
  Wrench,
  Monitor,
  ArrowRight,
} from "lucide-react";

interface Props {
  improvementUrl: string;
  creationUrl: string;
}

export default function ReportConsulting({
  improvementUrl,
  creationUrl,
}: Props) {
  return (
    <section className="qr-consulting">
      <div className="qr-consulting-heading">
        <h2>
          웹사이트 개선에 도움이 필요하신가요?
        </h2>
        <p>
          진단부터 개선, 새로운 서비스 구축까지 함께합니다.
        </p>
      </div>

      <div className="qr-consulting-grid">
        <div className="qr-consulting-item">
          <Wrench
            size={32}
            strokeWidth={1.8}
            className="qr-consulting-icon"
          />

          <h3>맞춤형 웹사이트 개선</h3>

          <p>성능부터 디자인, 오류 해결까지</p>

          <a
            href={improvementUrl}
            target="_blank"
            rel="noopener noreferrer"
            className="qr-consulting-link"
          >
            무료 개선 상담하기
            <ArrowRight size={16} />
          </a>
        </div>

        <div className="qr-consulting-item">
          <Monitor
            size={32}
            strokeWidth={1.8}
            className="qr-consulting-icon"
          />

          <h3>맞춤형 웹사이트 제작</h3>

          <p>기획부터 개발까지 한 번에</p>

          <a
            href={creationUrl}
            target="_blank"
            rel="noopener noreferrer"
            className="qr-consulting-link"
          >
            무료 제작 상담하기
            <ArrowRight size={16} />
          </a>
        </div>
      </div>

      <p className="qr-consulting-brand">
        Powered by Zerofound Studio
      </p>
    </section>
  );
}