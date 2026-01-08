"""
Blockchain-based Project Version Control for Intellectual Property Protection

This module provides comprehensive timestamping and verification for:
- Project creation and milestones
- Document updates and versions
- Contributor actions and contributions
- Project timeline for IP protection

Each action is timestamped on blockchain to provide immutable proof.
"""

from datetime import datetime
from typing import Dict, List, Optional
from bson import ObjectId
import hashlib
import json
from utils.blockchain import blockchain_service


class ProjectBlockchainService:
    """
    Service for blockchain-based project version control and IP protection
    """
    
    def __init__(self):
        self.blockchain = blockchain_service
    
    async def timestamp_project_creation(
        self,
        project_id: str,
        title: str,
        description: str,
        creator_id: str,
        creator_name: str
    ) -> Dict:
        """
        Timestamp project creation on blockchain
        Provides proof of project inception date
        """
        metadata = {
            "action": "project_created",
            "project_id": project_id,
            "title": title,
            "creator_id": creator_id,
            "creator_name": creator_name,
            "timestamp": datetime.utcnow().isoformat()
        }
        
        # Generate content hash
        content = f"{title}||{description}||{creator_id}||{metadata['timestamp']}"
        content_hash = hashlib.sha256(content.encode()).hexdigest()
        
        try:
            if self.blockchain.mode == "blockchain":
                result = await self.blockchain._blockchain_timestamp(metadata, content_hash)
            else:
                result = self.blockchain._simulation_timestamp(metadata, content_hash)
            
            return {
                "success": True,
                "action": "project_created",
                "tx_hash": result.get("tx_hash"),
                "block_number": result.get("block_number"),
                "content_hash": content_hash,
                "timestamp": metadata["timestamp"],
                "verified": True,
                "mode": result.get("mode", self.blockchain.mode),
                "metadata": metadata
            }
        except Exception as e:
            print(f"Error timestamping project creation: {e}")
            # Fallback to simulation
            result = self.blockchain._simulation_timestamp(metadata, content_hash)
            result["error"] = str(e)
            result["fallback"] = True
            return result
    
    async def timestamp_project_update(
        self,
        project_id: str,
        update_type: str,  # milestone, description, status, etc.
        update_data: Dict,
        user_id: str,
        user_name: str
    ) -> Dict:
        """
        Timestamp any project update
        Creates audit trail of changes
        """
        metadata = {
            "action": "project_updated",
            "project_id": project_id,
            "update_type": update_type,
            "user_id": user_id,
            "user_name": user_name,
            "timestamp": datetime.utcnow().isoformat()
        }
        
        # Generate content hash from update data
        content = json.dumps(update_data, sort_keys=True)
        content_hash = hashlib.sha256(content.encode()).hexdigest()
        
        try:
            if self.blockchain.mode == "blockchain":
                result = await self.blockchain._blockchain_timestamp(metadata, content_hash)
            else:
                result = self.blockchain._simulation_timestamp(metadata, content_hash)
            
            return {
                "success": True,
                "action": "project_updated",
                "update_type": update_type,
                "tx_hash": result.get("tx_hash"),
                "block_number": result.get("block_number"),
                "content_hash": content_hash,
                "timestamp": metadata["timestamp"],
                "verified": True,
                "mode": result.get("mode", self.blockchain.mode),
                "metadata": metadata,
                "update_data": update_data
            }
        except Exception as e:
            print(f"Error timestamping project update: {e}")
            result = self.blockchain._simulation_timestamp(metadata, content_hash)
            result["error"] = str(e)
            result["fallback"] = True
            return result
    
    async def timestamp_contribution(
        self,
        project_id: str,
        contribution_type: str,  # document_added, code_commit, comment, etc.
        contribution_data: Dict,
        contributor_id: str,
        contributor_name: str
    ) -> Dict:
        """
        Timestamp individual contributor actions
        Provides proof of contribution for IP claims
        """
        metadata = {
            "action": "contribution",
            "project_id": project_id,
            "contribution_type": contribution_type,
            "contributor_id": contributor_id,
            "contributor_name": contributor_name,
            "timestamp": datetime.utcnow().isoformat()
        }
        
        # Hash contribution details
        content = json.dumps(contribution_data, sort_keys=True)
        content_hash = hashlib.sha256(content.encode()).hexdigest()
        
        try:
            if self.blockchain.mode == "blockchain":
                result = await self.blockchain._blockchain_timestamp(metadata, content_hash)
            else:
                result = self.blockchain._simulation_timestamp(metadata, content_hash)
            
            return {
                "success": True,
                "action": "contribution",
                "contribution_type": contribution_type,
                "tx_hash": result.get("tx_hash"),
                "block_number": result.get("block_number"),
                "content_hash": content_hash,
                "timestamp": metadata["timestamp"],
                "verified": True,
                "mode": result.get("mode", self.blockchain.mode),
                "metadata": metadata,
                "contribution_data": contribution_data
            }
        except Exception as e:
            print(f"Error timestamping contribution: {e}")
            result = self.blockchain._simulation_timestamp(metadata, content_hash)
            result["error"] = str(e)
            result["fallback"] = True
            return result
    
    async def timestamp_milestone(
        self,
        project_id: str,
        milestone_title: str,
        milestone_description: str,
        milestone_data: Dict,
        user_id: str,
        user_name: str
    ) -> Dict:
        """
        Timestamp project milestones
        Important for showing project progress in IP applications
        """
        metadata = {
            "action": "milestone_achieved",
            "project_id": project_id,
            "milestone_title": milestone_title,
            "user_id": user_id,
            "user_name": user_name,
            "timestamp": datetime.utcnow().isoformat()
        }
        
        # Hash milestone data
        content = f"{milestone_title}||{milestone_description}||{json.dumps(milestone_data, sort_keys=True)}"
        content_hash = hashlib.sha256(content.encode()).hexdigest()
        
        try:
            if self.blockchain.mode == "blockchain":
                result = await self.blockchain._blockchain_timestamp(metadata, content_hash)
            else:
                result = self.blockchain._simulation_timestamp(metadata, content_hash)
            
            return {
                "success": True,
                "action": "milestone_achieved",
                "tx_hash": result.get("tx_hash"),
                "block_number": result.get("block_number"),
                "content_hash": content_hash,
                "timestamp": metadata["timestamp"],
                "verified": True,
                "mode": result.get("mode", self.blockchain.mode),
                "metadata": metadata,
                "milestone_data": milestone_data
            }
        except Exception as e:
            print(f"Error timestamping milestone: {e}")
            result = self.blockchain._simulation_timestamp(metadata, content_hash)
            result["error"] = str(e)
            result["fallback"] = True
            return result
    
    async def timestamp_document_version(
        self,
        project_id: str,
        document_id: str,
        version_number: int,
        content_snippet: str,
        author_id: str,
        author_name: str,
        changes_description: str
    ) -> Dict:
        """
        Timestamp document version in project
        Provides proof of document evolution
        """
        metadata = {
            "action": "document_version",
            "project_id": project_id,
            "document_id": document_id,
            "version_number": version_number,
            "author_id": author_id,
            "author_name": author_name,
            "changes": changes_description,
            "timestamp": datetime.utcnow().isoformat()
        }
        
        # Hash document content
        content = f"{document_id}||v{version_number}||{content_snippet}"
        content_hash = hashlib.sha256(content.encode()).hexdigest()
        
        try:
            if self.blockchain.mode == "blockchain":
                result = await self.blockchain._blockchain_timestamp(metadata, content_hash)
            else:
                result = self.blockchain._simulation_timestamp(metadata, content_hash)
            
            return {
                "success": True,
                "action": "document_version",
                "tx_hash": result.get("tx_hash"),
                "block_number": result.get("block_number"),
                "content_hash": content_hash,
                "timestamp": metadata["timestamp"],
                "verified": True,
                "mode": result.get("mode", self.blockchain.mode),
                "metadata": metadata
            }
        except Exception as e:
            print(f"Error timestamping document version: {e}")
            result = self.blockchain._simulation_timestamp(metadata, content_hash)
            result["error"] = str(e)
            result["fallback"] = True
            return result
    
    async def timestamp_collaboration_agreement(
        self,
        project_id: str,
        members: List[Dict],  # List of member info
        agreement_terms: Dict
    ) -> Dict:
        """
        Timestamp collaboration agreement
        Proves agreed terms and member roles at project start
        """
        metadata = {
            "action": "collaboration_agreement",
            "project_id": project_id,
            "member_count": len(members),
            "timestamp": datetime.utcnow().isoformat()
        }
        
        # Hash agreement
        content = json.dumps({
            "members": sorted([m["user_id"] for m in members]),
            "terms": agreement_terms
        }, sort_keys=True)
        content_hash = hashlib.sha256(content.encode()).hexdigest()
        
        try:
            if self.blockchain.mode == "blockchain":
                result = await self.blockchain._blockchain_timestamp(metadata, content_hash)
            else:
                result = self.blockchain._simulation_timestamp(metadata, content_hash)
            
            return {
                "success": True,
                "action": "collaboration_agreement",
                "tx_hash": result.get("tx_hash"),
                "block_number": result.get("block_number"),
                "content_hash": content_hash,
                "timestamp": metadata["timestamp"],
                "verified": True,
                "mode": result.get("mode", self.blockchain.mode),
                "metadata": metadata,
                "members": members
            }
        except Exception as e:
            print(f"Error timestamping collaboration agreement: {e}")
            result = self.blockchain._simulation_timestamp(metadata, content_hash)
            result["error"] = str(e)
            result["fallback"] = True
            return result
    
    def get_status(self) -> Dict:
        """Get current blockchain service status"""
        return self.blockchain.get_status()


