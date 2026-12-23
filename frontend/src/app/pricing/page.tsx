"use client";

import { useState, useEffect } from "react";
import {
  Check,
  ArrowRight,
  ShieldCheck,
  Wrench,
  Gauge,
  Monitor,
  ChevronDown,
} from "lucide-react";

import PricingModal, {
  type ProductType,
} from "@/components/PricingModal";

import { SERVICE_NAMES, SERVICE_PRICES, formatPrice} from "@/lib/types";

const PRODUCTS = [
  {
    id: "care",
    name: "홈페이지 관리",
    nameEn: "Website Care",
    icon: ShieldCheck,
    price: formatPrice(SERVICE_PRICES.care.monthly),
    unit: "/ 월",
    description: "정기 모니터링으로 홈페이지를 관리하세요.",
    features: [
      "매일 홈페이지 상태 모니터링",
      "월간 AI 상세 진단 리포트",
      "검색 최적화(SEO) 점검",
      "방문자 현황 분석",
      "이상 발생 시 이메일 알림",
    ],
    button: "신청하기",
    recommended: true,
  },
  {
    id: "fix",
    name: SERVICE_NAMES.fix,
    nameEn: "Bug Fix",
    icon: Wrench,
    price: formatPrice(SERVICE_PRICES.fix),
    unit: "부터",
    description: "홈페이지 내 다양한 오류를 해결합니다.",
    features: [
      "화면 및 기능 오류 수정",
      "바이브코딩 오류 해결",
      "API 및 데이터 연동 오류",
      "오류 원인 분석",
      "수정 결과 검증",
    ],
    button: "신청하기",
    recommended: false,
  },
  {
    id: "optimization",
    name: SERVICE_NAMES.optimization,
    nameEn: "Optimization",
    icon: Gauge,
     price: formatPrice(SERVICE_PRICES.optimization),
    unit: "부터",
    description: "더 빠르고 편리한 홈페이지로 개선합니다.",
    features: [
      "웹사이트 성능 개선",
      "검색 최적화(SEO)",
      "모바일 환경 최적화",
      "UX/UI 개선",
      "개선 결과 리포트",
    ],
    button: "신청하기",
    recommended: false,
  },
  {
    id: "build",
    name: SERVICE_NAMES.build,
    nameEn: "Website Build",
    icon: Monitor,
    price: formatPrice(SERVICE_PRICES.build),
    unit: "부터",
    description: "비즈니스에 적합한 홈페이지를 제작합니다.",
    features: [
      "맞춤형 홈페이지 디자인",
      "반응형 웹사이트 제작",
      "기존 홈페이지 리뉴얼",
      "도메인 및 배포 설정",
      "기본 검색 최적화",
    ],
    button: "문의하기",
    recommended: false,
  },
] as const;

const COMPARISON = [
  ["관리 대상", "도메인 1개", "도메인 1개"],
  ["홈페이지 상태 모니터링", "매주", "매주"],
  ["웹사이트 품질 진단", "주 1회", "주 1회"],
  ["AI 상세 분석 리포트", "주 1회", "주 1회"],
  ["검색 최적화 점검", "월 1회", "월 2회"],
  ["방문자 현황 분석", "월 1회", "월 2회"],  
  ["진단 및 개선사항 수정", "1회", "10회"],  
  ["이상 발생 시 이메일 알림", true, true],
  ["이전 진단 대비 변화 분석", false, true],
  ["이용 기간", "30일", "1년"],
  ["자동 결제", "없음", "없음"],
] as const;

const FAQS = [
  {
    question: "홈페이지 관리는 언제부터 시작되나요?",
    answer:
      "결제가 확인되면 요청한 홈페이지 진단 및 개선사항 확인 후 서비스가 시작됩니다. 진단 결과와 관리 안내는 등록한 이메일로 발송됩니다.",
  },
  {
    question: "홈페이지 수정 작업도 포함되나요?",
    answer:
      "홈페이지 관리 이용권은 홈페이지 상태 모니터링, 품질 진단 및 개선 리포트를 제공합니다. 실제 소스 수정이나 기능 개발은 별도 상품으로 신청 가능합니다.",
  },
  {
    question: "방문자 현황은 어떻게 분석하나요?",
    answer:
      "Google Analytics 등 방문자 분석 도구가 연동된 홈페이지를 대상으로 방문자 현황 분석을 제공합니다.",
  },
  {
    question: "이용권은 자동으로 갱신되나요?",
    answer:
      "자동으로 갱신되지 않습니다. 이용 기간이 종료되면 관리 서비스가 자동 종료되며 이용권을 다시 구매하여 연장할 수 있습니다.",
  },
  {
    question: "오류 수정 및 홈페이지 제작비는 어떻게 결정되나요?",
    answer:
      "안내된 가격은 기본 가격으로, 요청하신 작업 내용 확인 후 작업 범위에 따른 최종 견적을 안내해 드립니다.",
  },
];

