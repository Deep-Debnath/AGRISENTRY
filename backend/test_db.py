from database.connection import client, db

try:
    client.admin.command("ping")
    print("MongoDB connected successfully!")
    print("Database:", db.name)
except Exception as error:
    print("MongoDB connection failed:", error)
finally:
    client.close()