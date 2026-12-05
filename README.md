# VaultJava — Java Banking Management System (Educational OOP Demo)

> **Demo Mode Only:** This project is an educational Object-Oriented Programming (Module 3) learning prototype. All accounts, balances, transactions, savings goals, and "What-If Money Lab" projections use fictional sample data. It does **not** connect to any real bank, payment processor, or real financial account, and simulated projections are **not financial advice**.

---

## Architecture & Stack Choice

Because the project directory started empty, this prototype uses a clean, zero-dependency architecture designed for clarity and portability:

1. **Java OOP Backend (`src/com/banking/`)**:
   - Written in standard **Java (JDK 17+)** with **zero external Maven/Gradle dependencies**.
   - Uses `com.sun.net.httpserver.HttpServer` (`BankWebServer.java`) to serve the frontend and expose JSON REST endpoints (`/api/state`, `/api/deposit`, `/api/withdraw`, `/api/goal`, `/api/switch-account`, `/api/reset`) backed directly by `BankService`.
   - Also includes a terminal CLI (`BankConsoleApp.java`) and an automated OOP rule verification runner (`BankOopVerificationTest.java`).
2. **Responsive Web Frontend (`frontend/`)**:
   - Vanilla **HTML5, CSS3, and modern JavaScript** (`index.html`, `styles.css`, `app.js`) with custom SVG charts (no CDN runtime dependencies for charts or UI components).
   - Automatically connects to the Java backend when served via `BankWebServer` (or `server.py`), and seamlessly falls back to a browser-based `localStorage` demo engine if opened directly via `frontend/index.html`.
3. **Optional Python Fallback Server (`server.py`)**:
   - Provided for environments where Python 3 is installed without a Java JDK yet; mirrors the exact `/api/*` contract and OOP account validation rules with JSON file persistence in `data/demo-state.json`.

---

## Features Implemented

- **First-Load Demo Splash Screen**: Animated coin & glowing progress line with *"Preparing your demo banking dashboard…"*, explicit fictional-data notice, an instant **Enter Dashboard Now** button, and **Use Reduced Motion** accessibility support.
- **Dashboard & Account Switching**: Displays demo account holder (`Aarav Sharma (Demo)`), account type (`Savings Account` / `Current Account`), masked demo account number, current balance, withdrawable limit, clear **Demo Mode** badges, and KPI cards for **Total Deposits**, **Total Withdrawals**, and **Transaction Count**.
- **Deposits & Withdrawals**: Positive-number validation, `SavingsAccount` minimum balance protection (`₹1,000.00`), `CurrentAccount` fictional overdraft buffer (`₹5,000.00`), category selection, optional notes, quick-action chips (`Deposit ₹500`, `Deposit ₹1,000`, `Deposit ₹5,000`, `Withdraw ₹500`, `Withdraw ₹2,000`), and immediate feedback.
- **Visual Money Path Animation**: Smooth animated coin flow along a path between Category/Source and Account Vault on every deposit or withdrawal (respects Reduced Motion).
- **Transaction History**: Filter by type (`All`, `Deposits`, `Withdrawals`), filter by category, search notes/categories, clear visual deposit vs withdrawal badges, and helpful empty states.
- **Savings Goal Tracker**: Track fictional goals (e.g., *"Save ₹10,000 (Demo Goal)"*), update goal title/target, and auto-increment saved progress whenever deposits are recorded.
- **Spending Insights & Monthly Summary**: Pure-SVG donut & breakdown chart for withdrawal categories (`Food`, `Travel`, `Shopping`, `Bills`, `Other`) and a grouped monthly bar chart comparing Deposits vs Withdrawals.
- **Distinctive Feature — What-If Money Lab**: Interactive sliders and numeric inputs for fictional monthly income, spending, target balance, and horizon (`3`, `6`, `12` months) with a live SVG projection curve labeled **Simulated Estimates • Not Financial Advice**.
- **Dark-First Design + Theme & Motion Controls**: Midnight navy/charcoal surfaces with emerald/teal and warm amber accents, plus a matching **Light Theme** and **Reduced Motion** toggle.

---

## Java OOP Class Diagram

```mermaid
classDiagram
    class Transactable {
        <<interface>>
        +deposit(amount, category, note) Transaction
        +withdraw(amount, category, note) Transaction
        +getBalance() double
    }

    class Reportable {
        <<interface>>
        +getAccountType() String
        +getAccountRulesSummary() String
        +toSummaryLine() String
    }

    class BankAccount {
        <<abstract>>
        -String accountId
        -String holderName
        -String maskedAccountNumber
        -double balance
        -List~Transaction~ transactions
        -SavingsGoal savingsGoal
        #BankAccount(accountId, holderName, maskedAccountNumber, openingBalance, initialGoal)
        +deposit(amount, category, note) Transaction
        +withdraw(amount, category, note)* Transaction
        +getAvailableWithdrawalLimit()* double
        #validatePositiveAmount(amount, actionLabel) void
        #creditBalance(amount) void
        #debitBalance(amount) void
        #recordTransaction(type, amount, category, note, customTime) Transaction
        +getBalance() double
        +getTransactions() List~Transaction~
    }

    class SavingsAccount {
        +double DEFAULT_MINIMUM_BALANCE
        +double DEFAULT_INTEREST_RATE
        -double minimumBalance
        -double annualInterestRate
        +SavingsAccount(...)
        +getAvailableWithdrawalLimit() double
        +withdraw(amount, category, note) Transaction
        +getAccountType() String
        +getAccountRulesSummary() String
    }

    class CurrentAccount {
        +double DEFAULT_OVERDRAFT_LIMIT
        -double overdraftLimit
        +CurrentAccount(...)
        +getAvailableWithdrawalLimit() double
        +withdraw(amount, category, note) Transaction
        +getAccountType() String
        +getAccountRulesSummary() String
    }

    class Transaction {
        -String id
        -LocalDateTime timestamp
        -TransactionType type
        -double amount
        -String category
        -String note
        -double balanceAfter
    }

    class SavingsGoal {
        -String name
        -double targetAmount
        -double savedAmount
        -boolean demoGoal
        +updateGoal(newName, newTargetAmount) void
        +recordDepositContribution(depositAmount) void
        +getProgressPercent() double
    }

    class BankService {
        -Map~String, BankAccount~ accounts
        -String activeAccountId
        +switchActiveAccount(accountId) BankAccount
        +deposit(amount, category, note) Transaction
        +withdraw(amount, category, note) Transaction
        +getSpendingByCategory() Map~String, Double~
        +getMonthlySummary() Map~String, double[]~
    }

    class BankWebServer {
        +main(args) void
    }

    Transactable <|.. BankAccount
    Reportable <|.. BankAccount
    BankAccount <|-- SavingsAccount
    BankAccount <|-- CurrentAccount
    BankAccount "1" *-- "0..*" Transaction : records
    BankAccount "1" o-- "1" SavingsGoal : tracks
    BankService "1" o-- "1..*" BankAccount : manages polymorphically
    BankWebServer ..> BankService : delegates HTTP requests
```

