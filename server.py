"""
Optional Python fallback HTTP server for running the Java Banking Management System
web dashboard locally on machines where a Java JDK is not yet installed.
Mirrors the exact REST API and OOP account rules of com.banking.BankWebServer.
"""

from __future__ import annotations

import json
import os
import uuid
from datetime import datetime, timedelta
from http import HTTPStatus
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any

ROOT_DIR = Path(__file__).resolve().parent
FRONTEND_DIR = ROOT_DIR / "frontend"
DATA_DIR = ROOT_DIR / "data"
STATE_FILE = DATA_DIR / "demo-state.json"
PORT = int(os.environ.get("PORT", "8080"))


def round_two(value: float) -> float:
    return round(float(value), 2)


def build_seed_state() -> dict[str, Any]:
    now = datetime.now()

    def iso_offset(months_ago: int = 0, day: int | None = None, days_ago: int = 0, hour: int = 12, minute: int = 0) -> str:
        dt = now - timedelta(days=days_ago)
        if months_ago > 0:
            year = dt.year
            month = dt.month - months_ago
            while month <= 0:
                month += 12
                year -= 1
            safe_day = min(day or dt.day, 28)
            dt = dt.replace(year=year, month=month, day=safe_day, hour=hour, minute=minute, second=0, microsecond=0)
        else:
            dt = dt.replace(hour=hour, minute=minute, second=0, microsecond=0)
        return dt.isoformat(timespec="seconds")

    savings_txs = [
        {"id": "SEED001", "date": iso_offset(2, 4, 0, 10, 15), "type": "DEPOSIT", "amount": 4500.0, "category": "Salary", "note": "Monthly demo stipend credit"},
        {"id": "SEED002", "date": iso_offset(2, 11, 0, 13, 30), "type": "WITHDRAWAL", "amount": 1250.0, "category": "Food", "note": "Groceries & campus lunch"},
        {"id": "SEED003", "date": iso_offset(2, 19, 0, 18, 5), "type": "WITHDRAWAL", "amount": 1800.0, "category": "Bills", "note": "Mobile & broadband bill"},
        {"id": "SEED004", "date": iso_offset(1, 3, 0, 9, 45), "type": "DEPOSIT", "amount": 6000.0, "category": "Salary", "note": "Internship demo stipend"},
        {"id": "SEED005", "date": iso_offset(1, 9, 0, 16, 20), "type": "WITHDRAWAL", "amount": 1450.0, "category": "Travel", "note": "Metro & weekend bus pass"},
        {"id": "SEED006", "date": iso_offset(1, 16, 0, 20, 10), "type": "WITHDRAWAL", "amount": 2100.0, "category": "Shopping", "note": "Books & desk lamp"},
        {"id": "SEED007", "date": iso_offset(1, 24, 0, 12, 0), "type": "WITHDRAWAL", "amount": 950.0, "category": "Food", "note": "Team coffee & snacks"},
        {"id": "SEED008", "date": iso_offset(0, None, 4, 11, 10), "type": "DEPOSIT", "amount": 2500.0, "category": "Allowance", "note": "Project milestone bonus (demo)"},
        {"id": "SEED009", "date": iso_offset(0, None, 2, 14, 40), "type": "WITHDRAWAL", "amount": 850.0, "category": "Food", "note": "Dinner with study group"},
        {"id": "SEED010", "date": iso_offset(0, None, 1, 17, 25), "type": "WITHDRAWAL", "amount": 1100.0, "category": "Bills", "note": "Electricity share (demo)"},
    ]

    savings_balance = 5000.0
    for tx in savings_txs:
        if tx["type"] == "DEPOSIT":
            savings_balance = round_two(savings_balance + tx["amount"])
        else:
            savings_balance = round_two(savings_balance - tx["amount"])
        tx["balanceAfter"] = savings_balance
        tx["monthKey"] = tx["date"][:7]

    current_txs = [
        {"id": "CUR001", "date": iso_offset(1, 6, 0, 11, 0), "type": "DEPOSIT", "amount": 7500.0, "category": "Freelance", "note": "Demo UI prototype payout"},
        {"id": "CUR002", "date": iso_offset(1, 18, 0, 15, 45), "type": "WITHDRAWAL", "amount": 3200.0, "category": "Bills", "note": "Cloud sandbox & domain (demo)"},
        {"id": "CUR003", "date": iso_offset(0, None, 3, 10, 30), "type": "WITHDRAWAL", "amount": 1900.0, "category": "Travel", "note": "Workshop travel ticket"},
    ]
    current_balance = 8000.0
    for tx in current_txs:
        if tx["type"] == "DEPOSIT":
            current_balance = round_two(current_balance + tx["amount"])
        else:
            current_balance = round_two(current_balance - tx["amount"])
        tx["balanceAfter"] = current_balance
        tx["monthKey"] = tx["date"][:7]

    return {
        "activeAccountId": "savings-demo",
        "accounts": {
            "savings-demo": {
                "id": "savings-demo",
                "holderName": "Aarav Sharma (Demo)",
                "accountType": "Savings Account",
                "maskedAccountNumber": "XXXX-XXXX-4821",
                "balance": savings_balance,
                "minimumBalance": 1000.0,
                "overdraftLimit": 0.0,
                "rulesSummary": "Minimum balance ₹1000.00 required • 4.0% simulated annual interest",
                "savingsGoal": {
                    "name": "Save ₹10,000 (Demo Goal)",
                    "targetAmount": 10000.0,
                    "savedAmount": 6500.0,
                    "demoGoal": True,
                },
                "transactions": savings_txs,
            },
            "current-demo": {
                "id": "current-demo",
                "holderName": "Aarav Sharma (Demo)",
                "accountType": "Current Account",
                "maskedAccountNumber": "XXXX-XXXX-9034",
                "balance": current_balance,
                "minimumBalance": 0.0,
                "overdraftLimit": 5000.0,
                "rulesSummary": "No minimum balance • ₹5000.00 fictional overdraft buffer",
                "savingsGoal": {
                    "name": "Equipment Buffer (Demo Goal)",
                    "targetAmount": 15000.0,
                    "savedAmount": 7500.0,
                    "demoGoal": True,
                },
                "transactions": current_txs,
            },
        },
    }


