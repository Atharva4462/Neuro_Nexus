# routers/projects.py
from fastapi import APIRouter, HTTPException, Depends
from schemas.project import (
    ProjectCreate, ProjectUpdate, ProjectResponse, ProjectListItem,
    InviteMember, ProjectInvitationResponse, AcceptInvitation, RejectInvitation,
    RemoveMember, InvitationsResponse, ProjectMemberInfo
)
from db.mongo import db
from bson import ObjectId
from datetime import datetime
from routers.auth import get_current_user
from typing import List
from utils.project_blockchain import (
    timestamp_project_creation,
    timestamp_project_update,
    timestamp_contribution,
    timestamp_milestone,
    timestamp_collaboration_agreement
)

router = APIRouter(prefix="/projects", tags=["projects"])

# ==================== PROJECT CRUD ====================

@router.post("/create", response_model=ProjectResponse)
async def create_project(payload: ProjectCreate, current_user: dict = Depends(get_current_user)):
    """
    Create a new project (individual or group)
    """
    try:
        user_id = ObjectId(current_user["id"])
        user_name = current_user.get("name", "Unknown User")
        
        # Create project document
        project_doc = {
            "title": payload.title,
            "description": payload.description,
            "type": payload.type,
            "created_by": user_id,
            "created_by_name": user_name,
            "status": "active",
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow(),
            "tags": payload.tags or [],
            "visibility": payload.visibility,
            "is_public": payload.is_public,
            "member_count": 1
        }
        
        result = await db.projects.insert_one(project_doc)
        project_id = result.inserted_id
        
        # Add creator as admin member
        member_doc = {
            "project_id": project_id,
            "user_id": user_id,
            "user_name": user_name,
            "user_email": current_user.get("email", ""),
            "role": "admin",
            "joined_at": datetime.utcnow(),
            "invited_by": user_id,
            "status": "active"
        }
        await db.project_members.insert_one(member_doc)
        
        # 🔗 BLOCKCHAIN: Timestamp project creation for IP protection
        try:
            blockchain_proof = await timestamp_project_creation(
                project_id=str(project_id),
                title=payload.title,
                description=payload.description,
                creator_id=str(user_id),
                creator_name=user_name
            )
            
            # Store blockchain proof in project
            await db.projects.update_one(
                {"_id": project_id},
                {"$set": {"blockchain_proof": blockchain_proof}}
            )
            
            # Create initial project history entry
            history_entry = {
                "project_id": project_id,
                "action": "project_created",
                "action_type": "creation",
                "user_id": user_id,
                "user_name": user_name,
                "timestamp": datetime.utcnow(),
                "blockchain_proof": blockchain_proof,
                "details": {
                    "title": payload.title,
                    "type": payload.type,
                    "visibility": payload.visibility
                }
            }
            await db.project_history.insert_one(history_entry)
            
        except Exception as e:
            print(f"Error timestamping project creation: {e}")
            # Non-blocking: Continue even if blockchain fails
        
        # Return created project
        return ProjectResponse(
            id=str(project_id),
            title=project_doc["title"],
            description=project_doc["description"],
            type=project_doc["type"],
            created_by=str(user_id),
            created_by_name=user_name,
            status="active",
            created_at=project_doc["created_at"],
            updated_at=project_doc["updated_at"],
            tags=project_doc["tags"],
            visibility=project_doc["visibility"],
            is_public=project_doc["is_public"],
            member_count=1,
            members=[ProjectMemberInfo(
                user_id=str(user_id),
                user_name=user_name,
                user_email=current_user.get("email", ""),
                role="admin",
                joined_at=member_doc["joined_at"]
            )],
            user_role="admin"
        )
        
    except Exception as e:
        print(f"Error creating project: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to create project: {str(e)}")

