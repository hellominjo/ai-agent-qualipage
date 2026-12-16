"use client";

import Link from "next/link";

import { Suspense } from "react";
import { ScanLine, Plus } from "lucide-react";
import { usePathname } from "next/navigation";

import Image from "next/image";
import logo from "@/app/logo.png";

function HeaderContent() {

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
          >
            이용권 구매
          </Link>

          <Link
            href="/about"
            className={`nav-link ${
              pathname === "/about" ? "is-active" : ""
            }`}
          >
            서비스 소개
          </Link>

          <Link
            href="/samples"
            className={`nav-link ${
              pathname === "/samples" ? "is-active" : ""
            }`}
          >
            샘플 리포트
          </Link>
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