export default function PricingPage() {
  const [selectedProduct, setSelectedProduct] =
    useState<ProductType | null>(null);

  const [initialPlan, setInitialPlan] =
    useState<"monthly" | "yearly">("monthly");

  const [openFaq, setOpenFaq] =
    useState<number | null>(null);


    // 결제 후 기존 모달 복원 (추가)
  useEffect(() => {
    const saved = sessionStorage.getItem("payment_order");
    if (!saved) return;

    const order = JSON.parse(saved);

    const orderId = new URLSearchParams(
      window.location.search
    ).get("orderId");

    if (orderId && orderId === order.order_id) {
      setInitialPlan(order.plan);
      setSelectedProduct(order.product);
    }
  }, []);

  const openModal = (
    product: ProductType,
    plan: "monthly" | "yearly" = "monthly"
  ) => {
    setInitialPlan(plan);
    setSelectedProduct(product);
  };

  return (
    <main className="qp-pricing">

      {/* Hero */}
      <section className="qp-pricing-hero">
        <span className="qp-pricing-eyebrow">
          PRICING PLAN
        </span>

        <h1>
          내 사이트에 필요한
          <br />
          <span>서비스를 선택해보세요.</span>
        </h1>

        <p>
          홈페이지 진단부터 관리, 개선, 제작까지
          <br />
          더 나은 웹사이트를 만들기 위한 서비스를 제공합니다.
        </p>
      </section>

      {/* Pricing */}
      <section className="qp-pricing-content">

        {/* Product Cards */}
        <div className="qp-pricing-grid">
          {PRODUCTS.map((product) => {
            const Icon = product.icon;

            return (
             <div key={product.id}>
              <article
                className={`qp-price-card ${
                  product.recommended
                    ? "qp-price-card-recommended"
                    : ""
                }`}
              >
                {product.recommended && (
                  <span className="qp-price-badge">
                    RECOMMENDED
                  </span>
                )}

                <div className="qp-price-icon">
                  <Icon size={22} strokeWidth={1.8} />
                </div>

                <span className="qp-price-en">
                  {product.nameEn}
                </span>

                <h2>{product.name}</h2>

                <p className="qp-price-description">
                  {product.description}
                </p>

                <div className="qp-price-amount">
                  <strong>
                    {product.price}원
                  </strong>

                  <span>{product.unit}</span>
                </div>

                <button
                  type="button"
                  className={`qp-price-button ${
                    product.recommended
                      ? "qp-price-button-primary"
                      : ""
                  }`}
                  onClick={() => openModal(product.id)}
                >
                  {product.button}
                  <ArrowRight size={16} />
                </button>          
              </article>
      
              {/* <div className="qp-price-divider" /> */}

                <span className="qp-feature-title">
                  제공 서비스
                </span>              

                <ul className="qp-price-features">
                  {product.features.map((feature) => (
                    <li key={feature}>
                      <Check size={16} />
                      <span>{feature}</span>
                    </li>
                  ))}
                </ul>
              </div>
              
            );
          })}
        </div>

        <p className="qp-pricing-note">
          모든 서비스는 회원가입 없이 신청할 수 있습니다.
        </p>

        {/* Comparison */}
        <div className="qp-comparison">
          <div className="qp-section-heading">
            <span>COMPARE PLANS</span>
            <h2>홈페이지 관리 이용권 안내</h2>
            <p>
              필요한 관리 기간에 맞춰 이용권을 선택하세요.
            </p>
          </div>

          <div className="qp-comparison-wrapper">
            <table className="qp-comparison-table">
              <thead>
                <tr>
                  <th>구분</th>
                  <th>
                    <span>Monthly</span>
                    <strong>1개월 이용권</strong>
                  </th>
                  <th>
                    <span>Yearly</span>
                    <strong>1년 이용권</strong>
                    <small className="qp-discount-badge">
                      30% 할인
                    </small>
                  </th>
                </tr>
              </thead>

              <tbody>

                <tr><td>이용 가격</td>
                  <td>{formatPrice(SERVICE_PRICES.care.monthly)}</td>
                  <td><span className="oprice">228,000</span> <br />{formatPrice(SERVICE_PRICES.care.yearly)}</td>
                </tr>
                {COMPARISON.map(([label, monthly, yearly]) => (
                  <tr key={label}>
                    <td>{label}</td>

                    <td>
                      {monthly === true ? (
                        <Check size={18} />
                      ) : (
                        monthly
                      )}
                    </td>

                    <td>
                      {yearly === true ? (
                        <Check size={18} />
                      ) : (
                        yearly
                      )}
                    </td>
                  </tr>
                ))}
              </tbody>

              <tfoot>
                <tr>
                  <td />

                  <td>
                    <button
                      className="qp-price-button"
                      onClick={() =>
                        openModal("care", "monthly")
                      }
                    >
                      1개월 신청하기
                    </button>
                  </td>

                  <td>
                    <button
                      className="qp-price-button qp-price-button-primary"
                      onClick={() =>
                        openModal("care", "yearly")
                      }
                    >
                      1년 신청하기
                    </button>
                  </td>
                </tr>
              </tfoot>
            </table>
          </div>

          <div className="qp-comparison-note">
            <p>
              ※ 방문자 현황 분석은 방문자 분석 도구 연동 시 제공됩니다.
            </p>
            <p>
              ※ 홈페이지 수정 및 개발 작업은 별도 비용이 발생합니다.
            </p>
          </div>
        </div>

        {/* FAQ */}
        <div className="qp-faq">
          <div className="qp-section-heading">
            <span>FAQ</span>
            <h2>자주 묻는 질문</h2>
          </div>

          <div className="qp-faq-list">
            {FAQS.map((faq, index) => (
              <div
                key={index}
                className={`qp-faq-item ${
                  openFaq === index ? "is-open" : ""
                }`}
              >
                <button
                  type="button"
                  aria-expanded={openFaq === index}
                  onClick={() =>
                    setOpenFaq(
                      openFaq === index ? null : index
                    )
                  }
                >
                  {faq.question}
                  <ChevronDown size={18} />
                </button>

                {openFaq === index && (
                  <p>{faq.answer}</p>
                )}
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* Application Modal */}
      {selectedProduct && (
        <PricingModal
          key={`${selectedProduct}-${initialPlan}`}
          open={true}
          product={selectedProduct}
          initialPlan={initialPlan}
          onClose={() => setSelectedProduct(null)}
        />
      )}
    </main>
  );
}