import requests

# just for tryout purposes - fetching btc prices
# first try using conky widget on pop os as a background widget on my desktop
# you have to make it executable: chmod +x selfmade_widget_try.py
# make a conky config (.conkyrc) -> look at my config to see how the config is being made
def get_data():
    try:
        price = requests.get("https://api.coinbase.com/v2/prices/BTC-USD/spot").json()
        btc_value = float(price['data']['amount'])
        temp = 22
        output = f"BTC: {btc_value:,.2f} | Temp:{temp}°C"
        print(output)
    except Exception as e:
        print(f"Error: {e}")


if __name__ == "__main__":
    get_data()