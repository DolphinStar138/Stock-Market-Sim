import yfinance as yf
import customtkinter as ctk
from datetime import datetime,date,time


def get_current_price(ticker):
    company = yf.Ticker(ticker)
    return round(company.fast_info.last_price,2)

def get_history(ticker,period):
    company = yf.Ticker(ticker)
    return company.history(period=period)


def get_favourite_tickers():
    fav_tickers = []
    with open ("simulator 2 GUI/favourite_ticker.txt","r") as file:
        for line in file:
            cleaned = line.strip()
            if cleaned:
                fav_tickers.append(cleaned)
    return fav_tickers

def add_favourite_ticker(ticker):
    with open ("simulator 2 GUI/favourite_ticker.txt","a") as file:
        file.write('\n'+ticker)

def remove_favourite_ticker(ticker):
    target = ticker.strip()
    tickers = [t for t in get_favourite_tickers() if t!=target]

    with open("simulator 2 GUI/favourite_ticker.txt","w") as file:
        file.write('\n'.join(tickers))

def get_holdings():
    holdings = {}
    with open('simulator 2 GUI/holdings.txt','r') as file:
        header = file.readline()
        if not header:
            return holdings
        for line in file:
            cleaned = line.strip()
            if not cleaned: #if cleaned is empty than skip this line
                continue
            content = cleaned.split(' ')
            holdings[content[0]] = content[1:]
    return holdings

def update_holdings(sell_buy,ticker,quantity,current_bal,current_price):
    bal = current_bal
    holdings = get_holdings()
    current_amount = 0
    if sell_buy not in ('s','b'):
        return (bal,f'Invalid Action: {sell_buy}')
    if current_price <= 0:
        return (bal,f'Invalid current price {current_price}')
    if quantity <= 0:
        return (bal,f'Invalid Quantity {quantity}')

    if ticker not in holdings:
        if sell_buy == 's':
            return (bal,f'No stock in {ticker} to sell')
        elif sell_buy == 'b':
            if quantity*current_price>bal:
                max_shares = bal//current_price
                return (bal,f'You can only buy {max_shares} stocks of {ticker}')
            else:
                holdings[ticker] = [str(quantity),str(current_price),str(round(quantity*current_price,2))]
                bal -= round(current_price*quantity,2)
    else:
        current_amount = float(holdings[ticker][0])
        if sell_buy == 's':
            if quantity>current_amount:
                return (
                    bal,
                    f'Not enough stocks of {ticker} to sell {quantity}.'
                    f'You currently only have {current_amount} stocks of {ticker}'
                )
            elif quantity==current_amount:
                bal += round(current_price*quantity,2)
                del holdings[ticker]
            else:
                holdings[ticker][0] = str(round(float(holdings[ticker][0]) -quantity,2))
                holdings[ticker][2] = str(round(float(holdings[ticker][2])-quantity*current_price,2))
                holdings[ticker][1] = str(round(float(holdings[ticker][2]) / float(holdings[ticker][0]), 2))
                bal += round(current_price*quantity,2)
        if sell_buy == 'b':
            if quantity*current_price>bal:
                max_shares = bal//current_price
                return (bal,f'You can only buy {max_shares} stocks of {ticker}')
            else:
                holdings[ticker][0] = str(round(float(holdings[ticker][0]) + quantity,2))
                holdings[ticker][2] = str(round(float(holdings[ticker][2]) + round(quantity*current_price,2),2))
                holdings[ticker][1] = str(round(float(holdings[ticker][2]) / float(holdings[ticker][0]), 2))
                bal -= round(current_price*quantity,2)
    #save to holdings.txt
    lines = ['Ticker Shares Avg-Cost Total-Cost']
    for sym,values in holdings.items(): #sym is another keyword for ticker, bc i cant reuse ticker
        shares = float(values[0])
        if shares>0:
            avg_cost = float(values[1])
            total_cost = float(values[2])
            lines.append(f"{sym} {shares} {avg_cost:.2f} {total_cost:.2f}")
    with open('simulator 2 GUI/holdings.txt','w') as file:
        file.write('\n'.join(lines))
    return (bal,True)
    
def new_transaction(ticker,quantity,sell_buy,current_bal):
    bal = current_bal
    price = round(get_current_price(ticker),2)
    #get the time and date
    now = datetime.now()
    formatted_datetime = now.strftime("%Y-%m-%d %H:%M:%S")

    #get price
    
    bal, status = update_holdings(sell_buy,ticker,quantity,bal,price)
    if status != True:
        print(status)
        return round(bal,2)

    current_highest = 0
    with open('simulator 2 GUI/transactions.txt', 'r') as file:
        lines = file.read().splitlines()
        for line in lines[1:]:
            if not line.strip(): #if line is empty, skip this line and go to next one
                continue
            content = line.split(" ")
            if content[0] == sell_buy:
                current_highest = max(current_highest,int(content[1]))

    #format: (Transaction-ID(S 1,B 1) Date(2026-12-10) Time Ticker Price Number-of-Shares)
    with open('simulator 2 GUI/transactions.txt','a') as file:
        to_write = f'\n{sell_buy} {current_highest+1} {formatted_datetime} {ticker} {price} {quantity}'
        #sell_buy,current_highest+1,formatted_datetime,ticker,price,quantity
        file.write(to_write)
    return round(bal,2)



current_bal = 1000 #USD
#print(get_favourite_tickers())
#remove_favourite_ticker('^DJI')
#print(get_holdings())
#add_favourite_ticker('^DJI')
#current_bal = new_transaction('AAPL',2,'b',current_bal)
#print('Current balance:',current_bal)

ctk.set_appearance_mode("system")
ctk.set_default_color_theme("blue")

app = ctk.CTk()
app.title("Stock Market Simulator GUI")
app.geometry("900x720")

#def submit():
#    label.configure(text=f"Hello, {entry.get() or 'there'}!")

#label = ctk.CTkLabel(app, text="Enter your name:")
#label.pack(pady=(20, 6))

#entry = ctk.CTkEntry(app, placeholder_text="Type here...")
#entry.pack(pady=6)

#button = ctk.CTkButton(app, text="Submit", command=submit, corner_radius=8)
#button.pack(pady=12)

app.mainloop()