---

## Where Each Module 3 OOP Concept Appears

| OOP Concept | Java File(s) | Exact Implementation Details |
| :--- | :--- | :--- |
| **Classes & Objects** | `src/com/banking/model/*.java`, `src/com/banking/service/BankService.java` | Blueprint classes `BankAccount`, `SavingsAccount`, `CurrentAccount`, `Transaction`, `SavingsGoal`, and `BankService` instantiated in `BankService.resetDemoData()`. |
| **Constructors (incl. Overloading)** | `Transaction.java`, `SavingsAccount.java`, `CurrentAccount.java`, `BankAccount.java` | `SavingsAccount` and `CurrentAccount` provide overloaded constructors chaining via `this(...)` and `super(...)`; `Transaction` overloads a current-time constructor and a custom-timestamp constructor. |
| **Encapsulation** | `BankAccount.java`, `Transaction.java`, `SavingsGoal.java` | `balance`, `transactions`, `accountNumber`, and `savedAmount` are `private`. `balance` only changes via validated `deposit()` / `withdraw()`. `getTransactions()` returns `Collections.unmodifiableList(...)`. |
| **Inheritance** | `SavingsAccount.java`, `CurrentAccount.java` | Both classes `extends BankAccount`, inheriting shared state, `deposit()`, transaction recording, and summary calculations. |
| **Abstraction** | `BankAccount.java` | Declared `public abstract class BankAccount` with abstract methods `withdraw(...)` and `getAvailableWithdrawalLimit()` that subclasses must specialize. |
| **Interfaces** | `Transactable.java`, `Reportable.java` | `BankAccount implements Transactable, Reportable` to separate transaction operations from summary/rule reporting contracts. |
| **Method Overriding** | `SavingsAccount.java`, `CurrentAccount.java`, `Transaction.java` | `@Override` on `withdraw(...)`, `getAvailableWithdrawalLimit()`, `getAccountType()`, `getAccountRulesSummary()`, and `toString()`. |
| **Polymorphism** | `BankService.java`, `BankOopVerificationTest.java` | `BankService` holds `Map<String, BankAccount>` and invokes `getActiveAccount().withdraw(...)` and `getAccountRulesSummary()` uniformly, dispatching to `SavingsAccount` or `CurrentAccount` at runtime. |
| **Access Modifiers** | `BankAccount.java`, `SavingsAccount.java` | `private` fields (`balance`, `minimumBalance`), `protected` subclass balance hooks (`creditBalance`, `debitBalance`, `validatePositiveAmount`, `recordTransaction`), and `public` service/API methods. |
| **Custom Exceptions** | `InvalidAmountException.java`, `InsufficientFundsException.java` | Domain exceptions thrown when amounts are non-positive or withdrawals violate minimum balance / overdraft rules. |

---

## Setup & Run Instructions

### Option 1: Run with Java JDK (Recommended — Full Java Backend)

Requires **JDK 17+** (`javac` and `java` on your `PATH`). Run from the project root directory (`java-banking-management-system`):

1. **Compile all Java sources:**
   ```powershell
   javac -d out src\com\banking\exception\*.java src\com\banking\model\*.java src\com\banking\service\*.java src\com\banking\util\*.java src\com\banking\*.java
   ```

2. **Run the OOP verification tests:**
   ```powershell
   java -cp out com.banking.BankOopVerificationTest
   ```

3. **Start the Java Web Server (Dashboard UI + Java API):**
   ```powershell
   java -cp out com.banking.BankWebServer
   ```
   Then open **http://127.0.0.1:8080** in your browser.

4. **Or run the interactive Java Console CLI:**
   ```powershell
   java -cp out com.banking.BankConsoleApp
   ```

### Option 2: Run with Python Fallback Server (No JDK Installed)

If a Java JDK is not yet installed on your machine, you can run the included Python 3 server that mirrors the exact Java REST API and account rules:

```powershell
python server.py
```
Then open **http://127.0.0.1:8080** in your browser.

### Option 3: Open Directly in Browser

Open `frontend/index.html` directly in any modern browser. The UI automatically switches to its built-in **Browser Demo Engine (`localStorage`)** so all banking features, charts, and the What-If Money Lab work without a server.
