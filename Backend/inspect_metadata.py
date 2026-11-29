from database import Base
import models

for table_name, table in Base.metadata.tables.items():
    print(f"Table: {table_name}")

    for column in table.columns:
        print(f"    {column.name} - {column.type}")
