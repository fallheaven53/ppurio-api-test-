# -*- coding: utf-8 -*-
"""뿌리오 API 접속 테스트 — Streamlit Cloud에서 403 차단 여부 확인"""

import requests
import streamlit as st

st.set_page_config(page_title="뿌리오 API 테스트", layout="centered")
st.title("뿌리오 API 접속 테스트")

PPURIO_BASE = "https://message.ppurio.com"

st.markdown("Streamlit Cloud에서 뿌리오 API 서버에 접속 가능한지 테스트합니다.")

if st.button("테스트 실행"):
    results = []

    # 1. 기본 접속 테스트
    st.subheader("1. 기본 접속 (GET)")
    try:
        res = requests.get(PPURIO_BASE, timeout=10, allow_redirects=False)
        st.write(f"HTTP {res.status_code}")
        st.write(f"응답 크기: {len(res.text)} bytes")
        if res.status_code == 403:
            st.error("403 Forbidden — IP 차단")
        else:
            st.success(f"접속 성공 (HTTP {res.status_code})")
        results.append(("GET /", res.status_code))
    except Exception as e:
        st.error(f"접속 실패: {e}")
        results.append(("GET /", str(e)))

    # 2. 인증 API 테스트 (더미 인증정보)
    st.subheader("2. 인증 API (POST)")
    auth_url = f"{PPURIO_BASE}/v1/token"
    try:
        res = requests.post(
            auth_url,
            headers={"Content-Type": "application/json"},
            json={"userid": "test", "password": "test"},
            timeout=10,
        )
        st.write(f"HTTP {res.status_code}")
        st.write(f"응답: {res.text[:300]}")
        if res.status_code == 403:
            st.error("403 Forbidden — IP 차단")
        elif res.status_code == 401:
            st.success("401 Unauthorized — 서버 응답 정상 (인증정보만 틀림, IP 차단 아님)")
        else:
            st.info(f"HTTP {res.status_code}")
        results.append(("POST /v1/token", res.status_code))
    except Exception as e:
        st.error(f"요청 실패: {e}")
        results.append(("POST /v1/token", str(e)))

    # 3. 슈어엠 비교 테스트
    st.subheader("3. 슈어엠 비교 (참고)")
    try:
        res = requests.post(
            "https://rest.surem.com/api/v1/auth/token",
            headers={"Content-Type": "application/json"},
            json={"userCode": "test", "secretKey": "test"},
            timeout=10,
        )
        st.write(f"HTTP {res.status_code}")
        st.write(f"응답: {res.text[:300]}")
        if res.status_code == 403:
            st.error("403 — 슈어엠도 차단됨 (기존 확인된 문제)")
        results.append(("슈어엠", res.status_code))
    except Exception as e:
        st.error(f"슈어엠 요청 실패: {e}")
        results.append(("슈어엠", str(e)))

    st.divider()
    st.subheader("결과 요약")
    for name, code in results:
        st.write(f"- {name}: {code}")
