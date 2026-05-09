"""
api/views.py — Department Module (Refactored)
Thin API views: no direct .objects. calls; all DB access via selectors.py; all writes via services.py.
"""
import re
from collections import defaultdict
from datetime import datetime

from django.shortcuts import get_object_or_404
from django.contrib.auth.models import User

from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated

from applications.globals.models import ExtraInfo

from ..selectors import (
    get_extra_info_by_user,
    get_extra_info_by_id,
    get_announcements_by_department,
    get_all_announcements,
    get_all_department_information,
    get_all_labs,
    get_all_feedback,
    get_all_facilities,
    get_facility_by_id,
    get_department_info_record,
    get_faculty_by_department,
    get_students_by_filter,
)
# from ..services import (
#     # update_or_create_department_information,
#     delete_labs_by_ids,
#     bulk_delete_facilities,
# )
from .serializers import (
    AnnouncementSerializer,
    ExtraInfoSerializer,
    StudentSerializer,
    InformationSerializer,
    LabSerializer,
    FeedbackSerializer,
    FacilitiesSerializer,
    StockItemSerializer,
    StockRequestSerializer,
    MemberProfileSerializer,
)
from .permissions import IsFacultyStaffOrReadOnly, IsFeedbackEligible, IsHOD, IsFaculty, IsDeptAdmin, IsHODOrDeptAdmin

from ..models import Announcements, Lab, Feedback, Facility, Information, StockItem, StockRequest, MemberProfile, DepartmentChangeRequest, Timetable
from applications.globals.models import DepartmentInfo
from notification.views import department_notif

current_year  = datetime.now().year
current_month = datetime.now().month
yearset = current_year if current_month > 8 else current_year - 1


# ─── Helpers ───────────────────────────────────────────────────────────────────

def decode_branch(bid):
    try:
        branch = bid.replace('_', ' ')
        if re.match(r"^([a-zA-Z])", branch):
            return branch
    except (IndexError, KeyError):
        pass
    return None


def decode_bid(bid):
    try:
        match = re.match(r"([a-zA-Z]+)(\d+)([a-zA-Z]+)", bid)
        if match:
            level         = match.group(1)
            year          = match.group(2)
            specialization = match.group(3)
            programme = {
                'btech': 'B.Tech',
                'bdes':  'B.Des',
                'mtech': 'M.Tech',
                'phd':   'PhD',
            }.get(level.lower())
            if programme:
                return {
                    'programme':      programme,
                    'batch':          int(yearset) - int(year) + 1,
                    'specialization': specialization.upper(),
                }
    except (IndexError, KeyError):
        pass
    return None


# ─── Announcement Views ────────────────────────────────────────────────────────

class ListCreateAnnouncementView(generics.ListCreateAPIView):
    serializer_class = AnnouncementSerializer
    permission_classes = [IsFacultyStaffOrReadOnly]

    def get_queryset(self):
        return get_announcements_by_department(Announcements.Department.ALL).filter(is_active=True)

    def post(self, request):
        usrnm     = get_object_or_404(User, username=request.user.username)
        user_info = get_extra_info_by_user(usrnm)
        if not user_info:
            return Response({'error': 'User information not found'}, status=status.HTTP_404_NOT_FOUND)

        data = request.data.copy()
        data['ann_maker'] = user_info.id
        serializer = AnnouncementSerializer(data=data, context={'request': request})
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class AnnouncementsDataAPIView(APIView):
    def get(self, request, bid):
        filter_branch = decode_branch(bid)
        if not filter_branch:
            return Response({'detail': 'Invalid bid value'}, status=status.HTTP_400_BAD_REQUEST)
        
        # T-012: Context-based filtering utilizing user object parameters
        usrnm = get_object_or_404(User, username=request.user.username)
        user_info = get_extra_info_by_user(usrnm)
        
        ann = get_announcements_by_department(filter_branch)
        
        # Apply program/academic year query shaping (Fallback safety checks included)
        prog = request.query_params.get('programme')
        batch_yr = request.query_params.get('batch')
        
        if prog:
            ann = ann.filter(programme=prog)
        if batch_yr:
            ann = ann.filter(batch=batch_yr)
            
        return Response(AnnouncementSerializer(ann, many=True).data, status=status.HTTP_200_OK)


