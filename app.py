import os

from cs50 import SQL
from flask import Flask, flash, redirect, render_template, request, session
from flask_session import Session
from werkzeug.security import check_password_hash, generate_password_hash
#from twelvedata import TDClient
#import pandas as pd
import random

from helpers import apology, login_required, lookup, usd

# Configure application
app = Flask(__name__)

# Custom filter
app.jinja_env.filters["usd"] = usd

# Configure session to use filesystem (instead of signed cookies)
app.config["SESSION_PERMANENT"] = False
app.config["SESSION_TYPE"] = "filesystem"
Session(app)

# Configure CS50 Library to use SQLite database
db = SQL("sqlite:///finance.db")

# td = TDClient(apikey="2235ccaca9bd41829a0db2e08b5183a3")

symbols = ["AAPL", "MSFT", "NTDOY", "GOOG", "TSLA", "RBLX", "MCD", "META", "COST", "KO", "MA", "SONY", "F", "AMZN", "TM", "WMT", "SSNLF", "NFLX", "KMB", "LVMUY", "NIKE", "DOL", "HD", "ADBE"]

def rand_price(lo=90, hi=999):
    return round(random.uniform(lo, hi), 2)

data_frames = []

# q = td.quote(symbol=symbols)
# price = td.price(symbol=symbols).as_json()


# Combine all quotes into a single DataFrame
# print(price)

@app.after_request
def after_request(response):
    """Ensure responses aren't cached"""
    response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
    response.headers["Expires"] = 0
    response.headers["Pragma"] = "no-cache"
    return response


@app.route("/")
@login_required
def index():
    username = session.get("user_id")
    rows = db.execute("SELECT cash, id FROM users WHERE username = ?", username)
    cash = round((rows[0]["cash"] if rows else 0), 2)
    db.execute("UPDATE users SET cash = ? WHERE username = ?", cash, username)
    Uid = rows[0]["id"] if rows else 0
    positions = db.execute("Select * from positions where user_id = ?", Uid)
    print("handsome")

    prices = {sym: rand_price() for sym in symbols}
    totalprofit = 0

    for position in positions:
        price = rand_price()
        cost = position["cost"]
        sym = position["symbol"]
        qty = position["qty"]
        print(f"THE QUANTITY IS {qty}")
        id = position["id"]

        if qty == 0:
            db.execute("DELETE FROM positions WHERE id = ?", id)

        position["profit"] = round((price - cost) * qty, 2)
        totalprofit += position["profit"]
        forUpdateDb = round((price - cost) * qty, 2)
        db.execute("UPDATE positions SET profit = ? WHERE symbol = ? AND user_id = ?", forUpdateDb, sym, Uid)
        # clean_prices = {symbol: float(info["price"]) for symbol, info in price.items()}
        # print(clean_prices)

        # profit = round((clean_prices[sym] - cost) * qty, 2)
        # print(sym, profit)
        # db.execute("UPDATE positions SET profit = ? WHERE symbol = ? AND user_id = ?", profit, sym, Uid)
    totalAfterSellAll = round((totalprofit + cash), 2)
    return render_template("positions.html", username=username, cash=cash, positions=positions, after=totalAfterSellAll)

    """Show portfolio of stocks"""
    #return apology("TODO")


@app.route("/buy", methods=["GET", "POST"])
@login_required
def buy():
    """Buy shares of stock"""

    if request.method == "POST":

        symbol = request.form["symbol"]
        ran = rand_price()
        print(f"SYMBOL IS {symbol}")
        username = session.get("user_id")
        rows = db.execute("SELECT cash, id FROM users WHERE username = ?", username)
        cash = rows[0]["cash"] if rows else 0
        Uid = rows[0]["id"] if rows else 0

        otherRows = db.execute("SELECT id, qty, cost, profit FROM positions WHERE user_id = ? and symbol = ?", Uid, symbol)
        qty = otherRows[0]["qty"] if otherRows else 0
        print(qty)
        cost = otherRows[0]["cost"] if otherRows else 0
        id = otherRows[0]["id"] if otherRows else 0

        return render_template("buy.html", cash=cash, symbol=symbol, price=ran, qty=qty, cost=cost, id=id)

    return apology("TODO")

@app.route("/login", methods=["GET", "POST"])
def login():
    """Log user in"""

    # Forget any user_id
    session.clear()

    # User reached route via POST (as by submitting a form via POST)
    if request.method == "POST":
        # Ensure username was submitted
        if not request.form.get("username"):
            return apology("must provide username", 403)

        # Ensure password was submitted
        elif not request.form.get("password"):
            return apology("must provide password", 403)

        # Query database for username
        rows = db.execute(
            "SELECT * FROM users WHERE username = ?", request.form.get("username")
        )

        # Ensure username exists and password is correct
        if len(rows) != 1 or not check_password_hash(
            rows[0]["hash"], request.form.get("password")
        ):
            return apology("invalid username and/or password", 403)

        # Remember which user has logged in
        session["user_id"] = request.form.get("username")

        # Redirect user to home page
        return redirect("/")

    # User reached route via GET (as by clicking a link or via redirect)
    else:
        return render_template("login.html")


