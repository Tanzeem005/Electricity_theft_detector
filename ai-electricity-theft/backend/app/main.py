"""
Main FastAPI application.
"""
from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session

from app.db.database import init_db, get_db
from app.api import mock_data_router, model_router, consumer_router, analytics_router
from app.services.database_seeder import seed_database_from_csv

# Initialize database
init_db()

# Create FastAPI app
app = FastAPI(
    title="Electricity Theft Detection API",
    description="AI-based system for detecting electricity theft",
    version="1.0.0",
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(mock_data_router.router)
app.include_router(model_router.router)
app.include_router(consumer_router.router)
app.include_router(analytics_router.router)


@app.get("/health")
def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "message": "Electricity Theft Detection System is running",
    }


@app.get("/")
def root():
    """Root endpoint."""
    return {
        "message": "Electricity Theft Detection API",
        "docs": "/docs",
        "version": "1.0.0",
    }


@app.on_event("startup")
def startup_event():
    """Initialize system with mock data on startup."""
    from app.db.database import SessionLocal
    from app.services.direct_seeder import seed_database_direct
    
    db = SessionLocal()
    try:
        # Check if consumers table is empty
        from app.models.database import Consumer
        count = db.query(Consumer).count()
        if count == 0:
            print("\n" + "="*70)
            print("DATABASE EMPTY - AUTO-SEEDING WITH MOCK DATA")
            print("="*70)
            
            # Try direct seeding (faster and more reliable)
            try:
                result = seed_database_direct(db)
                print(f"\n{result['message']}")
                if result['status'] == 'error':
                    print(f"❌ Direct seeding failed, trying CSV method...")
                    result = seed_database_from_csv(db, csv_path="data/mock/mock_meter_data.csv")
                    print(f"\n{result['message']}")
                else:
                    print("✅ Direct seeding completed successfully")
            except Exception as e:
                print(f"❌ Exception during seeding: {e}")
                import traceback
                traceback.print_exc()
            print("="*70 + "\n")
        else:            
            print(f"\n✓ Database already seeded with {count} consumers\n")
    except Exception as e:
        print(f"⚠️  Warning: Could not auto-seed database: {e}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()


@app.post("/initialize-system")
def initialize_system(db: Session = Depends(get_db)):
    """Initialize system with mock data."""
    result = seed_database_from_csv(db, csv_path="data/mock/mock_meter_data.csv")
    return result


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)
