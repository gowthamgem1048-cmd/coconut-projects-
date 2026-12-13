from flask import Flask, render_template_string, request, redirect, url_for
from datetime import datetime
import os
import csv

app = Flask(__name__)

FILE_NAME = "finance_tracker.txt"

# ---------------- FILE INITIALIZATION ----------------

def init_file():
    if not os.path.exists(FILE_NAME):
        with open(FILE_NAME, "w", encoding="utf-8", newline="") as file:
            writer = csv.writer(file, delimiter="|")
            writer.writerow(["ID", "Date", "Category", "Description", "Amount"])


# ---------------- READ DATA ----------------

def read_data():
    init_file()
    transactions = []

    with open(FILE_NAME, "r", encoding="utf-8", newline="") as file:
        reader = csv.reader(file, delimiter="|")

        next(reader, None)

        for row in reader:
            if len(row) == 5:
                try:
                    transactions.append({
                        "id": row[0],
                        "date": row[1],
                        "category": row[2],
                        "description": row[3],
                        "amount": float(row[4])
                    })
                except ValueError:
                    continue

    return transactions


# ---------------- SAVE DATA ----------------

def save_data(transactions):
    with open(FILE_NAME, "w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file, delimiter="|")

        writer.writerow([
            "ID", "Date", "Category", "Description", "Amount"
        ])

        for row in transactions:
            writer.writerow([
                row["id"],
                row["date"],
                row["category"],
                row["description"],
                row["amount"]
            ])


# ---------------- DASHBOARD ----------------

@app.route("/")
def home():
    transactions = read_data()

    total_income = sum(
        t["amount"] for t in transactions
        if t["category"] == "Income"
    )

    total_expense = sum(
        abs(t["amount"]) for t in transactions
        if t["category"] == "Expense"
    )

    balance = total_income - total_expense

    transactions = list(reversed(transactions))

    return render_template_string(
        HTML,
        transactions=transactions,
        total_income=total_income,
        total_expense=total_expense,
        balance=balance
    )


# ---------------- ADD TRANSACTION ----------------

@app.route("/add", methods=["POST"])
def add_transaction():

    category = request.form.get("category")
    description = request.form.get("description", "").strip()
    amount_text = request.form.get("amount", "").strip()

    if category not in ["Income", "Expense"] or not description:
        return redirect(url_for("home"))

    try:
        amount = float(amount_text)

        if amount <= 0:
            return redirect(url_for("home"))

    except ValueError:
        return redirect(url_for("home"))

    transactions = read_data()

    new_id = max(
        [int(t["id"]) for t in transactions if t["id"].isdigit()],
        default=0
    ) + 1

    if category == "Expense":
        amount = -abs(amount)
    else:
        amount = abs(amount)

    transactions.append({
        "id": str(new_id),
        "date": datetime.now().strftime("%Y-%m-%d"),
        "category": category,
        "description": description,
        "amount": amount
    })

    save_data(transactions)

    return redirect(url_for("home"))


# ---------------- UPDATE TRANSACTION ----------------

@app.route("/update/<transaction_id>", methods=["POST"])
def update_transaction(transaction_id):

    category = request.form.get("category")
    description = request.form.get("description", "").strip()
    amount_text = request.form.get("amount", "").strip()

    if category not in ["Income", "Expense"] or not description:
        return redirect(url_for("home"))

    try:
        amount = float(amount_text)

        if amount <= 0:
            return redirect(url_for("home"))

    except ValueError:
        return redirect(url_for("home"))

    if category == "Expense":
        amount = -abs(amount)
    else:
        amount = abs(amount)

    transactions = read_data()

    for t in transactions:
        if t["id"] == transaction_id:
            t["category"] = category
            t["description"] = description
            t["amount"] = amount
            break

    save_data(transactions)

    return redirect(url_for("home"))


# ---------------- DELETE TRANSACTION ----------------

@app.route("/delete/<transaction_id>", methods=["POST"])
def delete_transaction(transaction_id):

    transactions = read_data()

    transactions = [
        t for t in transactions
        if t["id"] != transaction_id
    ]

    save_data(transactions)

    return redirect(url_for("home"))


# ---------------- WEBSITE DESIGN ----------------

HTML = """

<!DOCTYPE html>
<html lang="en">

<head>

<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">

<title>Finance Manager</title>

<style>

* {
    margin: 0;
    padding: 0;
    box-sizing: border-box;
}

body {
    font-family: Arial, sans-serif;
    background: #f1f5f9;
    color: #1e293b;
}

/* HEADER */

.header {
    background: #ffffff;
    padding: 20px 5%;
    display: flex;
    justify-content: space-between;
    align-items: center;
    box-shadow: 0 2px 10px rgba(0,0,0,0.05);
}

.logo {
    font-size: 24px;
    font-weight: bold;
    color: #2563eb;
}

.header p {
    color: #64748b;
    font-size: 14px;
}

/* MAIN CONTAINER */

.container {
    width: 90%;
    max-width: 1200px;
    margin: 30px auto;
}

/* PAGE TITLE */

.page-title {
    margin-bottom: 25px;
}

.page-title h1 {
    font-size: 28px;
    margin-bottom: 8px;
}

.page-title p {
    color: #64748b;
}

/* SUMMARY CARDS */

.summary {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 20px;
    margin-bottom: 30px;
}

.card {
    background: white;
    padding: 25px;
    border-radius: 12px;
    box-shadow: 0 3px 12px rgba(0,0,0,0.04);
}

.card h3 {
    color: #64748b;
    font-size: 15px;
    margin-bottom: 15px;
}

.card h2 {
    font-size: 25px;
}

.income {
    color: #16a34a;
}

.expense {
    color: #dc2626;
}

.balance {
    color: #2563eb;
}

/* CONTENT BOX */

.box {
    background: white;
    padding: 25px;
    border-radius: 12px;
    margin-bottom: 25px;
    box-shadow: 0 3px 12px rgba(0,0,0,0.04);
}

.box h2 {
    font-size: 20px;
    margin-bottom: 20px;
}

/* FORM */

.form-grid {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 18px;
}

.form-group {
    display: flex;
    flex-direction: column;
}

.form-group label {
    margin-bottom: 8px;
    font-weight: bold;
    font-size: 14px;
}

input, select {
    width: 100%;
    padding: 12px;
    border: 1px solid #cbd5e1;
    border-radius: 7px;
    font-size: 15px;
    outline: none;
}

input:focus, select:focus {
    border-color: #2563eb;
}

/* BUTTONS */

.buttons {
    display: flex;
    gap: 10px;
    margin-top: 20px;
    flex-wrap: wrap;
}

button {
    border: none;
    padding: 11px 20px;
    border-radius: 7px;
    cursor: pointer;
    font-weight: bold;
    color: white;
    font-size: 14px;
}

.add-btn {
    background: #2563eb;
}

.update-btn {
    background: #f59e0b;
}

.delete-btn {
    background: #dc2626;
}

.clear-btn {
    background: #64748b;
}

button:hover {
    opacity: 0.85;
}

/* TABLE */

.table-container {
    width: 100%;
    overflow-x: auto;
}

table {
    width: 100%;
    border-collapse: collapse;
    min-width: 650px;
}

th, td {
    padding: 14px;
    text-align: center;
    border-bottom: 1px solid #e2e8f0;
}

th {
    background: #2563eb;
    color: white;
}

tr:hover {
    background: #f8fafc;
}

.amount-positive {
    color: #16a34a;
    font-weight: bold;
}

.amount-negative {
    color: #dc2626;
    font-weight: bold;
}

.action-buttons {
    display: flex;
    justify-content: center;
    gap: 5px;
}

.small-btn {
    padding: 7px 10px;
    font-size: 12px;
}

/* EMPTY MESSAGE */

.empty {
    text-align: center;
    padding: 25px;
    color: #64748b;
}

/* FOOTER */

.footer {
    text-align: center;
    padding: 25px;
    color: #64748b;
    font-size: 13px;
}

/* TABLET */

@media (max-width: 900px) {

    .container {
        width: 94%;
    }

    .summary {
        grid-template-columns: repeat(2, 1fr);
    }

    .form-grid {
        grid-template-columns: repeat(2, 1fr);
    }

}

/* MOBILE */

@media (max-width: 600px) {

    .header {
        padding: 16px 5%;
    }

    .logo {
        font-size: 20px;
    }

    .header p {
        display: none;
    }

    .container {
        width: 94%;
        margin: 20px auto;
    }

    .page-title h1 {
        font-size: 23px;
    }

    .summary {
        grid-template-columns: 1fr;
        gap: 12px;
    }

    .card {
        padding: 20px;
    }

    .card h2 {
        font-size: 22px;
    }

    .form-grid {
        grid-template-columns: 1fr;
    }

    .box {
        padding: 18px;
    }

    .buttons {
        display: grid;
        grid-template-columns: repeat(2, 1fr);
    }

    .buttons button {
        width: 100%;
    }

}

</style>

</head>

<body>

<!-- HEADER -->

<header class="header">

    <div class="logo">
        💰 Finance Manager
    </div>

    <p>Personal Finance Dashboard</p>

</header>


<main class="container">

    <!-- TITLE -->

    <section class="page-title">

        <h1>Dashboard</h1>

        <p>Manage your income and expenses easily.</p>

    </section>


    <!-- SUMMARY -->

    <section class="summary">

        <div class="card">

            <h3>மொத்த வருமானம் / Total Income</h3>

            <h2 class="income">
                ₹{{ "%.2f"|format(total_income) }}
            </h2>

        </div>


        <div class="card">

            <h3>மொத்த செலவு / Total Expense</h3>

            <h2 class="expense">
                ₹{{ "%.2f"|format(total_expense) }}
            </h2>

        </div>


        <div class="card">

            <h3>தற்போதைய இருப்பு / Current Balance</h3>

            <h2 class="balance">
                ₹{{ "%.2f"|format(balance) }}
            </h2>

        </div>

    </section>


    <!-- TRANSACTION FORM -->

    <section class="box">

        <h2>Transaction Details / பரிவர்த்தனை விவரங்கள்</h2>

        <form id="transactionForm" action="/add" method="POST">

            <div class="form-grid">

                <div class="form-group">

                    <label>பணம் / Amount (₹)</label>

                    <input
                        type="number"
                        name="amount"
                        id="amount"
                        placeholder="Enter amount"
                        min="0.01"
                        step="0.01"
                        required
                    >

                </div>


                <div class="form-group">

                    <label>வகை / Category</label>

                    <select name="category" id="category" required>

                        <option value="Income">
                            வரவு (+) / Income
                        </option>

                        <option value="Expense">
                            செலவு (-) / Expense
                        </option>

                    </select>

                </div>


                <div class="form-group">

                    <label>விளக்கம் / Description</label>

                    <input
                        type="text"
                        name="description"
                        id="description"
                        placeholder="Enter description"
                        required
                    >

                </div>

            </div>


            <div class="buttons">

                <button type="submit" class="add-btn" id="submitBtn">
                    + ADD
                </button>

                <button
                    type="button"
                    class="update-btn"
                    onclick="updateTransaction()"
                >
                    UPDATE
                </button>

                <button
                    type="button"
                    class="clear-btn"
                    onclick="clearForm()"
                >
                    CLEAR
                </button>

            </div>

        </form>

    </section>


    <!-- TRANSACTION HISTORY -->

    <section class="box">

        <h2>Transaction History / பரிவர்த்தனை வரலாறு</h2>

        <div class="table-container">

            <table>

                <thead>

                    <tr>
                        <th>ID</th>
                        <th>தேதி / Date</th>
                        <th>வகை / Category</th>
                        <th>விளக்கம் / Description</th>
                        <th>பணம் / Amount</th>
                        <th>Action</th>
                    </tr>

                </thead>


                <tbody>

                    {% for t in transactions %}

                    <tr
                        class="transaction-row"
                        data-id="{{ t.id }}"
                        data-amount="{{ t.amount|abs }}"
                        data-category="{{ t.category }}"
                        data-description="{{ t.description }}"
                    >

                        <td>{{ t.id }}</td>

                        <td>{{ t.date }}</td>

                        <td>
                            {% if t.category == "Income" %}
                                வரவு (+)
                            {% else %}
                                செலவு (-)
                            {% endif %}
                        </td>

                        <td>{{ t.description }}</td>

                        <td class="{% if t.amount > 0 %}amount-positive{% else %}amount-negative{% endif %}">
                            ₹{{ "%.2f"|format(t.amount) }}
                        </td>

                        <td>

                            <div class="action-buttons">

                                <button
                                    type="button"
                                    class="update-btn small-btn"
                                    onclick="selectTransaction(this)"
                                >
                                    Edit
                                </button>

                                <form
                                    method="POST"
                                    action="/delete/{{ t.id }}"
                                    onsubmit="return confirm('Delete this transaction?')"
                                >

                                    <button
                                        type="submit"
                                        class="delete-btn small-btn"
                                    >
                                        Delete
                                    </button>

                                </form>

                            </div>

                        </td>

                    </tr>

                    {% else %}

                    <tr>

                        <td colspan="6" class="empty">
                            No transactions found.
                        </td>

                    </tr>

                    {% endfor %}

                </tbody>

            </table>

        </div>

    </section>

</main>


<!-- FOOTER -->

<footer class="footer">

    Finance Manager | Personal Finance Tracker

</footer>


<script>

let selectedID = null;


// SELECT TRANSACTION

function selectTransaction(button) {

    const row = button.closest("tr");

    selectedID = row.dataset.id;

    document.getElementById("amount").value =
        row.dataset.amount;

    document.getElementById("category").value =
        row.dataset.category;

    document.getElementById("description").value =
        row.dataset.description;

    document.getElementById("submitBtn").innerText = "EDIT MODE";

    document.getElementById("transactionForm").scrollIntoView({
        behavior: "smooth"
    });

}


// UPDATE TRANSACTION

function updateTransaction() {

    if (!selectedID) {

        alert("Please select a transaction first!");

        return;

    }

    const form = document.getElementById("transactionForm");

    if (!form.reportValidity()) {
        return;
    }

    form.action = "/update/" + selectedID;

    form.submit();

}


// CLEAR FORM

function clearForm() {

    selectedID = null;

    const form = document.getElementById("transactionForm");

    form.reset();

    form.action = "/add";

    document.getElementById("submitBtn").innerText = "+ ADD";

}

</script>

</body>

</html>

"""


# ---------------- RUN WEBSITE ----------------

if __name__ == "__main__":

    init_file()

    app.run(
        host="127.0.0.1",
        port=5000,
        debug=True
    )
