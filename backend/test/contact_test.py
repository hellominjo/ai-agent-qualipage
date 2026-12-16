import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BASE_DIR))

import httpx

API_URL = "http://127.0.0.1:8000"

payload = {
    "category": "care",
    "name": "테스트 사용자",
    "email": "zerofound@naver.com",
    "message": (
        "안녕하세요.\n"
        "홈페이지 월간 관리 서비스에 대해 문의드립니다.\n\n"
        "서비스 제공 범위와 이용 방법을 안내해 주세요."
    ),
    "agreed": True,
}


def test_contact():

    with httpx.Client(timeout=60) as client:

        # 01. 정상 문의 발송
        print("\n[01] Contact Email Test")

        response = client.post(
            f"{API_URL}/api/contact",
            json=payload,
        )

        print("Status Code:", response.status_code)
        print("Response:", response.json())

        assert response.status_code == 200
        assert response.json()["status"] == "sent"

        print("PASSED")

        # 02. 개인정보 미동의
        print("\n[02] Privacy Agreement Test")

        response = client.post(
            f"{API_URL}/api/contact",
            json={**payload, "agreed": False},
        )

        assert response.status_code == 400

        print("PASSED")

        # 03. 이메일 형식 오류
        print("\n[03] Invalid Email Test")

        response = client.post(
            f"{API_URL}/api/contact",
            json={**payload, "email": "invalid-email"},
        )

        assert response.status_code == 422

        print("PASSED")

        # 04. 문의 유형 오류
        print("\n[04] Invalid Category Test")

        response = client.post(
            f"{API_URL}/api/contact",
            json={**payload, "category": "invalid"},
        )

        assert response.status_code == 400

        print("PASSED")

        # 05. 문의 내용 누락
        print("\n[05] Empty Message Test")

        response = client.post(
            f"{API_URL}/api/contact",
            json={**payload, "message": ""},
        )

        assert response.status_code == 422

        print("PASSED")

        # 06. 문의 내용 길이 초과
        print("\n[06] Message Length Test")

        response = client.post(
            f"{API_URL}/api/contact",
            json={**payload, "message": "가" * 2001},
        )

        assert response.status_code == 422

        print("PASSED")

    print("\nALL CONTACT TESTS PASSED")


if __name__ == "__main__":
    test_contact()