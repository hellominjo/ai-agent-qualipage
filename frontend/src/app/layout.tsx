import Script from "next/script";

import type { Metadata } from "next";

import Header from "@/components/Header";
import Footer from "@/components/Footer";

import "./globals.css";

export const metadata: Metadata = {
  title: "QualiPage | 퀄리페이지",
  description:
    "웹사이트 품질 진단부터 UX 개선, AI 수정 가이드까지. 더 나은 웹사이트를 만들어 보세요.",
  manifest: "/manifest.json",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="ko">
      <body>
        
        <Script
          src="https://lite.payapp.kr/public/api/v2/payapp-lite.js"
          strategy="afterInteractive"
        />
        <Header />

        <div className="site-content">
          {children}
        </div>

        <Footer />
      </body>
    </html>
  );
}