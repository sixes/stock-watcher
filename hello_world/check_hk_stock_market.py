import akshare as ak
import logging
import re
import requests
from datetime import datetime
from db import save_stock_px_changed

logger = logging.getLogger(__name__)
logger.setLevel(level=logging.INFO)

SINA_HQ_URL = "https://hq.sinajs.cn/list="
QUOTE_PATTERN = re.compile(r'hq_str_rt_hk(\d+)="([^"]*)"')


def fetch_realtime_quotes(tickers):
    """Latest same-day quotes from Sina, whose daily history lags one trading day."""
    try:
        response = requests.get(
            SINA_HQ_URL + ",".join("rt_hk" + t for t in tickers),
            headers={"Referer": "https://finance.sina.com.cn"},
            timeout=15,
        )
        response.encoding = "gbk"
        body = response.text
    except Exception as exc:
        logger.warning(f"realtime quote fetch failed: {exc}")
        return {}

    quotes = {}
    for ticker, payload in QUOTE_PATTERN.findall(body):
        fields = payload.split(",")
        if len(fields) < 18:
            continue
        try:
            prev_close_px = float(fields[3])
            last_px = float(fields[6])
            high_px = float(fields[4])
            quote_date = datetime.strptime(fields[17], "%Y/%m/%d").date()
        except ValueError:
            continue
        if last_px <= 0 or prev_close_px <= 0:
            continue
        quotes[ticker] = (quote_date, last_px, high_px, prev_close_px)
    return quotes


def check_hk_stock_market():
    observe_list = ('00700', '09988', '09618', '03690', '09999', '00300', '02800', '03188', '03074', '02840', '02823', '03110',
    '03042', '03195', '00100', '02513', '00001', '01113', '00013', '01038', '00006', '02318', '00914', '07747', '07709', '00388')
    observe_name = ('腾讯', '阿里', '京东', '美团', '网易', '美的', '盈富', '沪深300', 'MS台湾', 'SPDR金', 'A50', '高股息',
    '比特币', 'SP500', 'MINIMAX', '智谱', '长和', '长实', '和黄', '长江', '电能', '平安', '海螺水泥', '2X SAMSUNG', '2X SK HYNIX',
    '港交所')
    alerts = []  # List to store alert messages
    results = []  # List to store results as (ticker, name, closing price, change percentage, chg_pct_so_far)
    current_date = datetime.now().strftime('%Y-%m-%d')
    quotes = fetch_realtime_quotes(observe_list)

    for index, ticker in enumerate(observe_list):
        name = observe_name[index]
        daily = ak.stock_hk_daily(symbol=ticker, adjust='qfq')
        # Get the latest and previous closing prices
        latest_closing_px = daily.iloc[-1].iat[4]
        previous_closing_px = daily.iloc[-2].iat[4]
        highest_px = daily.high.max()

        quote = quotes.get(ticker)
        if quote and quote[0] > daily.iloc[-1].iat[0]:
            latest_closing_px = quote[1]
            previous_closing_px = quote[3]
            highest_px = max(highest_px, quote[2])

        logger.info(f"latest closing px: {latest_closing_px} ticker: {ticker}")

        # Calculate change percentage
        change_percentage = ((latest_closing_px - previous_closing_px) / previous_closing_px) * 100
        chg_pct_so_far = (latest_closing_px - highest_px) / highest_px * 100

        # Store result as a tuple (ticker, name, ...)
        results.append((ticker, name, latest_closing_px, change_percentage, chg_pct_so_far))

        # Save to DynamoDB using shared method
        save_stock_px_changed(
            ticker=ticker,
            name=name,
            closing_px=latest_closing_px,
            change_percentage=change_percentage,
            chg_pct_so_far=chg_pct_so_far,
            highest_px=highest_px,
            market='HK',
            date=current_date
        )

        prompt = ""
        if chg_pct_so_far <= -10:
            if chg_pct_so_far <= -20:
                prompt = "SEVERELY ALERT: "
            else:
                prompt = "ALERT: "
            alert_message = prompt + f"{name} ({latest_closing_px}, {change_percentage:.2f}%, {chg_pct_so_far:.2f}%) declined more than {chg_pct_so_far:.2f}% from the highest price: {highest_px:.2f}."
            alerts.append(alert_message)  # Store the alert message
    """
    # Sort results by change percentage in descending order
    results.sort(key=lambda x: x[2], reverse=True)
    # Print sorted results
    ret = []
    for ticker, closing_px, change_percentage,chg_pct_so_far in results:
        #ret.append(ticker + "(" + str(closing_px) + "," + str(change_percentage) + "%)")
        ret.append(f"{ticker}({closing_px:.2f},{change_percentage:.2f}%, {chg_pct_so_far:.2f}%)")

    return "\n".join(alerts), ",".join(ret)  # Return both alerts and sorted list of tuples
    """
    # Sort results by chg_pct_so_far in descending order
    results.sort(key=lambda x: x[4], reverse=True)

    # Create HTML table
    html_table = """
    <html>
    <head><style>
        table { border-collapse: collapse; width: 100%; font-family: Arial, sans-serif; }
        th, td { border: 1px solid #ddd; padding: 8px; text-align: left; }
        th { background-color: #f2f2f2; font-weight: bold; }
        tr:nth-child(even) { background-color: #f9f9f9; }
    </style></head>
    <body>
    <h2>HK Stock Market Performance</h2>
    <table>
        <tr>
            <th>Ticker</th>
            <th>Name</th>
            <th>Closing Price</th>
            <th>Daily Change %</th>
            <th>Change from High %</th>
        </tr>
    """
    for ticker, name, closing_px, change_percentage, chg_pct_so_far in results:
        html_table += (
            f"<tr>"
            f"<td>{ticker}</td>"
            f"<td>{name}</td>"
            f"<td>${closing_px:.2f}</td>"
            f"<td>{change_percentage:.2f}%</td>"
            f"<td>{chg_pct_so_far:.2f}%</td>"
            f"</tr>"
        )
    html_table += "</table></body></html>"

    # Create plain text for alerts
    alerts_text = "\n".join(alerts) if alerts else "No alerts triggered."

    return alerts_text, html_table

if __name__ == "__main__":
    alerts, results = check_hk_stock_market()
    
    # Print alert messages
    #for message in alerts:
    #    print(message)
    print(alerts)
      # Print each result
    print(results)
