products = [
    {
        "id": 0,
        "name": "MicroLoan",
        "max_amount": 3000000,
        "term_days": 30,
        "interest_rate_daily": "2.0"
    },
    {
        "id": 1,
        "name": "QuickMoney",
        "max_amount": 1500000,
        "term_days": 15,
        "interest_rate_daily": "2.5"
    },
    {
        "id": 2,
        "name": "ConsumerLoan",
        "max_amount": 50000000,
        "term_days": 90,
        "interest_rate_daily": "1.5"
    }
]

def get_db_products_connection():
    return products

clients = [
    {
        "id": 0,
        "phone_number": "71234567890"
    }
]

def get_db_clients_connection():
    return clients