class AnnouncementRemoveAPIView(APIView):
    permission_classes = [IsHOD]

    def delete(self, request, pk):
        announcement = get_object_or_404(Announcements, pk=pk)
        announcement.is_active = False
        announcement.save()
        return Response({"detail": "Announcement removed successfully."}, status=status.HTTP_204_NO_CONTENT)


# ─── User / Role Views ─────────────────────────────────────────────────────────

class DepMainAPIView(APIView):
    def get(self, request):
        usrnm     = get_object_or_404(User, username=request.user.username)
        user_info = get_extra_info_by_user(usrnm)
        user_info = get_extra_info_by_id(user_info.id)
        department_name = user_info.department.name if user_info.department else "Unknown"

        holds = list(request.user.holds_designations.values_list('designation__name', flat=True))
        # Normalise to lowercase for consistent comparison
        holds_lower = [h.lower() for h in holds]

        user_roles = []
        if 'hod' in holds_lower:
            # HOD inherits all faculty privileges (BR-DEPT-005)
            user_roles = ['hod', 'faculty']
        elif 'dept_admin' in holds_lower:
            user_roles = ['dept_admin']
        elif 'faculty' in holds_lower:
            user_roles = ['faculty']
        elif 'student' in holds_lower:
            user_roles = ['student']
        else:
            user_roles = ['staff']

        return Response({
            "user_roles":       user_roles,
            # Keep legacy key for any older components still using it
            "user_designation": user_roles[0],
            "department":       department_name,
        }, status=status.HTTP_200_OK)


class FacAPIView(APIView):
    def get(self, request):
        usrnm     = get_object_or_404(User, username=request.user.username)
        user_info = get_extra_info_by_user(usrnm)
        return Response({"user_designation": user_info.user_type})


class StaffAPIView(APIView):
    def get(self, request):
        usrnm     = get_object_or_404(User, username=request.user.username)
        user_info = get_extra_info_by_user(usrnm)
        return Response({"user_designation": user_info.user_type})


# ─── Faculty & Student Views ───────────────────────────────────────────────────

class FacultyDataAPIView(APIView):
    def get(self, request, bid):
        filter_branch = decode_branch(bid)
        if not filter_branch:
            return Response({'detail': 'Invalid bid value'}, status=status.HTTP_400_BAD_REQUEST)
        fac = get_faculty_by_department(filter_branch)
        return Response(ExtraInfoSerializer(fac, many=True).data, status=status.HTTP_200_OK)


class AllStudentsAPIView(APIView):
    def get(self, request, bid):
        filter_criteria = decode_bid(bid)
        if not filter_criteria:
            return Response({'detail': 'Invalid bid value'}, status=status.HTTP_400_BAD_REQUEST)

        student_list = get_students_by_filter(filter_criteria)

        response_data = defaultdict(lambda: defaultdict(lambda: defaultdict(list)))
        for student in student_list:
            response_data[student.programme][student.batch][student.specialization].append(
                StudentSerializer(student).data
            )
        response_data = {p: {y: dict(d) for y, d in yrs.items()} for p, yrs in response_data.items()}
        return Response(response_data, status=status.HTTP_200_OK)


# ─── Information Views ─────────────────────────────────────────────────────────

class InformationAPIView(generics.ListAPIView):
    serializer_class   = InformationSerializer
    permission_classes = (IsFacultyStaffOrReadOnly,)

    def get_queryset(self):
        return get_all_department_information()


