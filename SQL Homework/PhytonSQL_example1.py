import sqlite3
import pandas as pd
import matplotlib.pyplot as plt

# Connect to the database
conn = sqlite3.connect("company.db")
cursor = conn.cursor()

# Recreate clean tables (removes old data)
cursor.execute("DROP TABLE IF EXISTS employees")
cursor.execute("DROP TABLE IF EXISTS departments")
conn.commit()

# Create departments table
cursor.execute("""
CREATE TABLE departments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT UNIQUE NOT NULL
)
""")

# Create employees table
cursor.execute("""
CREATE TABLE employees (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    age INTEGER,
    department_id INTEGER,
    salary REAL,
    FOREIGN KEY(department_id) REFERENCES departments(id)
)
""")

# Insert departments
departments = [("HR",), ("IT",), ("Finance",), ("Marketing",)]
cursor.executemany("INSERT INTO departments (name) VALUES (?)", departments)
conn.commit()

# Get department IDs
cursor.execute("SELECT id, name FROM departments")
dept_map = {name: id for id, name in cursor.fetchall()}

# Insert employees
employees = [
    ("Alice", 30, dept_map["HR"], 50000),
    ("Bob", 25, dept_map["IT"], 60000),
    ("Charlie", 35, dept_map["Finance"], 70000),
    ("David", 28, dept_map["Marketing"], 55000)
]
cursor.executemany(
    "INSERT INTO employees (name, age, department_id, salary) VALUES (?, ?, ?, ?)",
    employees
)
conn.commit()

# JOIN to show employee info with department name
cursor.execute("""
SELECT e.id, e.name, e.age, d.name AS department, e.salary
FROM employees e
JOIN departments d ON e.department_id = d.id
""")
rows = cursor.fetchall()
df = pd.DataFrame(rows, columns=["id", "name", "age", "department", "salary"])

print("All Employees:")
print(df)

# Count employees per department
department_counts = df["department"].value_counts().sort_index()
print("\nEmployees per Department:")
print(department_counts)

# Show bar chart
plt.figure(figsize=(8, 5))
department_counts.plot(kind="bar", color="skyblue")
plt.title("Employees per Department")
plt.xlabel("Department")
plt.ylabel("Number of Employees")
plt.xticks(rotation=45)
plt.grid(axis="y", linestyle="--", alpha=0.7)
plt.tight_layout()
plt.show()

# Close database
conn.close()


