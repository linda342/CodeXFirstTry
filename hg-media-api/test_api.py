#!/usr/bin/env python3
"""
Quick test script for HG Media API Integration
Run this after starting the API server to verify everything works.
"""

import asyncio
import httpx
import json
from datetime import datetime

BASE_URL = "http://localhost:8000"

async def test_api():
    """Test the API endpoints"""
    print("🧪 Testing HG Media API Integration Service")
    print("=" * 50)
    
    async with httpx.AsyncClient(timeout=30.0) as client:
        
        # Test 1: Health Check
        print("\n1️⃣ Testing Health Check...")
        try:
            response = await client.get(f"{BASE_URL}/api/v1/health")
            health_data = response.json()
            
            if health_data.get("status") == "healthy":
                print("✅ Health check passed")
                print(f"   Has token: {health_data.get('has_token')}")
            else:
                print("❌ Health check failed")
                print(f"   Status: {health_data.get('status')}")
                print(f"   Message: {health_data.get('message')}")
                return
                
        except Exception as e:
            print(f"❌ Health check error: {e}")
            return
        
        # Test 2: List Stock Resources
        print("\n2️⃣ Testing Stock Resources Listing...")
        try:
            response = await client.get(f"{BASE_URL}/api/v1/stock-resources?page=1&size=5")
            if response.status_code == 200:
                stock_data = response.json()
                print(f"✅ Found {stock_data.get('count', 0)} stock resources")
                
                # Show first resource for reference
                if stock_data.get('resources'):
                    first_resource = stock_data['resources'][0]
                    print(f"   Sample resource: {first_resource.get('code')}")
                    print(f"   Media type: {first_resource.get('mediaType')}")
                    print(f"   Creator: {first_resource.get('email')}")
            else:
                print(f"❌ Stock resources request failed: {response.status_code}")
                
        except Exception as e:
            print(f"❌ Stock resources error: {e}")
        
        # Test 3: Find Editing by Resource Code (if we have resources)
        print("\n3️⃣ Testing Find Editing by Resource Code...")
        try:
            # Get first resource code from previous test
            response = await client.get(f"{BASE_URL}/api/v1/stock-resources?page=1&size=1")
            if response.status_code == 200:
                stock_data = response.json()
                if stock_data.get('resources'):
                    resource_code = stock_data['resources'][0]['code']
                    print(f"   Using resource code: {resource_code}")
                    
                    # Test the find editing endpoint
                    response = await client.post(
                        f"{BASE_URL}/api/v1/find-editing-by-resource-code",
                        params={"resource_code": resource_code}
                    )
                    
                    if response.status_code == 200:
                        result = response.json()
                        if result.get('success'):
                            data = result.get('data', {})
                            total = data.get('total_projects', 0)
                            print(f"✅ Found {total} editing projects using this resource")
                            
                            if total > 0:
                                editing_codes = data.get('editing_codes', [])[:3]  # Show first 3
                                print(f"   Sample editing codes: {editing_codes}")
                            else:
                                print("   No editing projects found for this resource")
                        else:
                            print(f"❌ Request failed: {result.get('message')}")
                    else:
                        print(f"❌ Find editing request failed: {response.status_code}")
                else:
                    print("⚠️ No resources available for testing")
            else:
                print("⚠️ Cannot get resources for testing")
                
        except Exception as e:
            print(f"❌ Find editing by resource code error: {e}")
        
        # Test 4: Find Editing by Stock Link
        print("\n4️⃣ Testing Find Editing by Stock Link...")
        try:
            # Use a sample stock admin link (this might not work if the link doesn't exist)
            sample_link = "https://stock-admin.hgmedia.dev/admin/resource/detail/00000000-0000-0000-0000-000000000000/image/grid/de67fd27-68a3-4da3-a789-5cc1cc3c3f8a/0"
            
            response = await client.post(
                f"{BASE_URL}/api/v1/find-editing-by-stock-link",
                json={"stock_link": sample_link}
            )
            
            if response.status_code == 200:
                result = response.json()
                if result.get('success'):
                    data = result.get('data', {})
                    total = data.get('total_projects', 0)
                    resource_code = data.get('resource_code')
                    print(f"✅ Found {total} editing projects for resource {resource_code}")
                else:
                    print(f"⚠️ No resource found: {result.get('message')}")
            else:
                print(f"❌ Stock link request failed: {response.status_code}")
                error_detail = response.json() if response.headers.get('content-type') == 'application/json' else response.text
                print(f"   Error: {error_detail}")
                
        except Exception as e:
            print(f"❌ Find editing by stock link error: {e}")
        
        # Test 5: Get Editing Project Detail (if we found any)
        print("\n5️⃣ Testing Editing Project Detail...")
        try:
            # Try to get a sample editing code from previous tests
            response = await client.get(f"{BASE_URL}/api/v1/stock-resources?page=1&size=1")
            if response.status_code == 200:
                stock_data = response.json()
                if stock_data.get('resources'):
                    resource_code = stock_data['resources'][0]['code']
                    
                    # Find editing projects for this resource
                    response = await client.post(
                        f"{BASE_URL}/api/v1/find-editing-by-resource-code",
                        params={"resource_code": resource_code}
                    )
                    
                    if response.status_code == 200:
                        result = response.json()
                        data = result.get('data', {})
                        editing_codes = data.get('editing_codes', [])
                        
                        if editing_codes:
                            # Test getting details for the first editing project
                            editing_code = editing_codes[0]
                            print(f"   Getting details for: {editing_code}")
                            
                            response = await client.get(f"{BASE_URL}/api/v1/editing-project/{editing_code}")
                            
                            if response.status_code == 200:
                                detail_result = response.json()
                                if detail_result.get('success'):
                                    detail = detail_result.get('detail', {})
                                    metadata = detail.get('metadata', {})
                                    statistics = detail.get('statistics', {})
                                    
                                    print(f"✅ Project details retrieved successfully")
                                    print(f"   Title: {metadata.get('title', 'N/A')}")
                                    print(f"   Duration: {metadata.get('duration_formatted', 'N/A')}")
                                    print(f"   Total resources: {statistics.get('total_resources', 0)}")
                                else:
                                    print("❌ Failed to get project details")
                            else:
                                if response.status_code == 404:
                                    print("⚠️ Editing project not found (this is normal)")
                                else:
                                    print(f"❌ Project detail request failed: {response.status_code}")
                        else:
                            print("⚠️ No editing projects found for testing detail endpoint")
                    else:
                        print("⚠️ Cannot find editing projects for detail testing")
            else:
                print("⚠️ Cannot get resources for detail testing")
                
        except Exception as e:
            print(f"❌ Editing project detail error: {e}")
    
    print("\n" + "=" * 50)
    print("🎉 API Testing Complete!")
    print("\n📖 Next Steps:")
    print("   • Visit http://localhost:8000/docs for interactive API documentation")
    print("   • Use the API endpoints in your applications")
    print("   • Check logs for debugging if any tests failed")

def main():
    """Main function to run the tests"""
    print(f"⏰ Starting API tests at {datetime.now()}")
    print(f"🌐 Testing API at: {BASE_URL}")
    print("\nMake sure the API server is running at http://localhost:8000")
    print("You can start it with: python main.py\n")
    
    try:
        asyncio.run(test_api())
    except KeyboardInterrupt:
        print("\n⏹️ Testing interrupted by user")
    except Exception as e:
        print(f"\n❌ Unexpected error during testing: {e}")

if __name__ == "__main__":
    main()