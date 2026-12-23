/**
 * PayApp 공통 결제 모듈
 * @param {string} goodname 상품명
 * @param {number} price 결제 금액
 */


export function requestPayment(goodname, price, orderId) {    

    if (typeof PayApp === 'undefined') {
        throw new Error('결제 모듈을 불러오지 못했습니다.');
    }

    if (!orderId) {
        throw new Error('주문번호가 없습니다.');
    }

    if (!Number.isFinite(price) || price <= 0) {
        throw new Error('올바른 결제금액이 아닙니다.');
    }

    // // 판매자 정보
    PayApp.setDefault('userid',     'zerofound');
    PayApp.setDefault('shopname',   '퀄리페이지');    
    
    // 상품 정보
    PayApp.setParam('goodname', goodname);
    PayApp.setParam('price', String(price));

    // // 결제 설정
    // PayApp.setParam('recvphone', '01000000000');
    PayApp.setParam('memo', '');
    PayApp.setParam('smsuse', 'n');
    PayApp.setParam('redirectpay', '1');
    PayApp.setParam('skip_cstpage', 'y');   
       
    // 주문번호 전달
    PayApp.setParam('var1', orderId);

    // 결제 결과 서버 통지
    // PayApp.setParam('feedbackurl', SHEET_API);

    // PayApp.setParam(
    //     "feedbackurl",
    //     process.env.NEXT_PUBLIC_PAYAPP_FEEDBACK_URL
    // );

    console.log("[PAYAPP REQUEST]", {
        goodname,
        price,
        orderId,
        feedbackUrl: process.env.NEXT_PUBLIC_PAYAPP_FEEDBACK_URL
    });

    console.log(
       process.env.NEXT_PUBLIC_PAYAPP_FEEDBACK_URL
     );
    // 통지 실패 시 재시도
    PayApp.setParam('checkretry', 'y');

    // 결제 완료 페이지
    // const returnUrl = new URL(
    //     '/payment/success',
    //     location.origin
    // );

    const returnUrl = new URL(location.href);

    returnUrl.searchParams.set('orderId', orderId);
    PayApp.setParam('returnurl', returnUrl.href);

    // 결제창 호출
    PayApp.payrequest();    


    // // 판매자 정보
    // PayApp.setDefault('userid', 'zerofound');
    // PayApp.setDefault('shopname', '제로파운드스튜디오');

    // // 상품 정보
    // PayApp.setParam('goodname', '결제 테스트 상품');
    // PayApp.setParam('price', '1000');

    // // 결제 설정
    // PayApp.setParam('smsuse', 'n');
    // PayApp.setParam('reqaddr', '0');
    // // PayApp.setParam('openpaytype', 'card');
    // PayApp.setParam('redirectpay', '1');

    // // 결제창 호출
    // PayApp.payrequest();
}