# Ledger • Python adoption example

Post a nonnegative integer amount to a temporary ledger. Invalid input
returns HTTP 422 without changing the balance. This is a demonstration
with synthetic data and no persistent financial records.

Run `python3 app.py` in one terminal, then `python3 check.py -v` in another.
Try a deposit and an invalid entry.

```sh
curl -i -d '{"amount":7}' http://127.0.0.1:8765/entries
curl -i -d '{"amount":-1}' http://127.0.0.1:8765/entries
curl http://127.0.0.1:8765/balance
```

The balance stays at 7. Stop the server with Ctrl+C. Restarting clears it.
The app owns its code, checks and synthetic configuration. A separate
central runner consumes the pinned app commit. This repository has no
deployment permissions or enterprise credentials.

## Review the balance sequence

On a fresh server, run `python3 check.py -v Checks.test_regression`.

| Amount | Expected HTTP status | Balance |
| ---: | ---: | ---: |
| 7 | 201 | 7 |
| -1 | 422 | 7 |
| 0 | 201 | 7 |
| 5 | 201 | 12 |

Each step checks the posting response and reads the balance again.
The test uses the starting balance as its baseline, so it also runs
after other checks. It adds 12 to the temporary ledger.
