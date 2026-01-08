"""
Quick test script to verify blockchain integration
"""
import asyncio
import json
from utils.blockchain import timestamp_publication_on_blockchain, verify_publication_on_blockchain, get_blockchain_status

async def test_blockchain():
    print("=" * 60)
    print("🧪 Testing Blockchain Integration")
    print("=" * 60)
    
    # Test 1: Check status
    print("\n1️⃣ Testing Blockchain Status...")
    status = get_blockchain_status()
    print(f"   Mode: {status['mode']}")
    print(f"   Network: {status['network']}")
    print(f"   Timestamp: {status['timestamp']}")
    
    # Test 2: Timestamp a publication
    print("\n2️⃣ Testing Publication Timestamping...")
    result = await timestamp_publication_on_blockchain(
        publication_id="test_pub_123",
        title="Test Research Paper: AI in Healthcare",
        content="This is a groundbreaking research paper about AI applications in medical diagnostics...",
        author_id="test_author_456"
    )
    
    print(f"   Success: {result.get('success', False)}")
    print(f"   Transaction Hash: {result.get('tx_hash', 'N/A')}")
    print(f"   Block Number: {result.get('block_number', 'N/A')}")
    print(f"   Content Hash: {result.get('content_hash', 'N/A')}")
    print(f"   Mode: {result.get('mode', 'N/A')}")
    
    # Test 3: Verify the transaction
    if result.get('tx_hash'):
        print("\n3️⃣ Testing Transaction Verification...")
        verification = verify_publication_on_blockchain(result['tx_hash'])
        print(f"   Verified: {verification.get('verified', False)}")
        print(f"   Status: {verification.get('status', 'N/A')}")
        print(f"   Mode: {verification.get('mode', 'N/A')}")
    
    print("\n" + "=" * 60)
    print("✅ All Tests Completed!")
    print("=" * 60)
    
    # Print full result for reference
    print("\n📋 Full Publication Blockchain Proof:")
    print(json.dumps(result, indent=2))

if __name__ == "__main__":
    asyncio.run(test_blockchain())
