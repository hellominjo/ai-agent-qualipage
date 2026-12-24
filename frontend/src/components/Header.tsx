"use client";

import Link from "next/link";

import { useState, Suspense } from "react";
import {  Menu, X, ChevronDown, ScanLine, Plus } from "lucide-react";
import { usePathname } from "next/navigation";

import Image from "next/image";
import logo from "@/app/logo.png";


function HeaderContent() {

  const [menuOpen, setMenuOpen] = useState(false);
  const pathname = usePathname();

  return (   
    <header className="site-header">
   <  div className="header-inner">
      <Link href="/" className="brand">
        <Image
          src={logo}
          alt="QualiPage"
          width={26}
          height={26}
          className="brand-logo"
          priority
        />

        <span>
          QualiPage<span className="brand-dot">.</span>
        </span>
      </Link>
       <nav className="header-nav">
  <Link
    href="/pricing"
    className={`nav-pricing-link ${
      pathname === "/pricing" ? "is-active" : ""
    }`}
    onClick={() => setMenuOpen(false)}
  >
    이용권 구매
  </Link>

  <div className={`nav-menu ${menuOpen ? "is-open" : ""}`}>
    <Link
      href="/about"
      className={`nav-link ${
        pathname === "/about" ? "is-active" : ""
      }`}
      onClick={() => setMenuOpen(false)}
    >
      서비스 소개
    </Link>

    <Link
      href="/ai-report"
      className={`nav-link ${
        pathname === "/ai-report" ? "is-active" : ""
      }`}
      onClick={() => setMenuOpen(false)}
    >
      AI 분석 리포트
    </Link>
  </div>

  <button
    type="button"
    className="nav-menu-toggle"
    onClick={() => setMenuOpen(!menuOpen)}
    aria-label={menuOpen ? "메뉴 닫기" : "메뉴 열기"}
    aria-expanded={menuOpen}
  >
    {menuOpen ? <X size={24} /> : <Menu size={24} />}
  </button>
</nav>
      </div>
    </header>
  );
}

export default function Header() {
  return (
    <Suspense fallback={null}>
      <HeaderContent />
    </Suspense>
  );
}