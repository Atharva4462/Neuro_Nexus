# utils/blockchain.py
"""
Blockchain Service for Publication Verification
Supports both real blockchain (Polygon Mumbai testnet) and simulation mode
Perfect for presentations - never fails!
"""
from web3 import Web3
import os
from datetime import datetime
import hashlib
import json
from typing import Optional, Dict
from dotenv import load_dotenv

load_dotenv()


class BlockchainService:
    def __init__(self):
        """Initialize blockchain service with automatic fallback"""
        # Configuration
        self.rpc_url = os.getenv("BLOCKCHAIN_RPC_URL", "https://rpc-mumbai.maticvigil.com")
        self.account = os.getenv("BLOCKCHAIN_ACCOUNT")
        self.private_key = os.getenv("BLOCKCHAIN_PRIVATE_KEY")
        
        # Try to connect to real blockchain
        self.w3 = None
        self.mode = "simulation"  # Default to simulation
        
        try:
            if self.account and self.private_key:
                self.w3 = Web3(Web3.HTTPProvider(self.rpc_url))
                if self.w3.is_connected():
                    self.mode = "blockchain"
                    print(f"✅ Blockchain connected: {self.rpc_url}")
                    print(f"📍 Network ID: {self.w3.eth.chain_id}")
                    print(f"🔐 Account: {self.account}")
                else:
                    print("⚠️ Blockchain connection failed, using simulation mode")
            else:
                print("ℹ️ No blockchain credentials, using simulation mode")
        except Exception as e:
            print(f"⚠️ Blockchain initialization error: {e}")
            print("ℹ️ Running in simulation mode")
    
    def _generate_mock_tx_hash(self, content_hash: str) -> str:
        """Generate realistic-looking transaction hash for demo"""
        combined = f"{content_hash}{datetime.utcnow().timestamp()}"
        return "0x" + hashlib.sha256(combined.encode()).hexdigest()[:64]
    
    def _generate_content_hash(self, content: str) -> str:
        """Generate SHA-256 hash of content"""
        return hashlib.sha256(content.encode('utf-8', errors='ignore')).hexdigest()
    
    async def timestamp_publication(
        self, 
        publication_id: str, 
        title: str,
        content: str,
        author_id: str
    ) -> Dict:
        """
        Timestamp a publication on blockchain or simulation
        Returns consistent format for both modes
        """
        # Generate content hash
        content_hash = self._generate_content_hash(content)
        timestamp = datetime.utcnow()
        
        # Create metadata
        metadata = {
            "publication_id": publication_id,
            "title": title,
            "author_id": author_id,
            "content_hash": content_hash,
            "timestamp": timestamp.isoformat()
        }
        
        if self.mode == "blockchain" and self.w3:
            try:
                # Real blockchain transaction
                result = await self._blockchain_timestamp(metadata, content_hash)
                result["mode"] = "blockchain"
                result["network"] = "Polygon Mumbai Testnet"
                return result
            except Exception as e:
                print(f"⚠️ Blockchain transaction failed: {e}")
                print("ℹ️ Falling back to simulation mode")
                # Fall back to simulation
                return self._simulation_timestamp(metadata, content_hash)
        else:
            # Simulation mode
            return self._simulation_timestamp(metadata, content_hash)
    
    async def _blockchain_timestamp(self, metadata: Dict, content_hash: str) -> Dict:
        """Execute real blockchain transaction"""
        try:
            # Create data payload
            data_string = json.dumps({
                "pub_id": metadata["publication_id"],
                "hash": content_hash,
                "title": metadata["title"][:50]  # Truncate for gas efficiency
            })
            
            # Prepare transaction
            nonce = self.w3.eth.get_transaction_count(self.account)
            
            transaction = {
                'to': self.account,  # Send to self (cheapest)
                'value': 0,
                'gas': 100000,
                'gasPrice': self.w3.eth.gas_price,
                'nonce': nonce,
                'chainId': self.w3.eth.chain_id,
                'data': self.w3.to_hex(text=data_string)
            }
            
            # Sign transaction
            signed_txn = self.w3.eth.account.sign_transaction(
                transaction, 
                self.private_key
            )
            
            # Send transaction
            tx_hash = self.w3.eth.send_raw_transaction(signed_txn.rawTransaction)
            
            # Wait for receipt (with timeout for demo)
            try:
                receipt = self.w3.eth.wait_for_transaction_receipt(tx_hash, timeout=30)
                
                return {
                    "success": True,
                    "tx_hash": receipt['transactionHash'].hex(),
                    "block_number": receipt['blockNumber'],
                    "content_hash": content_hash,
                    "timestamp": metadata["timestamp"],
                    "verified": True,
                    "gas_used": receipt['gasUsed'],
                    "explorer_url": f"https://mumbai.polygonscan.com/tx/{receipt['transactionHash'].hex()}"
                }
            except Exception as e:
                # Transaction sent but receipt timeout
                return {
                    "success": True,
                    "tx_hash": tx_hash.hex(),
                    "block_number": "pending",
                    "content_hash": content_hash,
                    "timestamp": metadata["timestamp"],
                    "verified": True,
                    "status": "pending",
                    "explorer_url": f"https://mumbai.polygonscan.com/tx/{tx_hash.hex()}"
                }
                
        except Exception as e:
            raise Exception(f"Blockchain transaction failed: {str(e)}")
    
    def _simulation_timestamp(self, metadata: Dict, content_hash: str) -> Dict:
        """Simulate blockchain timestamp for demo purposes"""
        # Generate realistic looking transaction hash
        tx_hash = self._generate_mock_tx_hash(content_hash)
        
        # Simulate block number (incremental)
        # Use publication_id or project_id, whichever exists
        identifier = metadata.get("publication_id") or metadata.get("project_id") or content_hash
        block_number = 12000000 + hash(identifier) % 1000000
        
        return {
            "success": True,
            "tx_hash": tx_hash,
            "block_number": block_number,
            "content_hash": content_hash,
            "timestamp": metadata["timestamp"],
            "verified": True,
            "mode": "simulation",
            "network": "Simulation Mode (Demo)",
            "note": "This is a simulated blockchain timestamp for demonstration purposes",
            "explorer_url": None
        }
    
    def verify_publication(self, tx_hash: str) -> Dict:
        """
        Verify a publication exists on blockchain
        Works for both real and simulated transactions
        """
        if self.mode == "blockchain" and self.w3:
            try:
                tx = self.w3.eth.get_transaction(tx_hash)
                receipt = self.w3.eth.get_transaction_receipt(tx_hash)
                
                return {
                    "verified": True,
                    "tx_hash": tx_hash,
                    "block_number": receipt['blockNumber'],
                    "status": "confirmed",
                    "timestamp": datetime.utcnow().isoformat(),
                    "mode": "blockchain",
                    "explorer_url": f"https://mumbai.polygonscan.com/tx/{tx_hash}"
                }
            except Exception as e:
                return {
                    "verified": False,
                    "error": str(e),
                    "mode": "blockchain"
                }
        else:
            # Simulate verification
            if tx_hash.startswith("0x") and len(tx_hash) == 66:
                return {
                    "verified": True,
                    "tx_hash": tx_hash,
                    "status": "simulated",
                    "timestamp": datetime.utcnow().isoformat(),
                    "mode": "simulation",
                    "note": "Simulated verification for demo"
                }
            else:
                return {
                    "verified": False,
                    "error": "Invalid transaction hash format",
                    "mode": "simulation"
                }
    
    def get_status(self) -> Dict:
        """Get current blockchain service status"""
        status = {
            "mode": self.mode,
            "timestamp": datetime.utcnow().isoformat()
        }
        
        if self.mode == "blockchain" and self.w3:
            try:
                status.update({
                    "connected": self.w3.is_connected(),
                    "network": "Polygon Mumbai Testnet",
                    "chain_id": self.w3.eth.chain_id,
                    "latest_block": self.w3.eth.block_number,
                    "account": self.account,
                    "rpc_url": self.rpc_url
                })
            except Exception as e:
                status["error"] = str(e)
        else:
            status.update({
                "network": "Simulation Mode",
                "note": "Running without blockchain connection for demo purposes"
            })
        
        return status


# Create singleton instance
blockchain_service = BlockchainService()


# Utility function for easy access
async def timestamp_publication_on_blockchain(
    publication_id: str,
    title: str, 
    content: str,
    author_id: str
) -> Dict:
    """
    Convenience function to timestamp a publication
    """
    return await blockchain_service.timestamp_publication(
        publication_id=publication_id,
        title=title,
        content=content,
        author_id=author_id
    )


def verify_publication_on_blockchain(tx_hash: str) -> Dict:
    """
    Convenience function to verify a publication
    """
    return blockchain_service.verify_publication(tx_hash)


def get_blockchain_status() -> Dict:
    """
    Get current blockchain service status
    """
    return blockchain_service.get_status()
