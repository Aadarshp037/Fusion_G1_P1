from django.conf.urls import url

from . import views
from applications.globals.api.views import profile
urlpatterns = [
    url(r'announcements/$', views.ListCreateAnnouncementView.as_view(),name='announcements'),
    url(r'announcements/(?P<pk>\d+)/remove/$', views.AnnouncementRemoveAPIView.as_view(), name='remove_announcement'),
    url(r'dep-main/$', views.DepMainAPIView.as_view(), name='depmain'),
    url(r'fac-view/$', views.FacAPIView.as_view(), name='facapi'),
    url(r'staff-view/$',views.StaffAPIView.as_view(),name='staffapi'),
    url(r'all-students/(?P<bid>\w+)/$', views.AllStudentsAPIView.as_view(), name='all_students'),
    url(r'faculty-data/(?P<bid>\w+)/$', views.FacultyDataAPIView.as_view(), name='faculty_data'),
    url(r'ann-data/(?P<bid>\w+)/$', views.AnnouncementsDataAPIView.as_view(), name='ann_data'),
    
    # url(r'all-students/(?P<bid>[0-9]+)/$', views.AllStudentsAPIView.as_view() ,name='all_students'),
    url(r'information/$', views.InformationAPIView.as_view(), name='information'),  # New endpoint
    url(r'information/update-create/$', views.InformationUpdateAPIView.as_view(), name='update_create_information'),  # New endpoint
    url(r'^labs/$', views.LabListView.as_view(), name='lab-list'),
    url(r'labsadd/$', views.LabAPIView.as_view(), name='add_lab'),  # Add Lab endpoint
    url(r'labs/delete/$', views.LabDeleteAPIView.as_view(), name='delete_lab'),
    url(r'feedback/create/$', views.FeedbackCreateAPIView.as_view(), name='feedback_create'),
   url(r'feedback/$', views.FeedbackListView.as_view(), name='getfeedback'),
   url(r'^profile/(?P<username>[\w.@+-]+)/$', profile, name='profile-dynamic'),
    # URL for listing and creating facilities
    url(r'facilities/$', views.FacilityListCreateAPIView.as_view(), name='facility-list-create'),
    
    # URL for retrieving, updating, and deleting a single facility
    url(r'facilities/(?P<pk>\d+)/$', views.FacilityDetailAPIView.as_view(), name='facility-detail'),
    url(r'^facilities/delete/$', views.FacilityBulkDeleteAPIView.as_view(), name='facility-bulk-delete'),

    # Stock API Endpoints
    url(r'stock-items/$', views.StockItemListCreateAPIView.as_view(), name='stock-items'),
    url(r'stock-requests/my-issued/$', views.MyIssuedStockAPIView.as_view(), name='stock-my-issued'),
    url(r'stock-requests/$', views.StockRequestListCreateAPIView.as_view(), name='stock-requests'),
    url(r'stock-requests/(?P<pk>\d+)/approve/$', views.StockRequestApproveAPIView.as_view(), name='stock-approve'),
    url(r'stock-requests/(?P<pk>\d+)/reject/$', views.StockRequestRejectAPIView.as_view(), name='stock-reject'),
    url(r'stock-requests/(?P<pk>\d+)/issue/$', views.StockIssuanceAPIView.as_view(), name='stock-issue'),

    url(r'feedback/(?P<pk>\d+)/resolve/$', views.FeedbackResolveAPIView.as_view(), name='feedback-resolve'),
    url(r'profile/me/$', views.MemberProfileAPIView.as_view(), name='member-profile'),
    url(r'department-changes/pending/$', views.DepartmentChangeListAPIView.as_view(), name='dept-change-list'),
    url(r'department-changes/create/$', views.DepartmentChangeRequestCreateAPIView.as_view(), name='dept-change-create'),
    url(r'department-changes/(?P<pk>\d+)/approve/$', views.DepartmentChangeApproveAPIView.as_view(), name='dept-change-approve'),
    url(r'department-changes/(?P<pk>\d+)/reject/$', views.DepartmentChangeRejectAPIView.as_view(), name='dept-change-reject'),
    url(r'timetable/$', views.TimetableAPIView.as_view(), name='timetable-upload'),
    url(r'timetable/(?P<pk>\d+)/$', views.TimetableDetailAPIView.as_view(), name='timetable-detail'),
]
