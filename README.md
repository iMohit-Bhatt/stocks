# Auto-Trader

A simple and lightweight Python-based script to automate your stock trading strategies.

---

## Features

- Automates stock trading logic
- Beginner-friendly and easy to set up
- Uses a virtual environment for clean dependencies

---

## Getting Started

Follow the steps below to set up and run the project:

### 1. Clone the Repository

```bash
git clone https://github.com/your-username/auto-trader.git
cd auto-trader
```

### 2. Create a Virtual Environment

```bash
python3 -m venv venv
```

### 3. Activate the Virtual Environment

#### On macOS/Linux:

```bash
source venv/bin/activate
```

#### On Windows:

```bash
venv\Scripts\activate
```

### 4. Install Required Packages

```bash
pip install -r requirements.txt
```

### 5. Run the Script

```bash
python3 stocks.py
```

---

## Requirements

- Python 3.7 or higher
- Packages listed in `requirements.txt`

---

## Contributing

Contributions are welcome! Feel free to fork the repo, make changes, and submit a pull request.

---

## License

This project is licensed under the MIT License.


## LOGS

```bash
python view_logs.py trades     # All trade placements
python view_logs.py targets    # Profit target hits
python view_logs.py stoploss   # Stop-loss executions
python view_logs.py rejected   # Rejected trades
```