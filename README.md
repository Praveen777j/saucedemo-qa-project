# SauceDemo QA Testing Project

Manual, automation and API testing of the demo shopping site https://www.saucedemo.com

## What I did
- Wrote 30 test cases (login, logout, products, cart, checkout, special users)
- Ran 6 test cases manually: 5 passed, 1 failed
- Automated 10 test cases with Selenium and Python (all 10 pass)
- Tested 3 APIs in Postman with automatic checks: GET, POST and a negative test (404)
- Logged 1 bug in Jira: product images do not match product names for problem_user

## Tools
Python, Selenium, Postman, Jira, Excel, GitHub

## Files
- `SauceDemo_Test_Cases.xlsx`: test cases and manual results
- `test_login.py`, `test_batch2.py`, `test_batch3.py`: Selenium automation scripts
- Postman collection (.json): API tests

## How to run the automation
1. Install Python and Chrome
2. Run `pip install selenium`
3. Run `python test_login.py`, then `python test_batch2.py`, then `python test_batch3.py`

## Bug found
**Product images do not match product names (problem_user)**
- Steps: open saucedemo.com, login as problem_user / secret_sauce, look at the Products page
- Expected: each product shows its own correct image
- Actual: product images are different from the product names