def load_state() -> dict[str, Any]:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    if STATE_FILE.exists():
        try:
            with STATE_FILE.open("r", encoding="utf-8") as fh:
                return json.load(fh)
        except Exception:
            pass
    seed = build_seed_state()
    save_state(seed)
    return seed


def save_state(state: dict[str, Any]) -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    with STATE_FILE.open("w", encoding="utf-8") as fh:
        json.dump(state, fh, indent=2)


def available_withdrawal_limit(acc: dict[str, Any]) -> float:
    if acc["accountType"] == "Savings Account":
        return max(0.0, round_two(acc["balance"] - acc["minimumBalance"]))
    return max(0.0, round_two(acc["balance"] + acc["overdraftLimit"]))


def serialize_api_response(state: dict[str, Any], message: str) -> dict[str, Any]:
    active = state["accounts"][state["activeAccountId"]]
    txs = active["transactions"]
    total_deposits = round_two(sum(t["amount"] for t in txs if t["type"] == "DEPOSIT"))
    total_withdrawals = round_two(sum(t["amount"] for t in txs if t["type"] == "WITHDRAWAL"))

    spending: dict[str, float] = {}
    monthly: dict[str, dict[str, float]] = {}
    for t in txs:
        mk = t["monthKey"]
        if mk not in monthly:
            monthly[mk] = {"month": mk, "deposits": 0.0, "withdrawals": 0.0}
        if t["type"] == "DEPOSIT":
            monthly[mk]["deposits"] = round_two(monthly[mk]["deposits"] + t["amount"])
        else:
            monthly[mk]["withdrawals"] = round_two(monthly[mk]["withdrawals"] + t["amount"])
            cat = t["category"]
            spending[cat] = round_two(spending.get(cat, 0.0) + t["amount"])

    goal = active["savingsGoal"]
    target = goal["targetAmount"]
    progress = min(100.0, round_two((goal["savedAmount"] / target) * 100.0)) if target > 0 else 0.0

    account_list = []
    for acc in state["accounts"].values():
        account_list.append({
            "id": acc["id"],
            "holderName": acc["holderName"],
            "accountType": acc["accountType"],
            "maskedAccountNumber": acc["maskedAccountNumber"],
            "balance": acc["balance"],
            "availableWithdrawalLimit": available_withdrawal_limit(acc),
            "rulesSummary": acc["rulesSummary"],
        })

    return {
        "demoMode": True,
        "runtime": "Python Fallback Server (Local Demo)",
        "message": message,
        "activeAccount": {
            "id": active["id"],
            "holderName": active["holderName"],
            "accountType": active["accountType"],
            "maskedAccountNumber": active["maskedAccountNumber"],
            "balance": active["balance"],
            "availableWithdrawalLimit": available_withdrawal_limit(active),
            "minimumBalance": active["minimumBalance"],
            "overdraftLimit": active["overdraftLimit"],
            "rulesSummary": active["rulesSummary"],
            "totalDeposits": total_deposits,
            "totalWithdrawals": total_withdrawals,
            "transactionCount": len(txs),
        },
        "accounts": account_list,
        "savingsGoal": {
            "name": goal["name"],
            "targetAmount": target,
            "savedAmount": goal["savedAmount"],
            "progressPercent": progress,
            "achieved": goal["savedAmount"] >= target,
            "demoGoal": True,
        },
        "transactions": list(reversed(txs)),
        "spendingByCategory": spending,
        "monthlySummary": [monthly[k] for k in sorted(monthly.keys())],
    }


