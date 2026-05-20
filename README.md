# my_upbit_bot

업비트 시세 조회, 매크로(DXY·US10Y) 분석, 텔레그램 알림, (선택) Claude 에이전트·자동매매.

**한방·건강기능식품 DB는 별도 프로젝트:** [`../my_han_formula_db`](../my_han_formula_db)

## 실행

```powershell
cd c:\Agent\my_upbit_bot
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env
# .env 설정 후
python main.py    # 시세 알림 (1회 또는 ALERT_INTERVAL_SECONDS 반복)
python bot.py     # GitHub Actions용 에이전트 (매크로 + Claude + 텔레그램)
```

## GitHub Actions

`.github/workflows/run_bot.yml` — Secrets: `UPBIT_*`, `CLAUDE_API_KEY`, `TELEGRAM_TOKEN`, `TELEGRAM_CHAT_ID`