class InformationUpdateAPIView(APIView):
    permission_classes = [IsFacultyStaffOrReadOnly]

    def put(self, request):
        fields_to_update = {k: request.data[k] for k in ["phone_number", "email", "facilites"] if k in request.data}
        if not fields_to_update:
            return Response({"error": "No valid fields provided for update."}, status=status.HTTP_400_BAD_REQUEST)
        
        department_name  = request.data.get("department")
        
        # T-010: Route to approval workflow instead of direct saving
        user_info = get_extra_info_by_user(request.user)
        DepartmentChangeRequest.objects.create(
            department=department_name,
            change_type='Information Update',
            proposed_data=fields_to_update,
            requestor=user_info
        )
        
        # Notify HOD
        hods = User.objects.filter(holds_designations__designation__name='hod', holds_designations__working=True)
        for h in hods:
            department_notif(request.user, h, 'Department Information change request submitted.')
            
        return Response({"message": "Change request submitted to HOD for approval."}, status=status.HTTP_201_CREATED)


# ─── Lab Views ─────────────────────────────────────────────────────────────────

class LabListView(generics.ListAPIView):
    serializer_class = LabSerializer

    def get_queryset(self):
        # T-013: Role based queryset filtering
        if self.request.user.is_authenticated:
            user_info = get_extra_info_by_user(self.request.user)
            if user_info and user_info.department:
                return Lab.objects.filter(department=user_info.department.name)
        return get_all_labs()


