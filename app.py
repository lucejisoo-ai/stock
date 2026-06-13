import streamlit as st
import requests
import pandas as pd
import time

# 페이지 설정
st.set_page_config(page_title="한국 주식 분석 대시보드", page_icon="📈", layout="wide")

# 데이터 가져오기 (오류 방지용)
@st.cache_data(ttl=60) # 1분마다 캐시 갱신
def get_naver_data(category, code):
    url = f"https://polling.finance.naver.com/api/realtime/domestic/{category}/{code}"
    headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'}
    try:
        res = requests.get(url, headers=headers, timeout=5)
        if res.status_code == 200:
            return res.json()
    except:
        return None
    return None

# 벤저민 그레이엄 등 적정가 계산
def get_valuation(eps):
    try:
        eps = float(eps)
    except:
        return 0, 0, 0, 0
    if eps <= 0: return 0, 0, 0, 0
    
    graham = round(eps * 22.5 * 4.4 / 3.5)
    dcf = round(sum([eps * (1.05**i) / (1.08**i) for i in range(1, 11)]))
    pv = round(eps / 0.08)
    peg = round(eps * 7)
    return graham, dcf, pv, peg

# UI 시작
st.title("📈 한국 주식 분석 대시보드")

# 지수 데이터 표시
col1, col2 = st.columns(2)
for col, label, code in [(col1, "KOSPI", "KOSPI"), (col2, "KOSDAQ", "KOSDAQ")]:
    data = get_naver_data("index", code)
    if data:
        item = data['result']['areas'][0]['datas'][0]
        col.metric(label=label, value=f"{item['nv']}", delta=f"{item['cv']} ({item['cr']}%)")

st.divider()

# 종목 입력
if 'stocks' not in st.session_state:
    st.session_state.stocks = ['005930', '000660', '058970']

new_code = st.text_input("종목코드 6자리 추가 (예: 240810)")
if st.button("추가"):
    if len(new_code) == 6 and new_code not in st.session_state.stocks:
        st.session_state.stocks.append(new_code)
        st.rerun()

# 종목 표
results = []
for code in st.session_state.stocks:
    data = get_naver_data("stock", code)
    if data:
        item = data['result']['areas'][0]['datas'][0]
        eps = float(item.get('eps', 0))
        g, d, p, peg = get_valuation(eps)
        results.append({
            "종목명": item['nm'],
            "현재가": int(item['nv']),
            "등락률": f"{item['cr']}%",
            "그레이엄가": f"{g:,}원",
            "DCF가": f"{d:,}원"
        })

if results:
    st.table(pd.DataFrame(results))
else:
    st.warning("데이터를 불러오는 중입니다. 잠시만 기다려주세요.")

if st.button("새로고침"):
    st.rerun()