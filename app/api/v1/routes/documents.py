from fastapi import APIRouter, UploadFile, File, HTTPException
from pathlib import Path
from datetime import datetime
from app.config import settings

router=APIRouter(prefix="/documents",tags=["documents"])
Allowed_EXTENSIONS={".pdf",".txt",".docx",".md"}

@router.post("/upload")
async def upload_document(file:UploadFile=File(...)):
    print("UPLOAD_ENDPOINT_CALLED:", file.filename)

    ext=Path(file.filename).suffix.lower()
    if ext not in Allowed_EXTENSIONS:
        raise HTTPException(status_code=400,
        detail=f"Unsupported file type: {ext}. Allowed types are: {', '.join(Allowed_EXTENSIONS)}",
                            )
    # create a unique filename to avoid collisions
    timestamp=datetime.utcnow().strftime("%Y%m%d%H%M%S")
    safe_name=Path(file.filename).stem.replace(" ","_")
    stored_name=f"{safe_name}_{timestamp}{ext}"
    stored_path=settings.docs_dir / stored_name
    # save the file
    content=await file.read()
    stored_path.write_bytes(content)
    return{
        "message": "uploaded",
        "original_filename": file.filename,
        "stored_filename": stored_name,
        "stored_path": str(stored_path),
        "size_bytes": len(content),
    }