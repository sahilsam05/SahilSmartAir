import sqlite3

connection = sqlite3.connect("smartair.db")
cursor = connection.cursor()

cursor.execute("PRAGMA table_info(sensor_readings)")

existing_columns = [
    column[1] for column in cursor.fetchall()
]

new_columns = {
    "pressure": "REAL",
    "gas_resistance": "REAL",
    "tvoc": "REAL",
    "formaldehyde": "REAL",
    "co2": "REAL",
    "co2_type": "INTEGER"
}

for column, data_type in new_columns.items():
    if column not in existing_columns:
        cursor.execute(
            f"ALTER TABLE sensor_readings ADD COLUMN {column} {data_type}"
        )

connection.commit()
connection.close()

print("SmartAir database updated successfully!")
