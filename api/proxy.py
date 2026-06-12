"""
Vercel 서버리스 함수 - 공공데이터 API CORS 프록시
URL: /api/proxy?region=XXXXX&ym=YYYYMM
"""
from http.server import BaseHTTPRequestHandler
import urllib.request, ssl, os
from urllib.parse import urlparse, parse_qs


class handler(BaseHTTPRequestHandler):

    def do_GET(self):
        qs     = parse_qs(urlparse(self.path).query)
        region = qs.get("region", [""])[0]
        ym     = qs.get("ym",     [""])[0]

        if not region or not ym:
            self.send_response(400)
            self.end_headers()
            self.wfile.write(b"region, ym params required")
            return

        # API 키는 Vercel 환경변수에서 읽음 (없으면 기본값 사용)
        svc_key = os.environ.get(
            "SVC_KEY",
            "ee9f316b1173fba3f2221812b8328d262c0b82ac17e13d1c51dccd0ea497a45f"
        )

        api_url = (
            "https://apis.data.go.kr/1613000/RTMSDataSvcAptTradeDev/"
            "getRTMSDataSvcAptTradeDev"
            f"?serviceKey={svc_key}&LAWD_CD={region}&DEAL_YMD={ym}"
            "&numOfRows=1000&pageNo=1"
        )

        try:
            ctx = ssl.create_default_context()
            with urllib.request.urlopen(api_url, context=ctx, timeout=15) as r:
                body = r.read()
            self.send_response(200)
            self.send_header("Content-Type", "application/xml; charset=utf-8")
            self.send_header("Access-Control-Allow-Origin", "*")
            self.end_headers()
            self.wfile.write(body)
        except Exception as e:
            self.send_response(500)
            self.end_headers()
            self.wfile.write(str(e).encode())
