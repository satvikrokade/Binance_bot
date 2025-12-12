# Binance Futures Testnet Bot

## Overview
This project is a CLI-based trading bot for Binance **USDT-M Futures Testnet**. It supports:
- Market orders
- Limit orders
- Stop-Limit orders (simple STOP -> LIMIT usage)
- Simple OCO (monitor-and-cancel pattern)
- TWAP strategy (splits large order across time slices)

The project logs all API requests/responses/errors to `bot.log`.

This project structure and requirements match the assignment guidance. See the assignment PDF for evaluation criteria. :contentReference[oaicite:1]{index=1}

## Install
1. Clone repo / unzip.
2. Create a Python venv (recommended).
3. Install dependencies:
```bash
pip install -r requirements.txt
