
from sqlalchemy import create_engine, text
from getpass import getpass

# MySQL connection details
DB_USER = "root"
DB_PASSWORD = getpass("Enter your MySQL password: ")
DB_HOST = "localhost"
DB_PORT = 3306
DB_NAME = "ecommerce_analytics"

try:
    # Create database connection
    connection_url = (
        f"mysql+pymysql://{DB_USER}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
    )

    from sqlalchemy.engine import URL

    connection_url = URL.create(
        "mysql+pymysql",
        username=DB_USER,
        password=DB_PASSWORD,
        host=DB_HOST,
        port=DB_PORT,
        database=DB_NAME
    )

    engine = create_engine(connection_url)

    # Test connection
    with engine.connect() as connection:
        result = connection.execute(
            text("SELECT DATABASE()")
        )

        database_name = result.scalar()

        print("\nMySQL Connection Successful!")
        print("Connected Database:", database_name)

    engine.dispose()

except Exception as error:
    print("\nMySQL Connection Failed!")
    print("Error:", error)