# Singleton instance
project_blockchain_service = ProjectBlockchainService()


# Helper functions for easy access
async def timestamp_project_creation(project_id: str, title: str, description: str, 
                                     creator_id: str, creator_name: str) -> Dict:
    """Timestamp project creation"""
    return await project_blockchain_service.timestamp_project_creation(
        project_id, title, description, creator_id, creator_name
    )


async def timestamp_project_update(project_id: str, update_type: str, 
                                   update_data: Dict, user_id: str, user_name: str) -> Dict:
    """Timestamp project update"""
    return await project_blockchain_service.timestamp_project_update(
        project_id, update_type, update_data, user_id, user_name
    )


async def timestamp_contribution(project_id: str, contribution_type: str, 
                                contribution_data: Dict, contributor_id: str, 
                                contributor_name: str) -> Dict:
    """Timestamp individual contribution"""
    return await project_blockchain_service.timestamp_contribution(
        project_id, contribution_type, contribution_data, contributor_id, contributor_name
    )


async def timestamp_milestone(project_id: str, milestone_title: str, 
                              milestone_description: str, milestone_data: Dict,
                              user_id: str, user_name: str) -> Dict:
    """Timestamp project milestone"""
    return await project_blockchain_service.timestamp_milestone(
        project_id, milestone_title, milestone_description, milestone_data, user_id, user_name
    )


async def timestamp_document_version(project_id: str, document_id: str, version_number: int,
                                     content_snippet: str, author_id: str, author_name: str,
                                     changes_description: str) -> Dict:
    """Timestamp document version"""
    return await project_blockchain_service.timestamp_document_version(
        project_id, document_id, version_number, content_snippet, author_id, author_name, changes_description
    )


async def timestamp_collaboration_agreement(project_id: str, members: List[Dict], 
                                           agreement_terms: Dict) -> Dict:
    """Timestamp collaboration agreement"""
    return await project_blockchain_service.timestamp_collaboration_agreement(
        project_id, members, agreement_terms
    )


def get_blockchain_status() -> Dict:
    """Get blockchain service status"""
    return project_blockchain_service.get_status()
