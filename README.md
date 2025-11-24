# My Finanace app

## register page
### UI 
- input for name 
- input for password
- input for password again
- button to submit
### backend
- receive username / password from the form
- hash the password
- save them to the users table 

## login 
### UI 
- input for name
- input for password
- button for submit

### backend 
- receive username / password from the form
- hash the password
- compare the hashes
- if logged in correctly go to positions page
- else go to error page (login)

## positions page
### UI
- username
- cash
- cash + stocks
- list
    - radio button
    - symbol
    - quantity
    - initial cost
    - profit
- sell button (disabled when not selecting any radio buttons)
- buy button (disabled when not selecting any radio buttons)
- link to go to quote page (add menu later)


backend


## quote page 
### UI
- table of stocks
    - radio button
    - symbol
    - price
- buy button (disabled when not selecting any radio buttons)
- back

backend


## buy page
### UI
- cash
- read only symbol input box
- read only price input box
- quantity input
- place order
- back

### backend
- receive symbol, price, and quantity from form
- check if cash is enough (and subtract it)
- insert data into database and into history
- update cost if needed
- go back to position page

## sell page
### UI
- cash
- cash after selling (automatically changes based on quantity)
- read only symbol input box
- read only price input box
- quantity input with a maximum value and minimum value
- place order
- back

### backend
- recieve symbol, price, qty
- make sure qty is less than maximum and more than 0
- add cash
- subtract stocks and put transaction into history

## transaction page
### UI
- table
    - symbol
    - action
    - cost
    - sell price
    - qty
    - gain or loss

backend

## funding
### UI
- cash
- input for funding
- submit button

### backend
- add money
- go back to positions page

## user profile
### UI
- Username
- Input for current password
- Input for new password
- Input for new password again
- button to submit

### backend
- recieve username and new password
- hash current password and compare
- hash new password and put into database
- go to positions page

## menu bar
- Positions
- Quote
- Transactions
- Funding
- user profile

# DB script
```Create table positions (id Integer primary key autoincrement not null, symbol TExt not null, qty integer not null, cost float not null, user_id integer not null);```

