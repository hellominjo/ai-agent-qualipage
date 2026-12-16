import type { Metadata } from "next";
import Link from "next/link";

export const metadata: Metadata = {
  title: "개인정보처리방침 | QualiPage",
  description: "QualiPage 개인정보처리방침 안내",
};

const SECTIONS = [
  "수집 항목과 목적",
  "보유 기간",
  "제3자 제공",
  "처리 위탁",
  "국외 이전",
  "쿠키와 분석",
  "14세 미만 개인정보",
  "개인정보 파기",
  "이용자 권리",
  "안전 조치",
  "보호책임자",
  "권익 구제",
  "변경과 시행일",
];

export default function PrivacyPage() {
  return (
    <main className="qp-legal">

      <header className="qp-legal-header">
        <span>PRIVACY POLICY</span>
        <h1>개인정보처리방침</h1>
        <p>QualiPage는 이용자의 개인정보를 소중하게 보호합니다.</p>
      </header>

      <div className="qp-legal-intro">
        <p>
          제로파운드 스튜디오(이하 &quot;ZEROFOUND&quot;)는
          「개인정보 보호법」에 따라 이용자의 개인정보를 보호하고
          관련 고충을 원활하게 처리하기 위해 다음과 같이
          개인정보처리방침을 수립합니다.
          본 방침은 ZEROFOUND가 운영하는 QualiPage 서비스에 적용됩니다.
        </p>
      </div>

      {/* 개인정보 처리 요약 */}
      <div className="qp-legal-summary">
        <article>
          <h3>무료 진단을 이용할 때</h3>
          <p>
            별도의 회원가입 없이 이용할 수 있습니다.
            입력한 <strong>웹사이트 주소와 진단 데이터</strong>는
            분석 및 결과 제공을 위해 서버에서 처리됩니다.
          </p>
        </article>

        <article>
          <h3>상세 리포트를 구매할 때</h3>
          <p>
            리포트 생성과 발송을 위해
            <strong> 이메일과 진단 정보</strong>를 수집합니다.
            카드 정보는 결제대행사가 직접 처리합니다.
          </p>
        </article>

        <article>
          <h3>서비스 이용 및 문의할 때</h3>
          <p>
            서비스 제공과 답변을 위해
            <strong> 이름, 이메일 및 요청 내용</strong>을
            수집합니다.
          </p>
        </article>
      </div>

      {/* 가로형 목차 */}
      <nav
        className="qp-legal-nav"
        aria-label="개인정보처리방침 목차"
      >
        {SECTIONS.map((label, index) => (
          <a key={index} href={`#s${index + 1}`}>
            {label}
          </a>
        ))}
      </nav>

      <div className="qp-legal-content">

        {/* 01 */}
        <section id="s1">
          <h2>1. 수집하는 개인정보와 이용 목적</h2>

          <div className="qp-legal-table-wrap">
            <table>
              <thead>
                <tr>
                  <th>구분</th>
                  <th>수집 항목</th>
                  <th>이용 목적</th>
                </tr>
              </thead>
              <tbody>
                <tr>
                  <td>무료 진단</td>
                  <td>
                    웹사이트 주소, 진단 유형, 기기 유형, 진단 결과
                  </td>
                  <td>웹사이트 분석 및 진단 결과 제공</td>
                </tr>
                <tr>
                  <td>상세 리포트</td>
                  <td>
                    이메일 주소, 웹사이트 주소, 진단 데이터,
                    리포트 생성 정보
                  </td>
                  <td>AI 상세 분석, 리포트 제작 및 발송</td>
                </tr>
                <tr>
                  <td>결제</td>
                  <td>
                    주문번호, 결제 금액, 결제 상태, 결제 일시,
                    결제 수단 종류
                  </td>
                  <td>결제 확인, 환불 처리 및 거래 기록 관리</td>
                </tr>
                <tr>
                  <td>홈페이지 관리 및 제작</td>
                  <td>
                    이름 또는 회사명, 이메일 주소, 웹사이트 주소,
                    서비스 신청 및 요청 내용
                  </td>
                  <td>서비스 제공, 계약 관리 및 고객 지원</td>
                </tr>
                <tr>
                  <td>문의</td>
                  <td>
                    문의 유형, 이름 또는 회사명, 이메일 주소,
                    문의 내용
                  </td>
                  <td>문의 확인 및 답변</td>
                </tr>
                <tr>
                  <td>자동 수집</td>
                  <td>
                    서비스 이용 기록, 접속 로그, IP 주소,
                    기기 및 브라우저 정보
                  </td>
                  <td>서비스 운영, 보안 및 품질 개선</td>
                </tr>
              </tbody>
            </table>
          </div>

          <p>
            카드 번호 등 결제 정보는 결제대행사가 직접 처리하며,
            ZEROFOUND는 이를 직접 수집하거나 저장하지 않습니다.
          </p>

          <p>
            웹사이트 진단 과정에서 대상 웹사이트의 공개 콘텐츠,
            화면 이미지, 성능 정보 및 기술적 오류 정보가
            수집될 수 있습니다.
          </p>

          <p>
            이용자는 개인정보나 기밀정보가 포함된 비공개 웹사이트
            또는 접근 권한이 없는 웹사이트를 진단 대상으로
            입력하지 않아야 합니다.
          </p>
        </section>

        {/* 02 */}
        <section id="s2">
          <h2>2. 개인정보의 보유 및 이용 기간</h2>

          <p>
            개인정보는 수집 및 이용 목적이 달성되거나
            보유 기간이 종료된 경우 파기합니다.
          </p>

          <ul>
            <li>무료 진단 데이터: 진단일로부터 30일</li>
            <li>상세 리포트 및 발송 정보: 발송일로부터 30일</li>
            <li>홈페이지 관리 및 제작 정보: 계약 종료 후 1년</li>
            <li>문의 기록: 답변 완료일로부터 1년</li>
            <li>결제 및 거래 기록: 관련 법령에서 정한 기간</li>
          </ul>

          <p>
            다만 「전자상거래 등에서의 소비자보호에 관한 법률」
            등 관련 법령에 따라 다음 기록은 정해진 기간 동안
            보관합니다.
          </p>

          <ul>
            <li>계약 또는 청약철회 등에 관한 기록: 5년</li>
            <li>대금 결제 및 재화 등의 공급에 관한 기록: 5년</li>
            <li>소비자의 불만 또는 분쟁 처리에 관한 기록: 3년</li>
            <li>표시 및 광고에 관한 기록: 6개월</li>
          </ul>
        </section>

        {/* 03 */}
        <section id="s3">
          <h2>3. 개인정보의 제3자 제공</h2>

          <p>
            ZEROFOUND는 이용자의 개인정보를 원칙적으로
            제3자에게 제공하지 않습니다.
            다만 다음의 경우에는 예외로 합니다.
          </p>

          <ul>
            <li>이용자가 사전에 동의한 경우</li>
            <li>법령에 따라 개인정보 제공 의무가 발생한 경우</li>
          </ul>
        </section>

        {/* 04 */}
        <section id="s4">
          <h2>4. 개인정보 처리 위탁</h2>

          <p>
            ZEROFOUND는 원활한 서비스 제공을 위해 다음과 같이
            개인정보 처리 업무를 위탁할 수 있습니다.
          </p>

          <div className="qp-legal-table-wrap">
            <table>
              <thead>
                <tr>
                  <th>수탁자</th>
                  <th>위탁 업무</th>
                </tr>
              </thead>
              <tbody>
                <tr>
                  <td>페이앱(PayApp) 운영사</td>
                  <td>결제 처리 및 결제 관리</td>
                </tr>
                <tr>
                  <td>Supabase</td>
                  <td>진단 데이터, 주문 정보 및 리포트 저장·관리</td>
                </tr>
                <tr>
                  <td>Vercel Inc.</td>
                  <td>웹사이트 호스팅 및 서비스 운영</td>
                </tr>
                <tr>
                  <td>Google Cloud</td>
                  <td>서버 운영, API 및 데이터 처리</td>
                </tr>
                <tr>
                  <td>AI 모델 제공사</td>
                  <td>AI 기반 웹사이트 분석 및 상세 리포트 생성</td>
                </tr>
                <tr>
                  <td>네이버(NAVER)</td>
                  <td>리포트 이메일 발송 및 고객 문의 처리</td>
                </tr>
              </tbody>
            </table>
          </div>
        </section>

        {/* 05 */}
        <section id="s5">
          <h2>5. 개인정보의 국외 이전</h2>

          <p>
            QualiPage는 웹사이트 진단, AI 분석 및 서비스 운영을
            위해 해외 클라우드 인프라와 AI 모델 제공사의
            서비스를 이용할 수 있습니다.
          </p>

          <div className="qp-legal-table-wrap">
            <table>
              <tbody>
                <tr>
                  <th>이전 항목</th>
                  <td>
                    웹사이트 주소, 공개 콘텐츠, 화면 이미지,
                    진단 데이터 및 서비스 운영에 필요한 정보
                  </td>
                </tr>
                <tr>
                  <th>이전 시점</th>
                  <td>웹사이트 진단, 리포트 생성 및 서비스 운영 시</td>
                </tr>
                <tr>
                  <th>이전 방법</th>
                  <td>암호화된 네트워크를 통한 전송</td>
                </tr>
                <tr>
                  <th>이용 목적</th>
                  <td>
                    웹사이트 분석, AI 리포트 생성,
                    데이터 저장 및 서비스 운영
                  </td>
                </tr>
                <tr>
                  <th>보유 기간</th>
                  <td>
                    각 수탁자의 계약 조건 및 데이터 보관 정책에 따름
                  </td>
                </tr>
              </tbody>
            </table>
          </div>

          <p>
            AI 분석 과정에서 리포트 발송을 위한 이메일 주소와
            결제 정보는 분석 목적의 입력 데이터에 포함하지
            않는 것을 원칙으로 합니다.
          </p>

          <p>
            이용자는 개인정보의 국외 이전을 거부할 수 있으나,
            국외 이전이 필수적인 서비스의 이용이 제한될 수 있습니다.
          </p>
        </section>

        {/* 06 */}
        <section id="s6">
          <h2>6. 쿠키와 분석 도구</h2>

          <p>
            ZEROFOUND는 서비스 이용 환경 개선, 이용 통계 분석
            및 서비스 품질 향상을 위해 쿠키 또는 웹 분석 도구를
            사용할 수 있습니다.
          </p>

          <p>
            이용자는 웹 브라우저 설정을 통해 쿠키 저장을
            허용하거나 거부할 수 있습니다.
            다만 일부 기능의 이용이 제한될 수 있습니다.
          </p>

          <p>
            서비스 이용 편의 및 진행 상태 유지를 위해
            브라우저의 로컬 저장소 또는 세션 저장소가
            사용될 수 있습니다.
          </p>
        </section>

        {/* 07 */}
        <section id="s7">
          <h2>7. 만 14세 미만 아동의 개인정보</h2>

          <p>
            QualiPage의 유료 서비스 및 문의 서비스는
            만 14세 이상 이용자를 대상으로 합니다.
            ZEROFOUND는 만 14세 미만 아동의 개인정보를
            의도적으로 수집하지 않으며, 해당 정보가 수집된
            사실을 확인한 경우 관련 법령에 따라 필요한
            조치를 취합니다.
          </p>
        </section>

        {/* 08 */}
        <section id="s8">
          <h2>8. 개인정보의 파기</h2>

          <p>
            개인정보의 보유 기간이 종료되거나 처리 목적이
            달성된 경우 지체 없이 해당 개인정보를 파기합니다.
          </p>

          <ul>
            <li>전자적 파일: 복구 또는 재생이 불가능한 방법으로 삭제</li>
            <li>종이 문서: 분쇄 또는 소각</li>
            <li>
              법령에 따라 보존이 필요한 정보:
              별도로 보관한 후 보존 기간 종료 시 파기
            </li>
          </ul>
        </section>

        {/* 09 */}
        <section id="s9">
          <h2>9. 이용자의 권리와 행사 방법</h2>

          <p>
            이용자는 언제든지 자신의 개인정보에 대해
            다음과 같은 권리를 행사할 수 있습니다.
          </p>

          <ul>
            <li>개인정보 열람 요청</li>
            <li>개인정보 정정 및 삭제 요청</li>
            <li>개인정보 처리 정지 요청</li>
            <li>개인정보 수집 및 이용 동의 철회</li>
          </ul>

          <p>
            <Link href="/contact">문의 페이지</Link> 또는
            개인정보 보호책임자 이메일을 통해 권리를 행사할 수
            있으며, 관련 법령에 따라 처리합니다.
            법정대리인 또는 위임받은 사람을 통해서도 권리를
            행사할 수 있습니다.
          </p>
        </section>

        {/* 10 */}
        <section id="s10">
          <h2>10. 개인정보의 안전성 확보 조치</h2>

          <p>
            ZEROFOUND는 개인정보의 안전한 처리를 위해
            다음과 같은 조치를 적용합니다.
          </p>

          <ul>
            <li>개인정보 접근 권한의 최소화 및 관리</li>
            <li>HTTPS를 통한 데이터 전송 구간 암호화</li>
            <li>데이터베이스 및 저장소 접근 권한 관리</li>
            <li>리포트 다운로드 접근 제한</li>
            <li>API 인증 정보 및 서비스 운영 정보 보호</li>
            <li>AI 분석 과정에서 불필요한 개인정보 제공 제한</li>
          </ul>
        </section>

        {/* 11 */}
        <section id="s11">
          <h2>11. 개인정보 보호책임자</h2>

          <p>
            ZEROFOUND는 개인정보 처리에 관한 업무를 총괄하고
            이용자의 문의 및 고충을 처리하기 위해 개인정보
            보호책임자를 지정하고 있습니다.
          </p>

          <ul>
            <li>운영사: 제로파운드 스튜디오(ZEROFOUND STUDIO)</li>
            <li>서비스명: QualiPage</li>
            <li>개인정보 보호책임자: 조민상</li>
            <li>
              이메일:{" "}
              <a href="mailto:zerofound@naver.com">
                zerofound@naver.com
              </a>
            </li>
          </ul>
        </section>

        {/* 12 */}
        <section id="s12">
          <h2>12. 권익침해 구제 방법</h2>

          <p>
            개인정보 침해에 대한 신고 또는 상담이 필요한 경우
            다음 기관에 문의할 수 있습니다.
          </p>

          <ul>
            <li>개인정보침해신고센터: 국번 없이 118</li>
            <li>개인정보분쟁조정위원회: 1833-6972</li>
            <li>대검찰청 사이버수사과: 국번 없이 1301</li>
            <li>경찰청 사이버수사국: 국번 없이 182</li>
          </ul>
        </section>

        {/* 13 */}
        <section id="s13">
          <h2>13. 개인정보처리방침의 변경 및 시행일</h2>

          <p>
            본 개인정보처리방침이 변경되는 경우 시행일
            7일 전부터 개인정보처리방침 페이지를 통해 공지합니다.
          </p>

          <p>
            이용자의 권리에 중요한 영향을 미치는 변경 사항은
            시행일 30일 전부터 공지합니다.
          </p>

          <div className="qp-legal-date">
            시행일: <strong>2026년 12월 15일</strong>
          </div>
        </section>

      </div>
    </main>
  );
}