STATE = load_state()


class BankingHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args: Any, **kwargs: Any) -> None:
        super().__init__(*args, directory=str(FRONTEND_DIR), **kwargs)

    def end_headers(self) -> None:
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        super().end_headers()

    def do_OPTIONS(self) -> None:
        self.send_response(HTTPStatus.NO_CONTENT)
        self.end_headers()

    def do_GET(self) -> None:
        if self.path == "/api/state":
            self._send_json(HTTPStatus.OK, serialize_api_response(STATE, "Demo state loaded."))
            return
        super().do_GET()

    def do_POST(self) -> None:
        global STATE
        body = self._read_json_body()
        if body is None:
            self._send_json(HTTPStatus.BAD_REQUEST, {"error": "Invalid JSON body.", "demoMode": True})
            return

        active = STATE["accounts"][STATE["activeAccountId"]]

        if self.path == "/api/deposit":
            try:
                amount = float(body.get("amount", 0))
            except (TypeError, ValueError):
                amount = 0.0
            if amount <= 0:
                self._send_json(HTTPStatus.BAD_REQUEST, {"error": "Deposit amount must be a positive number.", "demoMode": True})
                return
            amount = round_two(amount)
            category = str(body.get("category") or "Deposit").strip() or "Deposit"
            note = str(body.get("note") or "Demo deposit").strip() or "Demo deposit"
            active["balance"] = round_two(active["balance"] + amount)
            now_iso = datetime.now().isoformat(timespec="seconds")
            active["transactions"].append({
                "id": uuid.uuid4().hex[:8].upper(),
                "date": now_iso,
                "monthKey": now_iso[:7],
                "type": "DEPOSIT",
                "amount": amount,
                "category": category,
                "note": note,
                "balanceAfter": active["balance"],
            })
            active["savingsGoal"]["savedAmount"] = round_two(active["savingsGoal"]["savedAmount"] + amount)
            save_state(STATE)
            self._send_json(HTTPStatus.OK, serialize_api_response(STATE, f"Deposited ₹{amount:.2f} into {active['accountType']} (Demo Mode)."))
            return

        if self.path == "/api/withdraw":
            try:
                amount = float(body.get("amount", 0))
            except (TypeError, ValueError):
                amount = 0.0
            if amount <= 0:
                self._send_json(HTTPStatus.BAD_REQUEST, {"error": "Withdrawal amount must be a positive number.", "demoMode": True})
                return
            amount = round_two(amount)
            limit = available_withdrawal_limit(active)
            if amount > limit:
                if active["accountType"] == "Savings Account":
                    msg = f"Savings Account requires a ₹{active['minimumBalance']:.2f} minimum balance. Maximum withdrawable right now is ₹{limit:.2f}."
                else:
                    msg = f"Withdrawal exceeds Current Account balance plus ₹{active['overdraftLimit']:.2f} demo overdraft limit. Available: ₹{limit:.2f}."
                self._send_json(HTTPStatus.BAD_REQUEST, {"error": msg, "demoMode": True})
                return
            category = str(body.get("category") or "General").strip() or "General"
            note = str(body.get("note") or "Demo withdrawal").strip() or "Demo withdrawal"
            active["balance"] = round_two(active["balance"] - amount)
            now_iso = datetime.now().isoformat(timespec="seconds")
            active["transactions"].append({
                "id": uuid.uuid4().hex[:8].upper(),
                "date": now_iso,
                "monthKey": now_iso[:7],
                "type": "WITHDRAWAL",
                "amount": amount,
                "category": category,
                "note": note,
                "balanceAfter": active["balance"],
            })
            save_state(STATE)
            self._send_json(HTTPStatus.OK, serialize_api_response(STATE, f"Withdrew ₹{amount:.2f} from {active['accountType']} (Demo Mode)."))
            return

        if self.path == "/api/goal":
            name = str(body.get("name") or "").strip() or active["savingsGoal"]["name"]
            try:
                target = float(body.get("targetAmount", 0))
            except (TypeError, ValueError):
                target = 0.0
            if target <= 0:
                self._send_json(HTTPStatus.BAD_REQUEST, {"error": "Goal target amount must be greater than zero.", "demoMode": True})
                return
            active["savingsGoal"]["name"] = name
            active["savingsGoal"]["targetAmount"] = round_two(target)
            save_state(STATE)
            self._send_json(HTTPStatus.OK, serialize_api_response(STATE, "Updated demo savings goal."))
            return

        if self.path == "/api/switch-account":
            acc_id = str(body.get("accountId") or "")
            if acc_id not in STATE["accounts"]:
                self._send_json(HTTPStatus.BAD_REQUEST, {"error": f"Unknown demo account ID: {acc_id}", "demoMode": True})
                return
            STATE["activeAccountId"] = acc_id
            save_state(STATE)
            new_active = STATE["accounts"][acc_id]
            self._send_json(HTTPStatus.OK, serialize_api_response(STATE, f"Switched to {new_active['accountType']} (Demo Mode)."))
            return

        if self.path == "/api/reset":
            STATE = build_seed_state()
            save_state(STATE)
            self._send_json(HTTPStatus.OK, serialize_api_response(STATE, "Demo accounts reset to sample data."))
            return

        self._send_json(HTTPStatus.NOT_FOUND, {"error": "Endpoint not found.", "demoMode": True})

    def _read_json_body(self) -> dict[str, Any] | None:
        length = int(self.headers.get("Content-Length", "0"))
        raw = self.rfile.read(length) if length > 0 else b"{}"
        try:
            data = json.loads(raw.decode("utf-8"))
            return data if isinstance(data, dict) else None
        except Exception:
            return None

    def _send_json(self, status: HTTPStatus, payload: dict[str, Any]) -> None:
        encoded = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(encoded)))
        self.end_headers()
        self.wfile.write(encoded)


if __name__ == "__main__":
    print(f"Starting Python fallback demo server at http://127.0.0.1:{PORT}")
    print("Note: Educational Demo Mode only — fictional data, no real bank connection.")
    ThreadingHTTPServer(("127.0.0.1", PORT), BankingHandler).serve_forever()
