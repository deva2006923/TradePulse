# TradePulse

**A Python-Based Trading Order Management and Matching System**

## Project Overview

TradePulse is a Python-based trading system that manages instrument information, uses MongoDB for caching, and implements an automated BUY and SELL order-matching mechanism.

The project uses SQL Server for storing trading-related data and MongoDB to cache frequently accessed instrument information. Its matching engine checks order compatibility and supports partial order execution.

## Technology Stack

- **Python** – Application development and business logic
- **SQL Server** – Relational database for trading data
- **MongoDB** – Instrument data caching
- **PyMongo** – Python integration with MongoDB
- **PyODBC** – Python integration with SQL Server
- **Pytest** – Automated testing

## Project Structure

```text
TradePulse/
│
├── app/
│   ├── cache/
│   ├── database/
│   ├── exceptions/
│   ├── models/
│   ├── repositories/
│   ├── services/
│   ├── config.py
│   └── main.py
│
├── tests/
├── .env
├── .env.example
├── .gitignore
├── pytest.ini
├── README.md
└── requirements.txt
```

## Core Components

### 1. Database Management
- Connects the application to SQL Server.
- Uses the `TradePulseDB` database.
- Handles database-related operations through the database and repository modules.

### 2. Instrument Management and Caching
- Retrieves instrument information using an Instrument ID.
- Checks MongoDB cache before fetching instrument information from SQL Server.
- Stores retrieved instrument information in MongoDB.
- Uses a cache TTL of 300 seconds.

### 3. Python OOP Implementation
The project uses object-oriented programming to represent trading entities, including:

- Trader
- Instrument
- Order
- LimitOrder
- MarketOrder
- Trade
- PriceLevel

It also uses inheritance, encapsulation, polymorphism, and exception handling.

### 4. Automated Order Matching
The matching engine processes compatible BUY and SELL orders.

Matching conditions:
- Both orders must belong to the same instrument.
- The orders must have opposite sides (BUY and SELL).
- The BUY price must be greater than or equal to the SELL price.
- Orders are prioritised using price-time priority.
- Orders from the same trader are not matched.
- Partial order execution is supported.

### 5. Analytics
The analytics service supports order filtering, grouping, and identification of top-traded instruments.

## Order Matching Example

**BUY Order**

| Field | Value |
|---|---:|
| Trader ID | 9001 |
| Quantity | 100 |
| Price | ₹150 |

**SELL Order**

| Field | Value |
|---|---:|
| Trader ID | 9002 |
| Quantity | 60 |
| Price | ₹145 |

**Matching Condition**

```text
BUY Price >= SELL Price
150 >= 145
```

**Matching Result**

| Result | Quantity |
|---|---:|
| Matched Quantity | 60 |
| Buyer Remaining | 40 |
| Seller Remaining | 0 |

This example demonstrates partial order execution.

*The demonstrated matching flow uses in-memory orders and a temporary trade repository.*

## Test Results

The project test suite was executed using Pytest.

```text
12 passed
0 failed
```

## Database Configuration

The project uses:

**SQL Server**
- Database: `TradePulseDB`
- Server: `localhost\SQLEXPRESS`
- Authentication: Windows Authentication

**MongoDB**
- Database: `TradePulseCache`
- Collection: `instrument_cache`
- Cache TTL: 300 seconds

## Running the Project

Install the required Python packages:

```bash
pip install -r requirements.txt
```

Run the test suite:

```bash
pytest
```

Run the application:

```bash
python -m app.main
```

## Project Objective

The objective of TradePulse is to implement a Python-based trading system that combines relational database operations, MongoDB caching, object-oriented programming, and automated BUY/SELL order matching with partial execution support.
