import sys
sys.path.insert(0, '/app')

print("Testing imports...")

# Try importing from backend.app
try:
    import backend.app.db
    print(" Imported backend.app.db")
    
    import backend.app.models
    print(" Imported backend.app.models")
    
    import backend.app.semantic_search
    print("Imported backend.app.semantic_search")
    
    print("\n✅ All imports successful!")
except ImportError as e:
    print(f" Import error: {e}")
    
    # Show directory structure
    import os
    print(f"\nDirectory structure:")
    print(f"/app exists: {os.path.exists('/app')}")
    print(f"/app/backend exists: {os.path.exists('/app/backend')}")
    print(f"/app/backend/app exists: {os.path.exists('/app/backend/app')}")
    if os.path.exists('/app/backend/app'):
        print(f"Files in /app/backend/app: {os.listdir('/app/backend/app')}")
