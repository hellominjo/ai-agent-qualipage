import Link from "next/link";

export default function Footer() {
  return (
    <footer className="site-footer">
      <div className="footer-inner">

        <div className="footer-top">
          <strong>QualiPage.</strong>

          <nav className="footer-links">
            <Link href="/privacy">개인정보처리방침</Link>
            <span className="footer-divider">|</span>
            <Link href="/contact">문의하기</Link>
          </nav>
        </div>

        <p>Diagnose. Discover. Improve.</p>

        <p>
          © 2026 Zerofound Studio.
          All rights reserved.
        </p>

      </div>
    </footer>
  );
}