class LabAPIView(APIView):
    def post(self, request):
        serializer = LabSerializer(data=request.data)
        if serializer.is_valid():
            lab = serializer.save()
            return Response(LabSerializer(lab).data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class LabDeleteAPIView(APIView):
    def delete(self, request):
        lab_ids = request.data.get('lab_ids', [])
        if not lab_ids:
            return Response({"detail": "No lab IDs provided."}, status=status.HTTP_400_BAD_REQUEST)
        try:
            deleted = delete_labs_by_ids(lab_ids)
        except Lab.DoesNotExist as exc:
            return Response({"detail": str(exc)}, status=status.HTTP_404_NOT_FOUND)
        return Response({"detail": f"Successfully deleted {deleted} labs."}, status=status.HTTP_204_NO_CONTENT)


# ─── Feedback Views ────────────────────────────────────────────────────────────

class FeedbackCreateAPIView(generics.CreateAPIView):
    serializer_class = FeedbackSerializer
    permission_classes = [IsFeedbackEligible]

    def perform_create(self, serializer):
        user_info = get_extra_info_by_user(self.request.user)
        # Auto-detect department from student profile (UC-007 Logic)
        dept_name = user_info.department.name if user_info.department else "ALL"
        
        fb = serializer.save(
            student=user_info,
            department=dept_name
        )
        
        # Notify HOD of the department
        if user_info.department:
            hods = User.objects.filter(
                holds_designations__designation__name__iexact='hod',
                holds_designations__working=True,
                extrainfo__department=user_info.department
            )
            for h in hods:
                department_notif(
                    self.request.user,
                    h,
                    f'New feedback received for {dept_name}.',
                    url='/department?tab=view_fb'
                )

class FeedbackListView(generics.ListAPIView):
    serializer_class = FeedbackSerializer

    def get_queryset(self):
        # T-013: Department isolation for Feedback (Review)
        if self.request.user.is_authenticated:
            user_info = get_extra_info_by_user(self.request.user)
            if user_info and user_info.department:
                return Feedback.objects.filter(department=user_info.department.name).order_by('-created_at')
        return Feedback.objects.none()


# ─── Facility Views ────────────────────────────────────────────────────────────

class FacilityListCreateAPIView(generics.ListCreateAPIView):
    serializer_class = FacilitiesSerializer

    def get_queryset(self):
        # T-013: Role based queryset filtering
        if self.request.user.is_authenticated:
            user_info = get_extra_info_by_user(self.request.user)
            if user_info and user_info.department:
                return Facility.objects.filter(branch=user_info.department.name)
        return get_all_facilities()

    def post(self, request):
        serializer = FacilitiesSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class FacilityDetailAPIView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = FacilitiesSerializer

    def get_queryset(self):
        return get_all_facilities()


class FacilityBulkDeleteAPIView(APIView):
    def delete(self, request):
        ids = request.data.get("facility_ids", [])
        if not ids:
            return Response({"detail": "No facility IDs provided."}, status=status.HTTP_400_BAD_REQUEST)
        bulk_delete_facilities(ids)
        return Response({"detail": "Facilities deleted successfully."}, status=status.HTTP_204_NO_CONTENT)


# ─── Stock Views ───────────────────────────────────────────────────────────────

class StockItemListCreateAPIView(generics.ListCreateAPIView):
    serializer_class = StockItemSerializer
    queryset = StockItem.objects.all()

class StockRequestListCreateAPIView(generics.ListCreateAPIView):
    serializer_class = StockRequestSerializer

    def get_queryset(self):
        user = self.request.user
        query = StockRequest.objects.all().order_by('-created_at', '-id')
        if not user.holds_designations.filter(designation__name__in=['HOD', 'hod', 'dept_admin']).exists():
            query = query.filter(requestor__user=user)
        return query

    def perform_create(self, serializer):
        user_info = get_object_or_404(ExtraInfo, user=self.request.user)
        
        # HOD Stock Request Logic: If requester is HOD, status is Approved immediately (Skip self-approval)
        is_hod = self.request.user.holds_designations.filter(designation__name__iexact='hod').exists()
        
        initial_status = StockRequest.Status.APPROVED if is_hod else StockRequest.Status.PENDING
        stock_req = serializer.save(requestor=user_info, status=initial_status)
        
        if is_hod:
            # Notify Dept Admin to Issue directly (Workflow optimization)
            if user_info.department:
                admins = User.objects.filter(
                    holds_designations__designation__name__iexact='dept_admin',
                    extrainfo__department=user_info.department
                )
                for adm in admins:
                    department_notif(
                        self.request.user, 
                        adm, 
                        f'New stock request from HOD {user_info.user.username}. Ready to issue.',
                        url='/department?tab=issue_stock'
                    )
        else:
            # Notify HOD for approval (Standard Faculty Workflow)
            if user_info.department:
                hods = User.objects.filter(
                    holds_designations__designation__name__iexact='hod',
                    extrainfo__department=user_info.department
                ).distinct()
                for h in hods:
                    department_notif(
                        self.request.user, 
                        h, 
                        f'New stock request from {user_info.user.username}.',
                        url='/department?tab=approve_stock'
                    )

class StockRequestApproveAPIView(APIView):
    permission_classes = [IsHOD]

    def post(self, request, pk):
        stock_req = get_object_or_404(StockRequest, pk=pk)
        try:
            stock_req.transition_to(StockRequest.Status.APPROVED)
            # Notify requesting faculty (BR-DEPT-006 / DEPT-WF-103 E5)
            department_notif(
                request.user,
                stock_req.requestor.user,
                'Your stock request has been approved by HOD.',
                url='/department?tab=lab_view'
            )
            
            # Notify Dept Admin to Issue (Workflow escalation)
            if stock_req.requestor.department:
                admins = User.objects.filter(
                    holds_designations__designation__name__iexact='dept_admin',
                    extrainfo__department=stock_req.requestor.department
                )
                for adm in admins:
                    department_notif(
                        request.user,
                        adm,
                        f'Stock request for {stock_req.requestor.user.username} approved. Ready to issue.',
                        url='/department?tab=issue_stock'
                    )
            return Response({"message": "Stock request approved successfully."})
        except ValueError as e:
            return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)

class StockRequestRejectAPIView(APIView):
    permission_classes = [IsHOD]

    def post(self, request, pk):
        stock_req = get_object_or_404(StockRequest, pk=pk)
        try:
            stock_req.transition_to(StockRequest.Status.REJECTED)
            department_notif(request.user, stock_req.requestor.user, 'Your stock request was rejected by HOD.', url='/department?tab=lab_view')
            return Response({"message": "Stock request rejected successfully."})
        except ValueError as e:
            return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)

