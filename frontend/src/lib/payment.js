/**
 * PayApp 공통 결제 모듈
 * @param {string} goodname 상품명
 * @param {number} price 결제 금액
 * @param {string} orderId 주문번호
 */

export function requestPayment(goodname, price, orderId) {

    // 01. 주문번호 검증
    if (!orderId) {
        throw new Error('주문번호가 없습니다.');
    }

    // 02. 결제금액 검증
    if (!Number.isFinite(price) || price < 0) {
        throw new Error('올바른 결제금액이 아닙니다.');
    }

    // 03. 무료 주문: PayApp 결제 생략
    if (price === 0) {
        console.log("[PAYAPP] 무료 주문 - 결제 생략", {
            orderId,
            price
        });

        return;
    }

    // 04. PayApp 모듈 검증
    if (typeof PayApp === 'undefined') {
        throw new Error('결제 모듈을 불러오지 못했습니다.');
    }

    // 05. 판매자 정보
    PayApp.setDefault('userid', 'zerofound');
    PayApp.setDefault('shopname', '퀄리페이지');

    // 06. 상품 정보
    PayApp.setParam('goodname', goodname);
    PayApp.setParam('price', String(price));

    // 07. 결제 설정
    PayApp.setParam('memo', '');
    PayApp.setParam('smsuse', 'n');
    PayApp.setParam('redirectpay', '1');
    PayApp.setParam('skip_cstpage', 'y');

    // 08. 주문번호 전달
    PayApp.setParam('var1', orderId);

    // 09. 결제 요청 로그
    // console.log("[PAYAPP REQUEST]", {
    //     goodname,
    //     price,
    //     orderId,
    //     feedbackUrl: process.env.NEXT_PUBLIC_PAYAPP_FEEDBACK_URL
    // });

    // 10. 통지 실패 시 재시도
    PayApp.setParam('checkretry', 'y');

    // 11. 결제 완료 페이지
    const returnUrl = new URL(location.href);

    returnUrl.searchParams.set('orderId', orderId);

    PayApp.setParam('returnurl', returnUrl.href);

    // 12. 결제창 호출
    PayApp.payrequest();
}