@router.get("/my-projects", response_model=List[ProjectListItem])
async def get_my_projects(
    type: str = None,  # Filter by individual or group
    current_user: dict = Depends(get_current_user)
):
    """
    Get all projects where user is a member
    """
    try:
        user_id = ObjectId(current_user["id"])
        
        # Find all memberships for this user
        memberships = await db.project_members.find({
            "user_id": user_id,
            "status": "active"
        }).to_list(100)
        
        if not memberships:
            return []
        
        # Get all project IDs
        project_ids = [m["project_id"] for m in memberships]
        
        # Build query
        query = {
            "_id": {"$in": project_ids},
            "status": "active"
        }
        if type:
            query["type"] = type
        
        # Get projects
        projects = await db.projects.find(query).sort("updated_at", -1).to_list(100)
        
        # Create membership map for quick lookup
        membership_map = {str(m["project_id"]): m["role"] for m in memberships}
        
        # Format response
        project_list = []
        for project in projects:
            project_id = str(project["_id"])
            project_list.append(ProjectListItem(
                id=project_id,
                title=project["title"],
                description=project.get("description"),
                type=project["type"],
                created_by_name=project["created_by_name"],
                status=project["status"],
                updated_at=project["updated_at"],
                member_count=project.get("member_count", 1),
                user_role=membership_map.get(project_id, "viewer"),
                tags=project.get("tags", []),
                is_public=project.get("is_public", False)
            ))
        
        return project_list
        
    except Exception as e:
        print(f"Error fetching projects: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to fetch projects: {str(e)}")

@router.get("/{project_id}", response_model=ProjectResponse)
async def get_project_details(project_id: str, current_user: dict = Depends(get_current_user)):
    """
    Get detailed project information including members
    """
    try:
        user_id = ObjectId(current_user["id"])
        proj_id = ObjectId(project_id)
        
        # Check if user is a member
        membership = await db.project_members.find_one({
            "project_id": proj_id,
            "user_id": user_id,
            "status": "active"
        })
        
        if not membership:
            raise HTTPException(status_code=403, detail="You are not a member of this project")
        
        # Get project
        project = await db.projects.find_one({"_id": proj_id})
        if not project:
            raise HTTPException(status_code=404, detail="Project not found")
        
        # Get all members
        members_cursor = db.project_members.find({
            "project_id": proj_id,
            "status": "active"
        }).sort("joined_at", 1)
        members_list = await members_cursor.to_list(100)
        
        members = [
            ProjectMemberInfo(
                user_id=str(m["user_id"]),
                user_name=m["user_name"],
                user_email=m["user_email"],
                role=m["role"],
                joined_at=m["joined_at"]
            )
            for m in members_list
        ]
        
        return ProjectResponse(
            id=str(project["_id"]),
            title=project["title"],
            description=project.get("description"),
            type=project["type"],
            created_by=str(project["created_by"]),
            created_by_name=project["created_by_name"],
            status=project["status"],
            created_at=project["created_at"],
            updated_at=project["updated_at"],
            tags=project.get("tags", []),
            visibility=project.get("visibility", "private"),
            is_public=project.get("is_public", False),
            member_count=len(members),
            members=members,
            user_role=membership["role"]
        )
        
    except HTTPException:
        raise
    except Exception as e:
        print(f"Error fetching project details: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to fetch project: {str(e)}")

@router.put("/{project_id}", response_model=ProjectResponse)
async def update_project(
    project_id: str,
    payload: ProjectUpdate,
    current_user: dict = Depends(get_current_user)
):
    """
    Update project details (admin only)
    """
    try:
        user_id = ObjectId(current_user["id"])
        proj_id = ObjectId(project_id)
        
        # Check if user is admin
        membership = await db.project_members.find_one({
            "project_id": proj_id,
            "user_id": user_id,
            "role": "admin",
            "status": "active"
        })
        
        if not membership:
            raise HTTPException(status_code=403, detail="Only admins can update projects")
        
        # Build update document
        update_doc = {"updated_at": datetime.utcnow()}
        if payload.title is not None:
            update_doc["title"] = payload.title
        if payload.description is not None:
            update_doc["description"] = payload.description
        if payload.tags is not None:
            update_doc["tags"] = payload.tags
        if payload.visibility is not None:
            update_doc["visibility"] = payload.visibility
        if payload.is_public is not None:
            update_doc["is_public"] = payload.is_public
        
        # Update project
        result = await db.projects.update_one(
            {"_id": proj_id},
            {"$set": update_doc}
        )
        
        if result.modified_count == 0:
            raise HTTPException(status_code=404, detail="Project not found")
        
        # Return updated project
        return await get_project_details(project_id, current_user)
        
    except HTTPException:
        raise
    except Exception as e:
        print(f"Error updating project: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to update project: {str(e)}")

