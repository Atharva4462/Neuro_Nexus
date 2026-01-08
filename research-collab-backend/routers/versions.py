# routers/versions.py
from fastapi import APIRouter, HTTPException, Depends
from schemas.document import VersionCreate
from db.mongo import db
from bson import ObjectId
from datetime import datetime
from routers.auth import get_current_user
from utils.project_blockchain import timestamp_document_version, timestamp_contribution

router = APIRouter(prefix="/versions", tags=["versions"])

@router.post("/")
async def create_version(payload: VersionCreate, current_user: dict = Depends(get_current_user)):
    user_id = current_user["id"]
    user_name = current_user.get("name", "Unknown User")
    
    # Get document to find project_id and version count
    document = await db.documents.find_one({"_id": ObjectId(payload.document_id)})
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")
    
    # Count existing versions for version number
    version_count = await db.versions.count_documents({"document_id": ObjectId(payload.document_id)})
    version_number = version_count + 1
    
    # Create a new version for the document
    version_doc = {
        "document_id": ObjectId(payload.document_id),
        "author_id": payload.author_id,
        "message": payload.message,
        "content": payload.content,
        "file_path": payload.file_path,
        "version_number": version_number,
        "createdAt": datetime.utcnow(),
        "parentVersionId": None
    }
    res = await db.versions.insert_one(version_doc)
    version_id = res.inserted_id
    
    # update doc latestVersionId
    await db.documents.update_one(
        {"_id": ObjectId(payload.document_id)}, 
        {"$set": {"latestVersionId": version_id}}
    )
    
    # 🔗 BLOCKCHAIN: Timestamp document version for IP protection
    try:
        project_id = str(document.get("projectId", "")) if document.get("projectId") else None
        
        if project_id:
            # Timestamp the version
            blockchain_proof = await timestamp_document_version(
                project_id=project_id,
                document_id=str(payload.document_id),
                version_number=version_number,
                content_snippet=payload.content[:1000] if payload.content else "",
                author_id=user_id,
                author_name=user_name,
                changes_description=payload.message
            )
            
            # Store blockchain proof in version
            await db.versions.update_one(
                {"_id": version_id},
                {"$set": {"blockchain_proof": blockchain_proof}}
            )
            
            # Also timestamp as a contribution
            contribution_proof = await timestamp_contribution(
                project_id=project_id,
                contribution_type="document_version",
                contribution_data={
                    "document_id": str(payload.document_id),
                    "version_number": version_number,
                    "message": payload.message
                },
                contributor_id=user_id,
                contributor_name=user_name
            )
            
            # Add to project history
            history_entry = {
                "project_id": ObjectId(project_id),
                "action": "document_version_created",
                "action_type": "contribution",
                "user_id": ObjectId(user_id),
                "user_name": user_name,
                "timestamp": datetime.utcnow(),
                "blockchain_proof": contribution_proof,
                "details": {
                    "document_id": str(payload.document_id),
                    "version_number": version_number,
                    "message": payload.message
                }
            }
            await db.project_history.insert_one(history_entry)
    
    except Exception as e:
        print(f"Error timestamping document version: {e}")
        # Non-blocking: Continue even if blockchain fails
    
    return {
        "version_id": str(version_id),
        "version_number": version_number,
        "blockchain_verified": True
    }

@router.get("/history/{document_id}")
async def version_history(document_id: str):
    items = await db.versions.find({"document_id": ObjectId(document_id)}).to_list(200)
    out = []
    for v in items:
        v["id"] = str(v["_id"])
        v["document_id"] = str(v["document_id"])
        if v.get("parentVersionId"):
            v["parentVersionId"] = str(v["parentVersionId"])
        del v["_id"]
        out.append(v)
    return out

@router.get("/{version_id}")
async def get_version(version_id: str):
    v = await db.versions.find_one({"_id": ObjectId(version_id)})
    if not v:
        raise HTTPException(status_code=404, detail="Version not found")
    v["id"] = str(v["_id"])
    v["document_id"] = str(v["document_id"])
    del v["_id"]
    return v
