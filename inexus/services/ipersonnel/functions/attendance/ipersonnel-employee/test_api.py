#!/usr/bin/env python3
"""
Test the Lambda function locally to debug the API request
"""
import sys
import os
import json

# Add the current directory to Python path for imports
current_dir = os.path.dirname(__file__)
sys.path.insert(0, current_dir)
sys.path.insert(0, os.path.join(current_dir, 'shared'))

from lambda_function import lambda_handler

def test_list_employees():
    """Test the list employees endpoint"""
    
    # Create a test event based on the real request from the error logs
    test_event = {
        "resource": "/ipersonnel/employees",
        "path": "/ipersonnel/employees", 
        "httpMethod": "GET",
        "headers": {
            "Authorization": "Bearer eyJraWQiOiJJekZ1TGdOWkFmTytyZmJFcjVkSTFXSjJkZHYwRElUMzQ4RFZzSDBEZWo4PSIsImFsZyI6IlJTMjU2In0.eyJzdWIiOiI0NDY4NzRiOC00MGQxLTcwMzItOGE0ZC1iOTQ4MWFhYTE3MjYiLCJlbWFpbF92ZXJpZmllZCI6dHJ1ZSwiaXNzIjoiaHR0cHM6XC9cL2NvZ25pdG8taWRwLnVzLWVhc3QtMS5hbWF6b25hd3MuY29tXC91cy1lYXN0LTFfVER1cm9odTBSIiwiY29nbml0bzp1c2VybmFtZSI6IjZhZDAxNTUyLWU3YmItNGY0MC04ZTExLTFmNjdmNDM5OTQ1NyIsImdpdmVuX25hbWUiOiJTeXN0ZW0iLCJvcmlnaW5fanRpIjoiZGYxMmU5MmEtNDIzMi00NmZjLTg0MGMtMzg5YjcwNzRiZmRkIiwiYXVkIjoiMjBtOG5wb2RnajZ0ZHYwYWlzaXMxYmVjM3IiLCJldmVudF9pZCI6ImMwYzlhMzFmLTE2M2ItNGM4Ny1hOGZmLTUzMTZhNThmMzA0MyIsInRva2VuX3VzZSI6ImlkIiwiYXV0aF90aW1lIjoxNzYyNTk3MTc0LCJleHAiOjE3NjI2MDA3NzQsImlhdCI6MTc2MjU5NzE3NCwiZmFtaWx5X25hbWUiOiJBZG1pbmlzdHJhdG9yIiwianRpIjoiODk0NzJiYmEtNTdhMi00ZWU5LTljYmItM2I3MzhlNjc1MmIwIiwiZW1haWwiOiJhZG1pbkBpcGVyc29ubmVsLmNvbSJ9.Vnnfo9BfGZAwipqkSbVCod_WbDWvfmHqbIcHRuYbV2-kUY12i5L66Rpv4T5ua3o3U7Df2RHz9q-mNY11Oy6_3wmMiQyOEHP-gd4Qvjso6D5CLc2H9s7HqjG_jG9EnChjx300E91s2yoMrnmnQ7e4pBwBM5qqEeIdDy_eqcgELpAUqa9rRFx5mwi5N401xFCMUcfnilfYuPNb8mvvGcaFH_dDQtrqL2tF9i-G4yjAD4xuQeLBIioqhcPgJ2lIpyOfhOzC3PaRNF3zVzFsrbI4seKQbJBsTeotxDOcl5vOhPg0ZVFHU91ukuxcQzbeoVKYGBBBUndM5vwop2qnTr4huQ",
            "Content-Type": "application/json",
            "tenant_id": "T001"
        },
        "queryStringParameters": None,
        "pathParameters": None,
        "body": None,
        "isBase64Encoded": False
    }
    
    # Mock context
    class MockContext:
        def __init__(self):
            self.function_name = "test"
            self.function_version = "1"
            self.invoked_function_arn = "test"
            self.memory_limit_in_mb = 128
            self.remaining_time_in_millis = 30000
    
    context = MockContext()
    
    print("Testing list employees endpoint...")
    print(f"Request path: {test_event['path']}")
    print(f"Request method: {test_event['httpMethod']}")
    print("=" * 50)
    
    try:
        result = lambda_handler(test_event, context)
        
        print(f"Status Code: {result.get('statusCode')}")
        print(f"Headers: {result.get('headers', {})}")
        
        # Parse and format the body
        body = result.get('body')
        if body:
            try:
                body_data = json.loads(body)
                print(f"Success: {body_data.get('success')}")
                print(f"Message: {body_data.get('message')}")
                if body_data.get('error_code'):
                    print(f"Error Code: {body_data.get('error_code')}")
                if 'data' in body_data:
                    data = body_data['data']
                    if 'employees' in data:
                        print(f"Employees found: {len(data['employees'])}")
                    else:
                        print(f"Data: {data}")
            except json.JSONDecodeError:
                print(f"Raw body: {body}")
        
        return result
        
    except Exception as e:
        print(f"Error during test: {str(e)}")
        import traceback
        traceback.print_exc()
        return None

if __name__ == "__main__":
    result = test_list_employees()
    if result:
        print("\nTest completed successfully!")
    else:
        print("\nTest failed!")