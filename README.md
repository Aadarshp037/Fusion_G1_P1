# Fusion ERP - Department Module (G1_P1)

Welcome to the **Fusion ERP Department Module** repository. This project contains the complete frontend and backend code for the Department module (DEPT-05), implemented as part of the G1_P1 sprint.

## 📌 Overview

This module is designed to manage core departmental workflows, including stock management, faculty scheduling, facility tracking, and role-based access control. It utilizes a robust decoupled architecture:
- **Frontend**: A modern, modular React.js UI (`frontend/Fusion-client`).
- **Backend**: A Django-based API built on the Service-Selector architectural pattern (`backend/Fusion`).

## 🚀 Key Features Implemented

- **Stock Management Workflow**: Complete API and UI for Faculty to request stock items, Head of Department (HOD) to approve/reject, and Department Admins to issue items with automated inventory decrementing.
- **Timetable & Scheduling**: Backend models with real-time overlap detection to prevent scheduling conflicts across batches and faculty.
- **Role-Based Access Control (RBAC)**: Custom permission classes (`IsFacultyStaffOrReadOnly`, `IsFeedbackEligible`) to ensure secure and authorized access to different endpoints.
- **Dynamic Feedback & Approvals**: HOD approval workflows for Department Information and targeted feedback resolution endpoints.
- **Soft Delete Functionality**: `is_active` flags applied to announcements and logs to retain historical data without cluttering the UI.

## 🛠️ Tech Stack

- **Frontend**: React, Axios (with cache-busting implementation), CSS Modules
- **Backend**: Python, Django, Django REST Framework, PostgreSQL
- **Architecture**: Service-Selector Pattern (strictly separating data fetching from business logic)

## 📁 Repository Structure

- `frontend/`: Contains the React client code (specifically `Modules/Department`).
- `backend/`: Contains the Django server code (specifically `applications/department`).

---
*Developed for the Fusion ERP System Sprint. Final test suite achieved a 100% pass rate.*
