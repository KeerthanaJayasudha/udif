import pandas as pd
import random

from sqlalchemy import create_engine
from urllib.parse import quote_plus

# -----------------------------
# Generate Large Dataset
# -----------------------------

rows = 1000

departments = [
    "Engineering",
    "HR",
    "Sales",
    "Finance",
    "Marketing"
]

cities = [
    "Chennai",
    "Bangalore",
    "Mumbai",
    "Hyderabad",
    "Pune"
]

data = []

for i in range(1, rows + 1):

    data.append({

        "employee_id": i,

        "employee_name": f"Employee_{i}",

        "department": random.choice(departments),

        "age": random.randint(21, 60),

        "salary": random.randint(30000, 150000),

        "city": random.choice(cities),

        "experience_years": random.randint(1, 20)

    })

df = pd.DataFrame(data)

# -----------------------------
# MySQL Connection
# -----------------------------

username = "root"

password = quote_plus("Keerthi@1911")

host = "localhost"

port = 3306

database = "customerdb"

connection_string = (
    f"mysql+pymysql://"
    f"{username}:{password}"
    f"@{host}:{port}/{database}"
)

engine = create_engine(connection_string)

# -----------------------------
# Write to MySQL
# -----------------------------

df.to_sql(
    "large_employee_data",
    engine,
    if_exists="replace",
    index=False
)

print("Large dataset stored in MySQL successfully")
