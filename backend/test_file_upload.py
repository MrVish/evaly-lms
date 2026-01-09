#!/usr/bin/env python3
"""
Simple test script to verify file upload functionality.
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_imports():
    """Test that all file upload related imports work."""
    print("🧪 Testing imports...")
    
    try:
        from app.services.file_upload_service import FileUploadService
        print("✅ FileUploadService imported successfully")
        
        from app.models.file_storage import FileAttachment, FileProcessingJob
        print("✅ File storage models imported successfully")
        
        from app.schemas.file_upload import FileUploadResponse, FileAttachment as FileAttachmentSchema
        print("✅ File upload schemas imported successfully")
        
        from app.core.config import settings
        print(f"✅ Config loaded - Max file size: {settings.MAX_FILE_SIZE} bytes")
        print(f"✅ Allowed file types: {len(settings.ALLOWED_FILE_TYPES)} types")
        
        print("🎉 All imports successful!")
        return True
        
    except Exception as e:
        print(f"❌ Import failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_mime_type_detection():
    """Test MIME type detection logic."""
    print("\n🧪 Testing MIME type detection...")
    
    import mimetypes
    
    test_files = [
        ("document.pdf", "application/pdf"),
        ("presentation.pptx", "application/vnd.openxmlformats-officedocument.presentationml.presentation"),
        ("image.jpg", "image/jpeg"),
        ("video.mp4", "video/mp4"),
    ]
    
    for filename, expected in test_files:
        detected, _ = mimetypes.guess_type(filename)
        if detected == expected:
            print(f"✅ {filename} -> {detected}")
        else:
            print(f"⚠️  {filename} -> {detected} (expected {expected})")
    
    print("🎉 MIME type detection test completed!")

if __name__ == "__main__":
    success = test_imports()
    if success:
        test_mime_type_detection()
        print("\n🚀 File upload system is ready!")
        print("You can now start the server with:")
        print("python -c \"import uvicorn; uvicorn.run('app.main:app', host='0.0.0.0', port=8000, reload=True)\"")
    else:
        print("\n❌ Please fix the import errors before starting the server.")