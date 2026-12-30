import akshare as ak
import logging
import os
from datetime import datetime
from db import save_stock_px_changed

logger = logging.getLogger(__name__)
logger.setLevel(level=logging.DEBUG)

DEFAULT_INDEX_ALERT_THRESHOLDS = 'QQQ:10,SPY:5'


def load_index_alert_thresholds():
    """Parse US_INDEX_ALERT_THRESHOLDS ("QQQ:10,SPY:5") into {ticker: drop_pct}."""
    thresholds = {}
    raw = os.getenv('US_INDEX_ALERT_THRESHOLDS', DEFAULT_INDEX_ALERT_THRESHOLDS)
    for entry in raw.split(','):
        entry = entry.strip()
        if not entry:
            continue
        ticker, _, pct = entry.partition(':')
        try:
            thresholds[ticker.strip().upper()] = abs(float(pct))
        except ValueError:
            logger.warning(f"Ignoring invalid index alert threshold: {entry}")
    return thresholds

# Add a mapping of tickers to Chinese short names
TICKER_TO_NAME = {
    'AAPL': '苹果', 'NVDA': '英伟达', 'MSFT': '微软', 'AMZN': '亚马逊', 'AVGO': '博通',
    'META': '脸书', 'TSLA': '特斯拉', 'COST': '好市多', 'GOOGL': '谷歌A', 'NFLX': '奈飞',
    'GOOG': '谷歌C', 'WMT': '沃尔玛', 'ASML': '阿斯麦', 'TSM': '台积电', 'MAGS': '麦格斯',
    'QQQ': '纳指ETF', 'TQQQ': '纳指三倍', 'VOO': '标普ETF', 'SPY': '标普500', 'MGK': '成长ETF',
    'SPYM': '标普低价', 'FNGB': '金融ETF', 'TECL': '科技三倍', 'MSFU': '微软 2X',
    'TSLL': '特斯拉三倍', 'NVDU': '英伟达三倍', 'QULL': '纳指三倍', 'SPXL': '标普三倍',
    'ROM': '科技双倍', 'QLD': '纳指双倍', 'SSO': '标普双倍', 'UPRO': '标普三倍',
    'TECL': '科技三倍', 'SOXL': '半导体三倍','QQQU':'QQQ 2X','UGL':'Gold 2X','GDXU': 'Gold 3X',
    'DFEN': 'Def 3X', 'FNGU': 'FANG+ 3X', 'MAGX': 'Mag7 2X', 'IBIT': 'Bitcoin', 'DRAM': 'Memory',
    'MARS': 'MARS', 'GGLL': 'GOOG 2X', 'KORU': 'KOR 3X', 'UCO': 'Oil 2X', 'USO': 'USO', 'BNO':'BNO',
    'RMA': 'RAM', 'SPCX': 'SPCX', 'SPAX': 'SPAX', 'SPAL': 'SPAL', 'SPCU': 'SPCU', 'SPCH': 'SPCH',
    'SSPC': 'SSPC', 'EWJ': 'MSCI JP', 'EWT': 'MSCI Taiwan', 'EWY': 'MSCI Korea', 'QQQM': 'QQQM',
    'MU': 'MU', 'SKHY': 'SKHY', 'SMH': 'SMH', 'PSI': 'PSI', 'SOXX': 'SOXX', 'IWM': 'IWM', 'MTUM': 'MTUM',
    'XLY': 'Consumer Discretionary', 'XLP': 'Consumer Staples', 'XLE': 'Energy', 'XLF': 'Financials',
    'XLV': 'Health Care', 'XLI': 'Industrials', 'XLB': 'Materials', 'XLK': 'IT', 'XLC': 'Comm Services',
    'XLU': 'Utilities', 'XLRE': 'Real Estate', 'EWJ': 'MSCI Jp', 'JPXN': 'Jpx Nikk 400', 'FLJP': 'FTSE Jp',
    'DXJ': 'Jpn Hdg Eq', 'EWJV': 'Jp Value', 'V': 'Visa', 'MA': 'Master', 'AXP':'Am Express', 'JPM': 'JPM',
    'ACWI': 'ACWI', 'ACWX': 'ACWI ex US', 'IEMG': 'EM markets', 'EMXC': 'EM ex CN', 'SPGI': 'SPGI',
    'MSCI': 'MSCI', 'DIS': 'Disney', 'NDAQ': 'Nasdaq', 'ICE': 'ICE', 'SCHW': 'Schwab', 'MCO': 'Moody',
    'EFX': 'Equifax', 'EXPGF': 'Experian', 'TRU': 'TransUnion', 'VGT': 'VG Tech', 'VOX': 'VG Comm',
    'VCR': 'VG discretionary', 'VDC': 'VG Staples', 'VDE': 'VG Energy', 'VFH': 'VG Financials', 'VHT': 'VG Health',
    'VIS': 'VG Industrials', 'VPU': 'VG Utilities', 'VNQ': 'VG Real Estate', 'MCD': 'MCD', 'CGDV': 'Capital Group Div value',
    'VFLO': 'Victory FCF', 'SCHG': 'SCHG', 'QUAL': 'QUAL', 'IYW': 'IYW', 'VTI': 'VTI', 'CIBR': 'First Trust Security',
    'ANT': 'Anthropic'
}