@router.delete("/{project_id}")
async def archive_project(project_id: str, current_user: dict = Depends(get_current_user)):
    """
    Archive a project (admin only, soft delete)
    """
    try:
        user_id = ObjectId(current_user["id"])
        proj_id = ObjectId(project_id)
        
        # Check if user is admin
        membership = await db.project_members.find_one({
            "project_id": proj_id,
            "user_id": user_id,
            "role": "admin",
            "status": "active"
        })
        
        if not membership:
            raise HTTPException(status_code=403, detail="Only admins can archive projects")
        
        # Archive project
        result = await db.projects.update_one(
            {"_id": proj_id},
            {"$set": {"status": "archived", "updated_at": datetime.utcnow()}}
        )
        
        if result.modified_count == 0:
            raise HTTPException(status_code=404, detail="Project not found")
        
        return {"success": True, "message": "Project archived successfully"}
        
    except HTTPException:
        raise
    except Exception as e:
        print(f"Error archiving project: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to archive project: {str(e)}")

# ==================== MEMBER MANAGEMENT ====================

@router.get("/{project_id}/members", response_model=List[ProjectMemberInfo])
async def get_project_members(project_id: str, current_user: dict = Depends(get_current_user)):
    """
    Get all members of a project
    """
    try:
        user_id = ObjectId(current_user["id"])
        proj_id = ObjectId(project_id)
        
        # Check if user is a member
        membership = await db.project_members.find_one({
            "project_id": proj_id,
            "user_id": user_id,
            "status": "active"
        })
        
        if not membership:
            raise HTTPException(status_code=403, detail="You are not a member of this project")
        
        # Get all members
        members_cursor = db.project_members.find({
            "project_id": proj_id,
            "status": "active"
        }).sort("joined_at", 1)
        members_list = await members_cursor.to_list(100)
        
        return [
            ProjectMemberInfo(
                user_id=str(m["user_id"]),
                user_name=m["user_name"],
                user_email=m["user_email"],
                role=m["role"],
                joined_at=m["joined_at"]
            )
            for m in members_list
        ]
        
    except HTTPException:
        raise
    except Exception as e:
        print(f"Error fetching members: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to fetch members: {str(e)}")

