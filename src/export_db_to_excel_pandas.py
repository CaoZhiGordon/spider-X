import sqlite3
import pandas as pd
from pathlib import Path

DB_PATH = Path(__file__).parent.parent / 'data_副本.db'
OUTPUT_PATH = Path(__file__).parent.parent / 'data_pandas.xlsx'

def export_all_tables_with_pandas(db_path, output_path):
    conn = sqlite3.connect(db_path)
    # 获取所有表名
    tables = pd.read_sql_query("SELECT name FROM sqlite_master WHERE type='table';", conn)['name'].tolist()
    with pd.ExcelWriter(output_path, engine='openpyxl') as writer:
        for table in tables:
            df = pd.read_sql_query(f'SELECT * FROM {table}', conn)
            df.to_excel(writer, sheet_name=table, index=False)
    conn.close()

if __name__ == '__main__':
    export_all_tables_with_pandas(DB_PATH, OUTPUT_PATH)
    print(f'导出完成: {OUTPUT_PATH}') 