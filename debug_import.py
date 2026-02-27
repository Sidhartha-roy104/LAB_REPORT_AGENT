import sys
import traceback

try:
    import database.mongo as db_mongo
    print("Available attributes:")
    for attr in dir(db_mongo):
        if not attr.startswith('_'):
            print(f"  - {attr}")
            obj = getattr(db_mongo, attr)
            print(f"    Type: {type(obj)}")
except Exception as e:
    print(f"Error during import: {e}")
    traceback.print_exc()