@router.post("/{project_id}/invite")
async def invite_member(
    project_id: str,
    payload: InviteMember,
    current_user: dict = Depends(get_current_user)
):
    """
    Invite a user to join the project (admin/editor only for group projects)
    """
    try:
        user_id = ObjectId(current_user["id"])
        proj_id = ObjectId(project_id)
        
        # Check if user has permission to invite (admin or editor)
        membership = await db.project_members.find_one({
            "project_id": proj_id,
            "user_id": user_id,
            "status": "active"
        })
        
        if not membership:
            raise HTTPException(status_code=403, detail="You are not a member of this project")
        
        if membership["role"] not in ["admin", "editor"]:
            raise HTTPException(status_code=403, detail="Only admins and editors can invite members")
        
        # Get project details
        project = await db.projects.find_one({"_id": proj_id})
        if not project:
            raise HTTPException(status_code=404, detail="Project not found")
        
        # Find invitee by email
        invitee = await db.users.find_one({"email": payload.invitee_email})
        if not invitee:
            raise HTTPException(status_code=404, detail="User with that email not found")
        
        invitee_id = invitee["_id"]
        
        # Check if already a member
        existing_member = await db.project_members.find_one({
            "project_id": proj_id,
            "user_id": invitee_id,
            "status": "active"
        })
        if existing_member:
            raise HTTPException(status_code=400, detail="User is already a member")
        
        # Check if invitation already exists
        existing_invitation = await db.project_invitations.find_one({
            "project_id": proj_id,
            "invitee_id": invitee_id,
            "status": "pending"
        })
        if existing_invitation:
            raise HTTPException(status_code=400, detail="Invitation already sent")
        
        # Create invitation
        invitation_doc = {
            "project_id": proj_id,
            "project_title": project["title"],
            "inviter_id": user_id,
            "inviter_name": current_user.get("name", "Unknown"),
            "invitee_id": invitee_id,
            "invitee_name": invitee.get("name", "Unknown"),
            "invitee_email": payload.invitee_email,
            "role": payload.role,
            "message": payload.message,
            "status": "pending",
            "created_at": datetime.utcnow(),
            "responded_at": None
        }
        
        result = await db.project_invitations.insert_one(invitation_doc)
        
        return {
            "success": True,
            "message": f"Invitation sent to {payload.invitee_email}",
            "invitation_id": str(result.inserted_id)
        }
        
    except HTTPException:
        raise
    except Exception as e:
        print(f"Error inviting member: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to send invitation: {str(e)}")

@router.post("/remove-member")
async def remove_member(payload: RemoveMember, current_user: dict = Depends(get_current_user)):
    """
    Remove a member from the project (admin only)
    """
    try:
        user_id = ObjectId(current_user["id"])
        proj_id = ObjectId(payload.project_id)
        target_user_id = ObjectId(payload.user_id)
        
        # Check if user is admin
        membership = await db.project_members.find_one({
            "project_id": proj_id,
            "user_id": user_id,
            "role": "admin",
            "status": "active"
        })
        
        if not membership:
            raise HTTPException(status_code=403, detail="Only admins can remove members")
        
        # Cannot remove yourself if you're the only admin
        if str(target_user_id) == str(user_id):
            admin_count = await db.project_members.count_documents({
                "project_id": proj_id,
                "role": "admin",
                "status": "active"
            })
            if admin_count == 1:
                raise HTTPException(status_code=400, detail="Cannot remove the only admin")
        
        # Remove member
        result = await db.project_members.update_one(
            {"project_id": proj_id, "user_id": target_user_id},
            {"$set": {"status": "removed"}}
        )
        
        if result.modified_count == 0:
            raise HTTPException(status_code=404, detail="Member not found")
        
        # Update member count
        active_count = await db.project_members.count_documents({
            "project_id": proj_id,
            "status": "active"
        })
        await db.projects.update_one(
            {"_id": proj_id},
            {"$set": {"member_count": active_count}}
        )
        
        return {"success": True, "message": "Member removed successfully"}
        
    except HTTPException:
        raise
    except Exception as e:
        print(f"Error removing member: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to remove member: {str(e)}")

# ==================== INVITATION MANAGEMENT ====================

@router.get("/invitations/pending", response_model=InvitationsResponse)
async def get_pending_invitations(current_user: dict = Depends(get_current_user)):
    """
    Get all pending project invitations for current user
    """
    try:
        user_id = ObjectId(current_user["id"])
        
        # Get pending invitations
        invitations_cursor = db.project_invitations.find({
            "invitee_id": user_id,
            "status": "pending"
        }).sort("created_at", -1)
        invitations_list = await invitations_cursor.to_list(100)
        
        invitations = [
            ProjectInvitationResponse(
                id=str(inv["_id"]),
                project_id=str(inv["project_id"]),
                project_title=inv["project_title"],
                inviter_id=str(inv["inviter_id"]),
                inviter_name=inv["inviter_name"],
                invitee_id=str(inv["invitee_id"]),
                invitee_name=inv["invitee_name"],
                invitee_email=inv["invitee_email"],
                role=inv["role"],
                message=inv["message"],
                status=inv["status"],
                created_at=inv["created_at"]
            )
            for inv in invitations_list
        ]
        
        return InvitationsResponse(
            invitations=invitations,
            count=len(invitations)
        )
        
    except Exception as e:
        print(f"Error fetching invitations: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to fetch invitations: {str(e)}")

