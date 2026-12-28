import sqlite3
import pandas as pd

# Simulated data, not from a real hatchery
tank = pd.DataFrame({
    "day":         [1, 2, 3, 4, 5, 6, 7, 8, 9, 10],
    "oxygen":      [9.3, 9.4, 9.3, 9.2, 9.3, 8.2, 7.7, 6.9, 6.3, 5.5],
    "feed_kg":     [20, 20, 20, 20, 20, 29, 29, 29, 29, 29],
    "mortalities": [1, 0, 2, 1, 1, 1, 2, 9, 17, 26],
})

def query(sql):
    con = sqlite3.connect(":memory:")   # temporary database
    tank.to_sql("tank", con, index=False)
    result = pd.read_sql(sql, con)
    con.close()
    return result