def check_us_stock_market():
    #observe_list = ('AAPL', 'NVDA', 'MSFT', 'AMZN', 'AVGO', 'META', 'TSLA', 'COST', 'GOOGL', 'NFLX', 'GOOG', 'WMT', 'ASML', 'TSM', 'MAGS', 'QQQ', 'TQQQ', 'VOO', 'SPY', 'MGK', 'SPLG', 'FNGB', 'TEXL', 'MSFU', 'TSLL', 'NVDU', 'QULL', 'SPXL', 'ROM')
    observe_list = (
    'AAPL', 'NVDA', 'MSFT', 'AMZN', 'AVGO', 'META', 'TSLA', 'COST', 'GOOGL', 'NFLX',
    'GOOG', 'WMT', 'ASML', 'TSM', 'MAGS', 'QQQ', 'TQQQ', 'VOO', 'SPY', 'MGK',
    'SPYM', 'FNGB', 'MSFU', 'TSLL', 'NVDU', 'QULL', 'SPXL', 'ROM', 'QLD',
    'SSO', 'UPRO', 'TECL', 'SOXL', 'QQQU', 'UGL', 'GDXU', 'DFEN', 'FNGU', 'MAGX', 
    'IBIT', 'DRAM', 'MARS', 'GGLL', 'KORU', 'UCO', 'USO', 'BNO', 'RAM', 'SPCX', 'SPAX',
    'SPAL', 'SPCU', 'SPCH', 'SSPC', 'EWJ', 'EWT', 'EWY', 'QQQM', 'MU', 'SKHY', 'SMH', 'PSI', 'SOXX',
    'IWM', 'MTUM', 'XLY', 'XLP', 'XLE', 'XLF', 'XLV', 'XLI', 'XLB', 'XLK', 'XLC', 'XLU', 'XLRE',  
    'EWJ', 'JPXN', 'FLJP', 'DXJ', 'EWJV', 'V', 'MA', 'AXP', 'JPM', 'ACWI', 'ACWX', 'IEMG', 'EMXC', 
    'SPGI', 'MSCI', 'DIS', 'NDAQ', 'ICE', 'SCHW', 'MCO', 'EFX', 'EXPGF', 'TRU', 'VGT', 'VOX', 'VCR', 
    'VDC', 'VDE', 'VFH', 'VHT', 'VIS', 'VPU', 'VNQ', 'MCD', 'CGDV', 'VFLO', 'SCHG', 'QUAL', 'IYW', 'VTI',
    'CIBR', 'ANT')
    i = 0
    alerts = []  # List to store alert messages
    results = []  # List to store results as (ticker, closing price, change percentage, chg_pct_so_far)
    index_thresholds = load_index_alert_thresholds()
    index_alerts = []  # Alerts for tickers breaching their configured drawdown threshold

    current_date = datetime.now().strftime('%Y-%m-%d')

    for ticker in observe_list:
        try:
            daily = ak.stock_us_daily(symbol=ticker, adjust='qfq')
            # Get the latest and previous closing prices
            latest_day_data = daily.tail(1)
            latest_closing_px = latest_day_data.iat[0, 4]  # Latest closing price
            previous_closing_px = daily.iloc[-2].iat[4]    # Previous closing price

            highest_day_data = daily[daily.high == daily.high.max()]
            highest_px = highest_day_data.iat[0, 2]
            logger.info(f"{ticker}: {highest_px}")
            # Calculate change percentage
            change_percentage = ((latest_closing_px - previous_closing_px) / previous_closing_px) * 100
            chg_pct_so_far = (latest_closing_px - highest_px) / highest_px * 100
            print(f"{ticker}: {latest_closing_px}, {highest_px}, {change_percentage:.2f}, {chg_pct_so_far:.2f}")

            # Store result as a tuple
            results.append((ticker, latest_closing_px, change_percentage, chg_pct_so_far))

            # Save to DynamoDB using shared method, name is the Chinese short name
            save_stock_px_changed(
                ticker=ticker,
                name=TICKER_TO_NAME.get(ticker, ticker),  # Use Chinese name or fallback to ticker
                closing_px=latest_closing_px,
                change_percentage=change_percentage,
                chg_pct_so_far=chg_pct_so_far,
                highest_px=highest_px,
                market='US',
                date=current_date
            )

            prompt = ""
            if chg_pct_so_far <= -10:
                if chg_pct_so_far <= -20:
                    prompt = "SEVERELY ALERT: "
                else:
                    prompt = "ALERT: "
                alert_message = prompt + f"{ticker} ({latest_closing_px}, {change_percentage:.2f}%, {chg_pct_so_far:.2f}%) declined more than {chg_pct_so_far:.2f}% from the highest price: {highest_px:.2f}."
                alerts.append(alert_message)  # Store the alert message

            threshold = index_thresholds.get(ticker)
            if threshold is not None and chg_pct_so_far <= -threshold:
                index_alerts.append(
                    f"{ticker} is {abs(chg_pct_so_far):.2f}% below its all-time high "
                    f"{highest_px:.2f} (threshold {threshold:.2f}%). "
                    f"Close {latest_closing_px:.2f}, daily change {change_percentage:.2f}%."
                )
        except Exception as e:
            logger.error(f"Error processing {ticker}: {e}")
            
    """
    # Sort results by change percentage in descending order
    results.sort(key=lambda x: x[2], reverse=True)
    # Print sorted results
    ret = []
    for ticker, closing_px, change_percentage, chg_pct_so_far in results:
        #ret.append(ticker + "(" + str(closing_px) + "," + str(change_percentage) + "%)")
        ret.append(f"{ticker}({closing_px:.2f},{change_percentage:.2f}%, {chg_pct_so_far:.2f}%)")

    return "\n".join(alerts), ",".join(ret)  # Return both alerts and sorted list of tuples
    #return alerts
    """
    # Sort results by chg_pct_so_far in descending order
    results.sort(key=lambda x: x[3], reverse=True)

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
    <h2>US Stock Market Performance</h2>
    <table>
        <tr>
            <th>Ticker</th>
            <th>Closing Price</th>
            <th>Daily Change %</th>
            <th>Change from High %</th>
        </tr>
    """
    for ticker, closing_px, change_percentage, chg_pct_so_far in results:
        html_table += (
            f"<tr>"
            f"<td>{ticker}</td>"
            f"<td>${closing_px:.2f}</td>"
            f"<td>{change_percentage:.2f}%</td>"
            f"<td>{chg_pct_so_far:.2f}%</td>"
            f"</tr>"
        )
    html_table += "</table></body></html>"

    # Create plain text for alerts
    alerts_text = "\n".join(alerts) if alerts else "No alerts triggered."

    return alerts_text, html_table, index_alerts

if __name__ == "__main__":
    alerts, results, index_alerts = check_us_stock_market()

    print(alerts)
    print(results)
    print("\n".join(index_alerts))
