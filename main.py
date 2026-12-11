import json
from pathlib import Path
from datetime import datetime
from decimal import Decimal, InvalidOperation

DATA_FILE = Path(__file__).parent / "data" / "wallet.json"


def load_data():
    if DATA_FILE.exists():
        with open(DATA_FILE, "r") as file:
            return json.load(file)

    return {
        "balance": 1000000,
        "transactions": []
    }


def save_data():
    DATA_FILE.parent.mkdir(exist_ok=True)

    with open(DATA_FILE, "w") as file:
        json.dump(data, file, indent=4)


def format_money(amount):
    return f"Rs. {Decimal(amount) / 100:.2f}"


def get_amount():
    try:
        amount = Decimal(input("Enter amount: "))

        if not amount.is_finite() or amount <= 0:
            print("Enter a valid positive amount.")
            return None

        if amount * 100 != int(amount * 100):
            print("Enter a maximum of two decimal places.")
            return None

        return int(amount * 100)

    except (InvalidOperation, ValueError):
        print("Invalid amount.")
        return None


def record_transaction(transaction_type, amount, receiver):
    transaction = {
        "type": transaction_type,
        "amount": amount,
        "receiver": receiver,
        "date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "status": "Success"
    }

    data["transactions"].append(transaction)
    save_data()


def check_balance():
    print("\nAvailable balance:", format_money(data["balance"]))


def add_money():
    amount = get_amount()

    if amount is None:
        return

    data["balance"] += amount
    record_transaction("Credit", amount, "Self")

    print("Demo money added successfully!")
    check_balance()


def send_money():
    receiver = input("Enter receiver UPI ID: ").strip()

    if receiver.count("@") != 1 or not all(receiver.split("@")):
        print("Invalid UPI ID.")
        return

    amount = get_amount()

    if amount is None:
        return

    if amount > data["balance"]:
        print("Payment failed: Insufficient balance.")
        return

    data["balance"] -= amount
    record_transaction("Debit", amount, receiver)

    print("Payment successful!")
    check_balance()


def transaction_history():
    if not data["transactions"]:
        print("\nNo transactions found.")
        return

    print("\n----- TRANSACTION HISTORY -----")

    for index, transaction in enumerate(data["transactions"], 1):
        print(f"\nTransaction {index}")
        print("Type:", transaction["type"])
        print("Amount:", format_money(transaction["amount"]))
        print("Receiver:", transaction["receiver"])
        print("Date:", transaction["date"])
        print("Status:", transaction["status"])


def menu():
    while True:
        print("\n==============================")
        print("     UPI PAYMENT SIMULATOR")
        print("==============================")
        print("1. Check Balance")
        print("2. Add Money")
        print("3. Send Money")
        print("4. Transaction History")
        print("5. Exit")

        choice = input("Enter your choice: ")

        if choice == "1":
            check_balance()

        elif choice == "2":
            add_money()

        elif choice == "3":
            send_money()

        elif choice == "4":
            transaction_history()

        elif choice == "5":
            save_data()
            print("Thank you for using UPI Simulator!")
            break

        else:
            print("Invalid choice. Try again.")


if __name__ == "__main__":
    data = load_data()
    menu()