@router.post("/invitations/accept")
async def accept_invitation(payload: AcceptInvitation, current_user: dict = Depends(get_current_user)):
    """
    Accept a project invitation
    """
    try:
        user_id = ObjectId(current_user["id"])
        invitation_id = ObjectId(payload.invitation_id)
        
        # Get invitation
        invitation = await db.project_invitations.find_one({
            "_id": invitation_id,
            "invitee_id": user_id,
            "status": "pending"
        })
        
        if not invitation:
            raise HTTPException(status_code=404, detail="Invitation not found")
        
        # Add user to project members
        member_doc = {
            "project_id": invitation["project_id"],
            "user_id": user_id,
            "user_name": current_user.get("name", "Unknown"),
            "user_email": current_user.get("email", ""),
            "role": invitation["role"],
            "joined_at": datetime.utcnow(),
            "invited_by": invitation["inviter_id"],
            "status": "active"
        }
        await db.project_members.insert_one(member_doc)
        
        # Update invitation status
        await db.project_invitations.update_one(
            {"_id": invitation_id},
            {"$set": {"status": "accepted", "responded_at": datetime.utcnow()}}
        )
        
        # Update project member count
        member_count = await db.project_members.count_documents({
            "project_id": invitation["project_id"],
            "status": "active"
        })
        await db.projects.update_one(
            {"_id": invitation["project_id"]},
            {"$set": {"member_count": member_count, "updated_at": datetime.utcnow()}}
        )
        
        return {
            "success": True,
            "message": f"You joined {invitation['project_title']}",
            "project_id": str(invitation["project_id"])
        }
        
    except HTTPException:
        raise
    except Exception as e:
        print(f"Error accepting invitation: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to accept invitation: {str(e)}")

@router.post("/invitations/reject")
async def reject_invitation(payload: RejectInvitation, current_user: dict = Depends(get_current_user)):
    """
    Reject a project invitation
    """
    try:
        user_id = ObjectId(current_user["id"])
        invitation_id = ObjectId(payload.invitation_id)
        
        # Update invitation status
        result = await db.project_invitations.update_one(
            {"_id": invitation_id, "invitee_id": user_id, "status": "pending"},
            {"$set": {"status": "rejected", "responded_at": datetime.utcnow()}}
        )
        
        if result.modified_count == 0:
            raise HTTPException(status_code=404, detail="Invitation not found")
        
        return {"success": True, "message": "Invitation rejected"}
        
    except HTTPException:
        raise
    except Exception as e:
        print(f"Error rejecting invitation: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to reject invitation: {str(e)}")

# ==================== PUBLIC PROFILE ENDPOINTS ====================

@router.get("/user/{user_id}/public", response_model=List[ProjectListItem])
async def get_user_public_projects(user_id: str):
    """
    Get all public projects for a specific user (for viewing their public profile)
    """
    try:
        target_user_id = ObjectId(user_id)
        
        # Verify user exists
        user = await db.users.find_one({"_id": target_user_id})
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        
        # Find all memberships for this user
        memberships = await db.project_members.find({
            "user_id": target_user_id,
            "status": "active"
        }).to_list(100)
        
        if not memberships:
            return []
        
        # Get all project IDs
        project_ids = [m["project_id"] for m in memberships]
        
        # Get only public projects
        projects = await db.projects.find({
            "_id": {"$in": project_ids},
            "visibility": "public",
            "status": "active"
        }).sort("updated_at", -1).to_list(100)
        
        # Create membership map for quick lookup
        membership_map = {str(m["project_id"]): m["role"] for m in memberships}
        
        # Format response
        project_list = []
        for project in projects:
            project_id = str(project["_id"])
            project_list.append(ProjectListItem(
                id=project_id,
                title=project["title"],
                description=project.get("description"),
                type=project["type"],
                created_by_name=project["created_by_name"],
                status=project["status"],
                updated_at=project["updated_at"],
                member_count=project.get("member_count", 1),
                user_role=membership_map.get(project_id, "viewer"),
                tags=project.get("tags", []),
                is_public=project.get("is_public", False)
            ))
        
        return project_list
        
    except HTTPException:
        raise
    except Exception as e:
        print(f"Error fetching user public projects: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to fetch projects: {str(e)}")

