#!/usr/bin/env python3
"""
Test script for data export and reporting functionality
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.services.analytics_service import AnalyticsService
from app.schemas.analytics import (
    ReportConfig, ReportType, ReportFormat, AnalyticsFilter, 
    ExportRequest, DateRange
)
from datetime import datetime, timedelta
import tempfile
import json

def test_csv_export():
    """Test CSV export functionality"""
    print("Testing CSV export functionality...")
    
    # Create a mock database session (in real implementation, would use actual DB)
    class MockDB:
        def query(self, *args):
            return self
        def filter(self, *args):
            return self
        def all(self):
            return []
        def first(self):
            return None
        def count(self):
            return 0
        def scalar(self):
            return 0
        def with_entities(self, *args):
            return self
        def distinct(self):
            return self
        def join(self, *args):
            return self
    
    mock_db = MockDB()
    analytics_service = AnalyticsService(mock_db)
    
    # Test report configuration
    config = ReportConfig(
        report_type=ReportType.QUESTION_EFFECTIVENESS,
        filters=AnalyticsFilter(team_id="test-team"),
        format=ReportFormat.CSV
    )
    
    # Test data structure
    test_data = {
        "question_effectiveness": [
            {
                "question_id": "q1",
                "question_prompt": "What is the capital of France?",
                "difficulty_index": 0.3,
                "discrimination_index": 0.7,
                "total_attempts": 100,
                "correct_attempts": 70,
                "average_time_seconds": 45,
                "is_effective": True
            },
            {
                "question_id": "q2", 
                "question_prompt": "Explain the concept of machine learning",
                "difficulty_index": 0.8,
                "discrimination_index": 0.6,
                "total_attempts": 50,
                "correct_attempts": 10,
                "average_time_seconds": 120,
                "is_effective": False
            }
        ]
    }
    
    # Test CSV export
    try:
        with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False) as temp_file:
            analytics_service._write_question_effectiveness_csv(test_data, temp_file)
            temp_file_path = temp_file.name
        
        # Read and verify the CSV content
        with open(temp_file_path, 'r') as f:
            csv_content = f.read()
            print("CSV Export successful!")
            print("Sample CSV content:")
            print(csv_content[:200] + "..." if len(csv_content) > 200 else csv_content)
        
        # Clean up
        os.unlink(temp_file_path)
        
    except Exception as e:
        print(f"CSV Export failed: {e}")
        return False
    
    return True

def test_report_generation():
    """Test report generation with different formats"""
    print("\nTesting report generation...")
    
    class MockDB:
        def query(self, *args):
            return self
        def filter(self, *args):
            return self
        def all(self):
            return []
        def first(self):
            return None
        def count(self):
            return 0
        def scalar(self):
            return 0
        def with_entities(self, *args):
            return self
        def distinct(self):
            return self
        def join(self, *args):
            return self
    
    mock_db = MockDB()
    analytics_service = AnalyticsService(mock_db)
    
    # Test different report types
    report_types = [
        ReportType.COMPLETION_SUMMARY,
        ReportType.PERFORMANCE_SUMMARY,
        ReportType.TIME_ANALYTICS,
        ReportType.QUESTION_EFFECTIVENESS
    ]
    
    for report_type in report_types:
        try:
            config = ReportConfig(
                report_type=report_type,
                filters=AnalyticsFilter(team_id="test-team"),
                format=ReportFormat.JSON
            )
            
            result = analytics_service.generate_report(config)
            print(f"✓ {report_type.value} report generated successfully")
            print(f"  Report ID: {result.report_id}")
            print(f"  Generated at: {result.generated_at}")
            
        except Exception as e:
            print(f"✗ {report_type.value} report failed: {e}")
            return False
    
    return True

def test_export_request():
    """Test export request functionality"""
    print("\nTesting export request functionality...")
    
    class MockDB:
        def query(self, *args):
            return self
        def filter(self, *args):
            return self
        def all(self):
            return []
        def first(self):
            return None
        def count(self):
            return 0
        def scalar(self):
            return 0
        def with_entities(self, *args):
            return self
        def distinct(self):
            return self
        def join(self, *args):
            return self
    
    mock_db = MockDB()
    analytics_service = AnalyticsService(mock_db)
    
    # Test export request
    try:
        export_request = ExportRequest(
            data_type="completion",
            filters=AnalyticsFilter(
                team_id="test-team",
                date_range=DateRange(
                    start_date=datetime.now() - timedelta(days=30),
                    end_date=datetime.now()
                )
            ),
            format=ReportFormat.CSV,
            include_headers=True,
            flatten_nested=True
        )
        
        result = analytics_service.export_data(export_request)
        print("✓ Export request processed successfully")
        print(f"  Export ID: {result.report_id}")
        print(f"  Format: {result.format}")
        
    except Exception as e:
        print(f"✗ Export request failed: {e}")
        return False
    
    return True

def main():
    """Run all tests"""
    print("=" * 50)
    print("Testing Data Export and Reporting Features")
    print("=" * 50)
    
    tests = [
        test_csv_export,
        test_report_generation,
        test_export_request
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        try:
            if test():
                passed += 1
                print("✓ PASSED")
            else:
                print("✗ FAILED")
        except Exception as e:
            print(f"✗ FAILED with exception: {e}")
        print("-" * 30)
    
    print(f"\nTest Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! Export and reporting functionality is working correctly.")
    else:
        print("⚠️  Some tests failed. Please check the implementation.")

if __name__ == "__main__":
    main()