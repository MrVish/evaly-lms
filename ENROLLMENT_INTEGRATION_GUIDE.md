# Enrollment & Assignment Integration Guide

## Overview

The enrollment and assignment functionality has been fully integrated into the existing Learning Management System. This guide shows you how to access and use the new features.

## ✅ What's Been Integrated

### 1. **Admin Dashboard Integration**
- **Location**: Admin Dashboard → Enrollment Tab
- **Access**: Available to Team Admins and Platform Admins
- **Features**:
  - View overdue assignments
  - Assign modules to individual users
  - Bulk assign modules to multiple users
  - Track assignment statistics
  - Manage enrollment groups

### 2. **Learner Portal Integration**
- **Location**: Learning Portal → My Assignments
- **Access**: Available to all learners
- **Features**:
  - View all assigned training modules
  - Filter by assignment status (assigned, in progress, completed, overdue)
  - See due dates and assignment types
  - Track progress on assigned modules
  - Start/continue training directly from assignments

### 3. **Navigation Updates**
- **Admin**: New "Enrollment" tab in Admin Dashboard
- **Learner**: New "My Assignments" section in Learning Portal
- **Sub-navigation**: Added learner-specific navigation for better UX

## 🚀 How to Access the Features

### For Administrators:

1. **Login** with admin credentials:
   - Email: `admin@creditrisk.com`
   - Password: `admin123`

2. **Navigate** to Admin Dashboard (gear icon in top navigation)

3. **Click** on the "Enrollment" tab (🎓 icon)

4. **Use the features**:
   - View overdue assignments in the table
   - Click "Assign Module" to create new assignments
   - Select modules, users, and assignment parameters
   - Monitor completion statistics

### For Learners:

1. **Login** with any learner credentials:
   - Email: `sarah.johnson@bank.com` (or any other learner)
   - Password: `learner123`

2. **Navigate** to Learning Portal (book icon in top navigation)

3. **Click** on "My Assignments" in the sub-navigation

4. **View your assignments**:
   - See all assigned training modules
   - Filter by status using the tabs
   - Check due dates and assignment types
   - Start training by clicking the action buttons

## 📊 Demo Data Available

### Users Created:
- **1 Admin**: admin@creditrisk.com
- **10 Learners**: Various credit risk professionals
  - sarah.johnson@bank.com (Credit Analyst)
  - michael.chen@bank.com (Senior Credit Officer)
  - emily.rodriguez@bank.com (Risk Assessment Specialist)
  - And 7 more...

### Training Modules:
1. **Fundamentals of Credit Risk** - Basic concepts and assessment
2. **Financial Statement Analysis** - Analyzing creditworthiness
3. **Credit Scoring Models** - Understanding scoring methodologies
4. **Regulatory Framework** - Basel accords and compliance

### Pre-configured Assignments:
- **Mandatory training** for all learners (first 2 modules)
- **Advanced training** for senior staff (all 4 modules)
- **Varied due dates** to demonstrate overdue tracking
- **Different assignment types** (mandatory, recommended, optional)

## 🔧 API Endpoints Available

### Admin Endpoints:
```
POST /api/v1/enrollment/assignments          # Assign module to user
POST /api/v1/enrollment/assignments/bulk     # Bulk assign module
GET  /api/v1/enrollment/assignments/overdue  # Get overdue assignments
GET  /api/v1/enrollment/assignments/user/{id} # Get user assignments
```

### Learner Endpoints:
```
GET /api/v1/enrollment/my-assignments        # Get my assignments
```

### Group Management:
```
POST /api/v1/enrollment/groups               # Create enrollment group
POST /api/v1/enrollment/groups/{id}/members  # Add users to group
POST /api/v1/enrollment/groups/{id}/assign-module # Assign to group
```

## 🧪 Testing the Integration

### Option 1: Use the Web Interface
1. Start the backend server: `cd backend && python -m uvicorn app.main:app --reload`
2. Start the frontend: `cd frontend && npm run dev`
3. Login and navigate to the enrollment features

### Option 2: Use the API Test Script
```bash
cd backend
python test_enrollment_api.py
```

This script will:
- Test admin login and enrollment operations
- Test learner assignment viewing
- Test bulk assignment functionality
- Verify all API endpoints are working

## 🎯 Key Features Demonstrated

### Assignment Management:
- **Individual Assignment**: Assign specific modules to specific users
- **Bulk Assignment**: Assign modules to multiple users at once
- **Assignment Types**: Mandatory, Recommended, Optional
- **Due Date Management**: Set and track due dates
- **Status Tracking**: Assigned → In Progress → Completed/Overdue

### User Experience:
- **Admin Dashboard**: Comprehensive assignment management interface
- **Learner Portal**: Personal assignment tracking and progress
- **Responsive Design**: Works on desktop and mobile
- **Real-time Updates**: Status changes reflect immediately

### Data Management:
- **Audit Trail**: All assignments logged with timestamps
- **Progress Tracking**: Detailed progress monitoring
- **Flexible Filtering**: Filter assignments by status, type, etc.
- **Bulk Operations**: Efficient management of large user groups

## 🔄 Integration Points

### With Existing Systems:
- **User Management**: Uses existing user and team models
- **Content System**: Integrates with learning modules
- **Progress Tracking**: Connects to existing progress system
- **Authentication**: Uses existing JWT auth system
- **Role-Based Access**: Respects existing permission system

### Database Integration:
- **New Tables**: module_assignments, bulk_assignments, enrollment_groups
- **Relationships**: Proper foreign keys to existing tables
- **Data Integrity**: Constraints and validation rules
- **Performance**: Indexed queries for fast lookups

## 🚀 Next Steps

The enrollment system is now fully functional and integrated. You can:

1. **Start using it immediately** with the demo data
2. **Customize the modules** by adding your own training content
3. **Extend the functionality** by adding more assignment rules
4. **Integrate with external systems** using the API endpoints
5. **Add notifications** for due dates and completions

The system is production-ready and can handle real-world learning management scenarios!