@router.put("/{project_id}/toggle-public")
async def toggle_project_public(
    project_id: str,
    is_public: bool,
    current_user: dict = Depends(get_current_user)
):
    """
    Toggle project public status (admin only)
    Public projects are visible to all users but read-only
    """
    try:
        user_id = ObjectId(current_user["id"])
        proj_id = ObjectId(project_id)
        
        # Check if user is admin
        membership = await db.project_members.find_one({
            "project_id": proj_id,
            "user_id": user_id,
            "role": "admin",
            "status": "active"
        })
        
        if not membership:
            raise HTTPException(status_code=403, detail="Only admins can change project visibility")
        
        # Update project public status
        result = await db.projects.update_one(
            {"_id": proj_id},
            {"$set": {"is_public": is_public, "updated_at": datetime.utcnow()}}
        )
        
        if result.modified_count == 0:
            raise HTTPException(status_code=404, detail="Project not found")
        
        return {
            "success": True,
            "message": f"Project is now {'public' if is_public else 'private'}",
            "is_public": is_public
        }
        
    except HTTPException:
        raise
    except Exception as e:
        print(f"Error toggling project visibility: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# ==================== BLOCKCHAIN & IP PROTECTION ENDPOINTS ====================

@router.get("/{project_id}/history")
async def get_project_history(
    project_id: str,
    current_user: dict = Depends(get_current_user)
):
    """
    Get complete project history with blockchain proofs
    Essential for IP protection and patent applications
    """
    try:
        project_obj_id = ObjectId(project_id)
        
        # Verify user has access to project
        membership = await db.project_members.find_one({
            "project_id": project_obj_id,
            "user_id": ObjectId(current_user["id"]),
            "status": "active"
        })
        
        if not membership:
            raise HTTPException(status_code=403, detail="Access denied")
        
        # Get all history entries
        history = await db.project_history.find({
            "project_id": project_obj_id
        }).sort("timestamp", 1).to_list(1000)
        
        # Format response
        formatted_history = []
        for entry in history:
            formatted_entry = {
                "id": str(entry["_id"]),
                "action": entry["action"],
                "action_type": entry["action_type"],
                "user_id": str(entry["user_id"]),
                "user_name": entry["user_name"],
                "timestamp": entry["timestamp"].isoformat(),
                "details": entry.get("details", {}),
                "blockchain_proof": entry.get("blockchain_proof")
            }
            formatted_history.append(formatted_entry)
        
        return {
            "project_id": project_id,
            "history_count": len(formatted_history),
            "history": formatted_history
        }
        
    except HTTPException:
        raise
    except Exception as e:
        print(f"Error fetching project history: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/{project_id}/contributions")
async def get_project_contributions(
    project_id: str,
    current_user: dict = Depends(get_current_user)
):
    """
    Get contribution breakdown by collaborator with blockchain proofs
    Essential for determining IP ownership percentages
    """
    try:
        project_obj_id = ObjectId(project_id)
        
        # Verify access
        membership = await db.project_members.find_one({
            "project_id": project_obj_id,
            "user_id": ObjectId(current_user["id"]),
            "status": "active"
        })
        
        if not membership:
            raise HTTPException(status_code=403, detail="Access denied")
        
        # Get all members
        members = await db.project_members.find({
            "project_id": project_obj_id,
            "status": "active"
        }).to_list(100)
        
        # Get contribution history
        contributions = await db.project_history.find({
            "project_id": project_obj_id,
            "action_type": "contribution"
        }).to_list(1000)
        
        # Calculate contribution stats per user
        contribution_map = {}
        for member in members:
            user_id = str(member["user_id"])
            contribution_map[user_id] = {
                "user_id": user_id,
                "user_name": member["user_name"],
                "user_email": member.get("user_email", ""),
                "role": member["role"],
                "joined_at": member["joined_at"].isoformat(),
                "contribution_count": 0,
                "contributions": [],
                "blockchain_proofs": []
            }
        
        # Aggregate contributions
        for contrib in contributions:
            user_id = str(contrib["user_id"])
            if user_id in contribution_map:
                contribution_map[user_id]["contribution_count"] += 1
                contribution_map[user_id]["contributions"].append({
                    "action": contrib["action"],
                    "timestamp": contrib["timestamp"].isoformat(),
                    "details": contrib.get("details", {})
                })
                if contrib.get("blockchain_proof"):
                    contribution_map[user_id]["blockchain_proofs"].append({
                        "tx_hash": contrib["blockchain_proof"].get("tx_hash"),
                        "timestamp": contrib["blockchain_proof"].get("timestamp"),
                        "verified": contrib["blockchain_proof"].get("verified", False)
                    })
        
        # Calculate percentages
        total_contributions = sum(c["contribution_count"] for c in contribution_map.values())
        for user_id in contribution_map:
            count = contribution_map[user_id]["contribution_count"]
            contribution_map[user_id]["contribution_percentage"] = (
                round((count / total_contributions * 100), 2) if total_contributions > 0 else 0
            )
        
        return {
            "project_id": project_id,
            "total_contributions": total_contributions,
            "contributors": list(contribution_map.values())
        }
        
    except HTTPException:
        raise
    except Exception as e:
        print(f"Error fetching contributions: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/{project_id}/milestone")
async def create_milestone(
    project_id: str,
    payload: dict,
    current_user: dict = Depends(get_current_user)
):
    """
    Create a milestone with blockchain timestamp
    Important for showing project progress in IP applications
    """
    try:
        project_obj_id = ObjectId(project_id)
        user_id = ObjectId(current_user["id"])
        user_name = current_user.get("name", "Unknown User")
        
        milestone_title = payload.get("milestone_title", "")
        milestone_description = payload.get("milestone_description", "")
        
        # Verify user has access
        membership = await db.project_members.find_one({
            "project_id": project_obj_id,
            "user_id": user_id,
            "status": "active"
        })
        
        if not membership:
            raise HTTPException(status_code=403, detail="Access denied")
        
        # Timestamp milestone on blockchain
        milestone_data = {
            "title": milestone_title,
            "description": milestone_description
        }
        
        try:
            blockchain_proof = await timestamp_milestone(
                project_id=project_id,
                milestone_title=milestone_title,
                milestone_description=milestone_description,
                milestone_data=milestone_data,
                user_id=str(user_id),
                user_name=user_name
            )
        except Exception as blockchain_error:
            print(f"Blockchain error: {blockchain_error}")
            # Continue even if blockchain fails
            blockchain_proof = {
                "success": False,
                "verified": False,
                "error": str(blockchain_error)
            }
        
        # Create history entry for milestone
        history_entry = {
            "project_id": project_obj_id,
            "action": "milestone_achieved",
            "action_type": "milestone",
            "user_id": user_id,
            "user_name": user_name,
            "timestamp": datetime.utcnow(),
            "blockchain_proof": blockchain_proof,
            "details": {
                "title": milestone_title,
                "description": milestone_description
            }
        }
        result = await db.project_history.insert_one(history_entry)
        
        # Also record as contribution for IP ownership tracking
        contribution_proof = await timestamp_contribution(
            project_id=project_id,
            contribution_type="milestone_created",
            contribution_data=milestone_data,
            contributor_id=str(user_id),
            contributor_name=user_name
        )
        
        contribution_entry = {
            "project_id": project_obj_id,
            "action": "milestone_created",
            "action_type": "contribution",
            "user_id": user_id,
            "user_name": user_name,
            "timestamp": datetime.utcnow(),
            "blockchain_proof": contribution_proof,
            "details": {
                "milestone_title": milestone_title,
                "contribution_type": "milestone"
            }
        }
        await db.project_history.insert_one(contribution_entry)
        
        return {
            "success": True,
            "milestone_id": str(result.inserted_id),
            "blockchain_verified": blockchain_proof.get("verified", False),
            "blockchain_proof": blockchain_proof,
            "tx_hash": blockchain_proof.get("tx_hash"),
            "timestamp": blockchain_proof.get("timestamp")
        }
        
    except HTTPException:
        raise
    except Exception as e:
        import traceback
        print(f"Error creating milestone: {e}")
        print(traceback.format_exc())
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/{project_id}/ip-certificate")
async def generate_ip_certificate(
    project_id: str,
    current_user: dict = Depends(get_current_user)
):
    """
    Generate IP protection certificate with complete blockchain proof
    For patent applications and intellectual property claims
    """
    try:
        project_obj_id = ObjectId(project_id)
        
        # Verify access
        membership = await db.project_members.find_one({
            "project_id": project_obj_id,
            "user_id": ObjectId(current_user["id"]),
            "status": "active"
        })
        
        if not membership:
            raise HTTPException(status_code=403, detail="Access denied")
        
        # Get project details
        project = await db.projects.find_one({"_id": project_obj_id})
        if not project:
            raise HTTPException(status_code=404, detail="Project not found")
        
        # Get all members
        members = await db.project_members.find({
            "project_id": project_obj_id,
            "status": "active"
        }).to_list(100)
        
        # Get complete history
        history = await db.project_history.find({
            "project_id": project_obj_id
        }).sort("timestamp", 1).to_list(1000)
        
        # Get contribution stats
        contribution_map = {}
        for member in members:
            user_id = str(member["user_id"])
            contribution_map[user_id] = {
                "name": member["user_name"],
                "email": member.get("user_email", ""),
                "role": member["role"],
                "joined_at": member["joined_at"].isoformat(),
                "contributions": 0
            }
        
        for entry in history:
            if entry.get("action_type") == "contribution":
                user_id = str(entry["user_id"])
                if user_id in contribution_map:
                    contribution_map[user_id]["contributions"] += 1
        
        # Calculate percentages
        total = sum(c["contributions"] for c in contribution_map.values())
        for user_id in contribution_map:
            count = contribution_map[user_id]["contributions"]
            contribution_map[user_id]["percentage"] = (
                round((count / total * 100), 2) if total > 0 else 0
            )
        
        # Compile certificate data
        certificate = {
            "project_id": project_id,
            "project_title": project["title"],
            "project_description": project["description"],
            "created_at": project["created_at"].isoformat(),
            "last_updated": project["updated_at"].isoformat(),
            "blockchain_proof": project.get("blockchain_proof"),
            "total_history_entries": len(history),
            "verified_entries": sum(1 for h in history if h.get("blockchain_proof", {}).get("verified")),
            "collaborators": list(contribution_map.values()),
            "timeline": [
                {
                    "action": h["action"],
                    "user": h["user_name"],
                    "timestamp": h["timestamp"].isoformat(),
                    "blockchain_verified": h.get("blockchain_proof", {}).get("verified", False),
                    "tx_hash": h.get("blockchain_proof", {}).get("tx_hash")
                }
                for h in history[:50]  # Last 50 entries
            ],
            "generated_at": datetime.utcnow().isoformat(),
            "generated_by": current_user.get("name", "Unknown")
        }
        
        return certificate
        
    except HTTPException:
        raise
    except Exception as e:
        print(f"Error generating IP certificate: {e}")
        raise HTTPException(status_code=500, detail=str(e))