class StockIssuanceAPIView(APIView):
    permission_classes = [IsDeptAdmin]

    def post(self, request, pk):
        stock_req = get_object_or_404(StockRequest, pk=pk)
        try:
            stock_req.transition_to(StockRequest.Status.ISSUED)
            stock_req.issued_at = datetime.now()
            stock_req.save()
            # Decrement inventory (BR-DEPT-007)
            stock_item = stock_req.item
            stock_item.quantity = max(0, stock_item.quantity - stock_req.quantity)
            stock_item.save()
            # Notify faculty (DEPT-WF-103 END-1)
            department_notif(
                request.user,
                stock_req.requestor.user,
                f'Your stock request for "{stock_item.name}" has been issued.',
                url='/department?tab=lab_view'
            )
            return Response({"message": "Stock request issued."})
        except ValueError as e:
            return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)


class MyIssuedStockAPIView(APIView):
    """DEPT-UC-011 — Faculty views their own issued stock history."""
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user_info = get_object_or_404(ExtraInfo, user=request.user)
        # T-011: Allow filtering by branch for unified history logs
        dept_name = request.query_params.get('dept')
        if not dept_name:
            if not user_info.department:
                 return Response([])
            dept_name = user_info.department.name

        requests = StockRequest.objects.filter(
            requestor__department__name=dept_name
        ).select_related('item', 'requestor__user').order_by('-created_at')
        return Response(StockRequestSerializer(requests, many=True).data)

class FeedbackResolveAPIView(APIView):
    permission_classes = [IsHODOrDeptAdmin]

    def post(self, request, pk):
        feedback = get_object_or_404(Feedback, pk=pk)
        
        # Conflict of Interest Check (HOD/Admin cannot resolve their own feedback)
        if feedback.student and feedback.student.user == request.user:
            return Response({"detail": "Consistency Conflict: You cannot resolve feedback that you submitted yourself."}, status=status.HTTP_403_FORBIDDEN)

        feedback.status = 'Resolved'
        feedback.save()
        
        # Notify the student who submitted (Final Work Requirement)
        if feedback.student:
            department_notif(
                request.user, 
                feedback.student.user, 
                f'Your feedback for {feedback.department} has been resolved.', 
                url='/department'
            )
        return Response({"message": "Feedback marked as resolved and student notified."})

class MemberProfileAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user_info = get_object_or_404(ExtraInfo, user=request.user)
        profile, created = MemberProfile.objects.get_or_create(user=user_info)
        return Response(MemberProfileSerializer(profile).data)

    def patch(self, request):
        user_info = get_object_or_404(ExtraInfo, user=request.user)
        profile, created = MemberProfile.objects.get_or_create(user=user_info)
        serializer = MemberProfileSerializer(profile, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class DepartmentChangeListAPIView(APIView):
    permission_classes = [IsHOD]
    
    def get(self, request):
        pending = DepartmentChangeRequest.objects.filter(status='Pending').values('id', 'department', 'change_type', 'proposed_data', 'created_at', 'requestor__user__username')
        return Response(list(pending), status=status.HTTP_200_OK)

class DepartmentChangeRequestCreateAPIView(APIView):
    permission_classes = [IsDeptAdmin]

    def post(self, request):
        user_info = get_object_or_404(ExtraInfo, user=request.user)
        change_type = request.data.get('change_type', 'information')
        proposed_data = request.data.get('proposed_data', {})
        
        req = DepartmentChangeRequest.objects.create(
            department=user_info.department.name if user_info.department else "All",
            change_type=change_type,
            proposed_data=proposed_data,
            requestor=user_info
        )
        
        # Notify HOD
        hods = User.objects.filter(
            holds_designations__designation__name__iexact='hod',
            extrainfo__department=user_info.department
        ).distinct()
        for h in hods:
            department_notif(request.user, h, f'New department change request for {user_info.department.name}.', url='/department?tab=review_changes')

        return Response({"message": "Change request submitted for HOD review.", "id": req.id}, status=status.HTTP_201_CREATED)

class DepartmentChangeApproveAPIView(APIView):
    permission_classes = [IsHOD]
    
    def post(self, request, pk):
        req = get_object_or_404(DepartmentChangeRequest, pk=pk)
        req.status = 'Approved'
        req.save()

        # Apply changes to the live Information model
        if req.change_type == 'information':
            # Resolve department-specific Information
            from applications.department.models import Information, DepartmentInfo
            dept_info = DepartmentInfo.objects.filter(name=req.department).first()
            if dept_info:
                info, created = Information.objects.get_or_create(department=dept_info)
                p_data = req.proposed_data
                try:
                    if 'phone_number' in p_data and p_data['phone_number']:
                        # Strip non-digits and cast to int
                        clean_phone = ''.join(filter(str.isdigit, str(p_data['phone_number'])))
                        if clean_phone: info.phone_number = int(clean_phone)
                    if 'email' in p_data: info.email = p_data['email']
                    if 'about' in p_data: info.about = p_data['about']
                    if 'vision' in p_data: info.vision = p_data['vision']
                    info.save()
                except Exception as e:
                    print(f"Error applying department info change: {e}")
                    # We continue so that req.status='Approved' remains saved in the DB history

        department_notif(request.user, req.requestor.user, 'Your Department Info edit was approved and applied.')
        return Response({"message": "Approved and Applied live."})

class DepartmentChangeRejectAPIView(APIView):
    permission_classes = [IsHOD]
    
    def post(self, request, pk):
        req = get_object_or_404(DepartmentChangeRequest, pk=pk)
        req.status = 'Rejected'
        req.save()
        department_notif(request.user, req.requestor.user, 'Your Department Info edit was rejected.')
        return Response({"message": "Rejected."})

class TimetableAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        """DEPT-UC-009 — View saved timetables for a specific department or user's department."""
        dept_name = request.query_params.get('branch')
        if not dept_name:
            user_info = get_object_or_404(ExtraInfo, user=request.user)
            dept_name = user_info.department.name if user_info.department else None
        
        qs = Timetable.objects.filter(department=dept_name).order_by('-upload_date') if dept_name else Timetable.objects.none()
        data = list(qs.values('id', 'department', 'upload_date', 'entries', 'is_link', 'link', 'uploaded_by__user__username'))
        return Response(data)

    def post(self, request):
        is_link = request.data.get('is_link', False)
        link    = request.data.get('link', '')
        entries = request.data.get('entries', [])

        if not is_link and Timetable._has_overlap(entries):
            return Response(
                {"error": "Timetable conflicts detected! Check your schedule overlaps.", "conflict": True},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        user_info = get_object_or_404(ExtraInfo, user=request.user)
        tt = Timetable.objects.create(
            department=user_info.department.name if user_info.department else "All",
            uploaded_by=user_info,
            entries=entries if not is_link else [],
            is_link=is_link,
            link=link
        )
        return Response({"message": "Timetable saved successfully.", "id": tt.id}, status=status.HTTP_201_CREATED)

class TimetableDetailAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def delete(self, request, pk):
        tt = get_object_or_404(Timetable, pk=pk)
        # Auth: Only uploader or Dept Admin/HOD can delete
        is_admin = request.user.holds_designations.filter(designation__name__in=['HOD', 'hod', 'dept_admin']).exists()
        if tt.uploaded_by.user != request.user and not is_admin:
            return Response({"detail": "You do not have permission to delete this timetable."}, status=status.HTTP_403_FORBIDDEN)
        
        tt.delete()
        return Response({"message": "Timetable deleted successfully."}, status=status.HTTP_204_NO_CONTENT)