@app.route("/logout")
def logout():
    """Log user out"""

    # Forget any user_id
    session.clear()

    # Redirect user to login form
    return redirect("/")

@app.route("/register", methods=["GET", "POST"])
def register():
    """Register user"""

    print("request.method:", request.method)
    if request.method == "POST":
        print("abc1")
        username = request.form.get("username")
        lowered = username.lower()
        trimmed = lowered.strip()
        pw1 = request.form.get("password")
        hash1 = generate_password_hash(pw1)
        print(hash1)
        try:
            db.execute("INSERT INTO users (username, hash) VALUES (?, ?)", trimmed, hash1)
        except (ValueError, RuntimeError) as e:
            if "UNIQUE constraint failed" in str(e):
                return apology("Username already taken", 400)
            raise
        #something about login
        session["user_id"] = username
        return redirect("/")

    else:

        return render_template("register.html")

    


@app.route("/sell", methods=["GET", "POST"])
@login_required
def sell():
    """Sell shares of stock"""

    if request.method == "POST":

        symbol = request.form["symbol"]
        print(f"SYMBOL IS {symbol}")
        username = session.get("user_id")
        rows = db.execute("SELECT cash, id FROM users WHERE username = ?", username)
        cash = rows[0]["cash"] if rows else 0
        Uid = rows[0]["id"] if rows else 0

        otherRows = db.execute("SELECT id, qty, cost, profit FROM positions WHERE user_id = ? and symbol = ?", Uid, symbol)
        qty = otherRows[0]["qty"] if otherRows else 0
        print(qty)
        cost = otherRows[0]["cost"] if otherRows else 0
        profit = otherRows[0]["profit"] if otherRows else 0
        id = otherRows[0]["id"] if otherRows else 0

        totalAfterStock = round((profit + cash),2)

        return render_template("sell.html", cash=cash, qty=qty, cost=cost, profit=profit, symbol=symbol, Combined=totalAfterStock, id=id)

    return apology("TODO")

@app.route("/sellComplete", methods=["GET", "POST"])
@login_required
def complete():
    #something something something

    if request.method == "POST":
        print(dict(request.form))

        name = request.form.get("symbol")
        num = request.form.get("number", type=int)
        print(num)
        ifSoldAll = request.form.get("profit")
        print(ifSoldAll)
        All = request.form.get("total")
        Id = request.form.get("id")
        cost = request.form.get("cost")
        intcost = float(cost)

        if num is None or ifSoldAll is None or All is None:
            print("no")

        num2 = int(num)
        ifSoldAll = float(ifSoldAll)
        All = float(All)
        if All == 0:
            print("all is 0")
        Individual = ifSoldAll / All
        Total = Individual * num2
        LeftOver = All - num2
        BeforeProfitGain = intcost * num2
        ForUpdateHistory = Individual + intcost

        username = session.get("user_id")
        rows = db.execute("SELECT cash, id FROM users WHERE username = ?", username)
        cash = rows[0]["cash"] if rows else 0
        Uid = rows[0]["id"] if rows else 0
        ForUpdate = cash + Total + BeforeProfitGain

        db.execute("INSERT INTO transactions (user_id, symbol, action, cost, sell_price, qty, profit) VALUES (?, ?, ?, ?, ?, ?, ?)", Uid, name, 'SELL', intcost, ForUpdateHistory, num2, Total)

        db.execute("UPDATE users SET cash = ? WHERE id = ?", ForUpdate, Uid)
        db.execute("UPDATE positions SET qty = ? WHERE id = ?", LeftOver, Id)


        return render_template("finishSell.html", name=name, cash=ForUpdate, leftovers=LeftOver)

@app.route("/buyComplete", methods=["GET", "POST"])
@login_required
def completeBuy():
    if request.method == "POST":
        name = request.form.get("symbol", type=str)
        num = request.form.get("number", type=int)
        priceBoughtAt = request.form.get("price", type=float)

        rows = db.execute("SELECT cash, id FROM users WHERE username = ?", session.get("user_id"))
        cash = rows[0]["cash"]; Uid = rows[0]["id"]

        pos = db.execute("SELECT id, qty, cost FROM positions WHERE user_id = ? AND symbol = ?", Uid, name)
        before = pos[0]["qty"] if pos else 0
        newQty = before + num

        if before == 0:
            newCost = round(priceBoughtAt, 2)
            db.execute(
                "INSERT INTO positions (symbol, qty, cost, user_id, profit) VALUES (?, ?, ?, ?, 0)",
                name, newQty, newCost, Uid
            )
        else:
            oldCost = float(pos[0]["cost"])
            newCost = round(((before * oldCost) + (num * priceBoughtAt)) / newQty, 2)
            db.execute(
                "UPDATE positions SET qty = ?, cost = ? WHERE id = ? AND symbol = ?",
                newQty, newCost, pos[0]["id"], name
            )

        newCash = cash - num * priceBoughtAt

        db.execute("INSERT INTO transactions (user_id, symbol, action, cost, sell_price, qty, profit) VALUES (?, ?, ?, ?, ?, ?, ?)", Uid, name, 'BUY', priceBoughtAt, None, num, None)

        db.execute("UPDATE users SET cash = ? WHERE id = ?", newCash, Uid)

        return render_template("finishbuy.html", name=name, cash=newCash, leftovers=newQty)

    return apology("TODO")
    

