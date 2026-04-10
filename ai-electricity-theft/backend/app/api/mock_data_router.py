"""
API router for mock data generation endpoints.
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from dotenv import load_dotenv

from app.db.database import get_db
from app.services.mock_data_service import MockDataService
from app.services.database_seeder import seed_database_from_csv
from app.schemas.schemas import MockDataGenerationRequest

router = APIRouter(prefix="/api/mock-data", tags=["mock-data"])

mock_data_service = MockDataService()


@router.get("/diagnose")
def diagnose_seed():
    """Diagnose seeding issues - check file and paths."""
    from pathlib import Path
    import os
    
    diagnostics = {
        "current_dir": os.getcwd(),
        "csv_files_checked": [],
        "csv_found": False,
        "csv_path": None,
    }
    
    # Try different path combinations
    paths_to_try = [
        "data/mock/mock_meter_data.csv",
        "d:\\Project_Electricity_Theft\\ai-electricity-theft\\data\\mock\\mock_meter_data.csv",
        Path(__file__).parent.parent.parent / "data/mock/mock_meter_data.csv",
    ]
    
    for path_str in paths_to_try:
        if isinstance(path_str, str):
            p = Path(path_str)
        else:
            p = path_str
            path_str = str(p)
        
        exists = p.exists()
        diagnostics["csv_files_checked"].append({
            "path": path_str,
            "exists": exists,
            "is_file": p.is_file() if exists else None,
            "size_bytes": p.stat().st_size if exists else None,
        })
        
        if exists:
            diagnostics["csv_found"] = True
            diagnostics["csv_path"] = str(p)
            break
    
    return diagnostics


@router.post("/seed-direct")
def seed_direct(db: Session = Depends(get_db)):
    """Seed database directly without using CSV file (faster)."""
    from app.services.direct_seeder import seed_database_direct
    result = seed_database_direct(db)
    
    if result["status"] == "error":
        raise HTTPException(status_code=500, detail=result["message"])
    
    return result


@router.post("/seed-from-csv")
def seed_from_csv(db: Session = Depends(get_db)):
    """Seed database from the mock data CSV file."""
    result = seed_database_from_csv(db, csv_path="data/mock/mock_meter_data.csv")
    
    if result["status"] == "error":
        raise HTTPException(status_code=500, detail=result["message"])
    
    return result


@router.post("/reseed")
def reseed_database(db: Session = Depends(get_db)):
    """Force reseed database from CSV (clears existing data first)."""
    result = seed_database_from_csv(db, csv_path="data/mock/mock_meter_data.csv")
    
    if result["status"] == "error":
        raise HTTPException(status_code=500, detail=result["message"])
    
    return result


@router.post("/generate")
def generate_mock_data(request: MockDataGenerationRequest, db: Session = Depends(get_db)):
    """Generate and persist mock data to database."""
    result = mock_data_service.generate_and_persist(
        db,
        num_consumers=request.num_consumers,
        num_transformers=request.num_transformers,
        days_of_data=request.days_of_data,
        theft_ratio=request.theft_ratio,
        noise_level=request.noise_level,
        random_seed=request.random_seed,
    )

    if result["status"] == "error":
        raise HTTPException(status_code=500, detail=result["message"])

    return result


@router.get("/status")
def get_generation_status():
    """Get status of mock data generation."""
    return mock_data_service.get_status()