@app.route("/quote", methods=["GET", "POST"])
@login_required
def quote():

    if request.method == "GET":
        quotes = {s: rand_price() for s in symbols}
        user = session.get("user_id")
        rows = db.execute("SELECT cash FROM users WHERE username = ?", user)
        cash = rows[0]["cash"]
        
        return render_template("quote.html", listQuote=symbols, price_map=quotes, username=user, cash=cash)
    else:
        return apology("TODO")
    

@app.route("/buyFromZero", methods=["GET", "POST"])
@login_required
def buyFromZero():
    """Buy shares of stock"""

    if request.method == "POST":

        symbol = request.form.get("symbol")
        ran = request.form.get("price", type=float)
        username = session.get("user_id")
        rows = db.execute("SELECT cash, id FROM users WHERE username = ?", username)
        cash = rows[0]["cash"] if rows else 0
        Uid = rows[0]["id"] if rows else 0

        otherRows = db.execute("SELECT id, qty, profit, cost FROM positions WHERE user_id = ? and symbol = ?", Uid, symbol)
        qty = otherRows[0]["qty"] if otherRows else 0
        print(qty)
        id = otherRows[0]["id"] if otherRows else 0

        if qty > 0:
            cost = otherRows[0]["cost"] if otherRows else 0
            return render_template("buyFromZero.html", cash=cash, symbol=symbol, price=ran, qty=qty, id=id, cost=cost)
        else:
            return render_template("buyFromZero.html", cash=cash, symbol=symbol, price=ran, qty=qty, id=id, cost=0)
        

        

    return apology("TODO")

@app.route("/buyFromDropdown", methods=["GET", "POST"])
@login_required
def buyfromdropdown():
    """Buy shares of stock"""

    if request.method == "GET":
        rowthing = db.execute("SELECT id, cash FROM users WHERE username = ?", session["user_id"])
        Uid = rowthing[0]["id"] if rowthing else 0
        cash = rowthing[0]["cash"] if rowthing else 0
        quotes = {s: rand_price() for s in symbols}
        positions = db.execute("Select * from positions where user_id = ?", Uid)

        return render_template("buyfromdropdown.html", cash=cash, positions=positions, quotes=quotes, symbols=symbols)
     
        

        

    return apology("TODO")

@app.route("/funding", methods=["GET", "POST"])
@login_required
def fund():
    if request.method == "GET":
        rowthing = db.execute("SELECT cash FROM users WHERE username = ?", session["user_id"])
        cash = rowthing[0]["cash"] if rowthing else 0
        return render_template("funding.html", cash=cash)
    else:
        rowthing = db.execute("SELECT cash FROM users WHERE username = ?", session["user_id"])
        cash = rowthing[0]["cash"] if rowthing else 0
        addAmount = float(request.form.get("added"))
        newCash = addAmount + cash
        db.execute("UPDATE users SET cash = ? WHERE username = ?", newCash, session["user_id"])
        return render_template("fundComplete.html", cash=newCash)
    
@app.route("/history", methods=["GET"])
@login_required
def history():
    rowthing = db.execute("SELECT id FROM users WHERE username = ?", session["user_id"])
    id = rowthing[0]["id"] if rowthing else 0
    historyTable = db.execute("SELECT * FROM transactions WHERE user_id = ?", id)
    return render_template("history.html", transactions=historyTable)

@app.route("/profile", methods=["GET", "POST"])
@login_required
def profiling():

    if request.method == "POST":

        rowthing = db.execute("SELECT id, hash FROM users WHERE username = ?", session["user_id"])
        id = rowthing[0]["id"] if rowthing else 0

        old = request.form.get("oldPass")
        if not rowthing or not check_password_hash(rowthing[0]["hash"], old):
            return apology("current password is wrong", 400)
        pwNew = request.form.get("newPass1")
        hash1 = generate_password_hash(pwNew)
        print(hash1)


        db.execute("UPDATE users SET hash = ? WHERE id = ?", hash1, id)
        return redirect("/")
    else:

        return render_template("profile.html", user=session["user_id"])