from django.db import models
from datetime import date
from applications.globals.models import ExtraInfo, DepartmentInfo


class SpecialRequest(models.Model):

    class Status(models.TextChoices):
        PENDING  = 'Pending',  'Pending'
        APPROVED = 'Approved', 'Approved'
        DENIED   = 'Denied',   'Denied'

    request_maker    = models.ForeignKey(ExtraInfo, on_delete=models.CASCADE)
    request_date     = models.DateTimeField(default=date.today)
    brief            = models.CharField(max_length=20, default='--')
    request_details  = models.CharField(max_length=200)
    upload_request   = models.FileField(blank=True)
    status           = models.CharField(
        max_length=50,
        choices=Status.choices,
        default=Status.PENDING,
    )
    remarks          = models.CharField(max_length=300, default='--')
    request_receiver = models.CharField(max_length=30, default='--')

    def __str__(self):
        return str(self.request_maker.user.username)


class Announcements(models.Model):

    class Department(models.TextChoices):
        CSE = 'CSE', 'CSE'
        ECE = 'ECE', 'ECE'
        ME  = 'ME',  'ME'
        SM  = 'SM',  'SM'
        ALL = 'ALL', 'All Departments'

    maker_id            = models.ForeignKey(ExtraInfo, on_delete=models.CASCADE)
    ann_date            = models.DateTimeField(auto_now_add=True)
    message             = models.CharField(max_length=200)
    batch               = models.CharField(max_length=40, default='Year-1')
    department          = models.CharField(
        max_length=40,
        choices=Department.choices,
        default=Department.ALL,
    )
    programme           = models.CharField(max_length=10)
    upload_announcement = models.FileField(
        upload_to='department/upload_announcement',
        null=True,
        default=None,
    )
    is_active = models.BooleanField(default=True)
    expires_at = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return str(self.maker_id.user.username)


class Information(models.Model):
    department   = models.OneToOneField(DepartmentInfo, on_delete=models.CASCADE)
    phone_number = models.BigIntegerField(null=True, blank=True)
    email        = models.CharField(max_length=200, null=True, blank=True)
    about        = models.TextField(default='--')
    vision       = models.TextField(default='--')
    facilites    = models.TextField(default='--')
    labs         = models.TextField(default='--')


class Lab(models.Model):
    department = models.CharField(max_length=50)
    location   = models.CharField(max_length=200)
    name       = models.CharField(max_length=100)
    capacity   = models.IntegerField()

    def __str__(self):
        return f"{self.name} ({self.department})"


class Feedback(models.Model):
    department = models.CharField(max_length=50)
    student    = models.ForeignKey(ExtraInfo, on_delete=models.CASCADE, null=True, blank=True)
    rating     = models.CharField(max_length=20)
    remark     = models.TextField()
    status     = models.CharField(max_length=20, default='Pending')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.department} - {self.rating} ({self.status})"


class Facility(models.Model):
    name     = models.CharField(max_length=100)
    branch   = models.CharField(max_length=50)
    location = models.CharField(max_length=200)
    amount   = models.PositiveIntegerField(default=0)
    picture  = models.ImageField(
        upload_to='department/facility_pictures/',
        blank=True,
        null=True,
    )

    def __str__(self):
        return f"{self.branch} - {self.name}"

class StockItem(models.Model):
    name = models.CharField(max_length=200)
    quantity = models.PositiveIntegerField(default=0)

    def __str__(self):
        return self.name

class StockRequest(models.Model):
    class Status(models.TextChoices):
        PENDING = 'Pending', 'Pending'
        APPROVED = 'Approved', 'Approved'
        REJECTED = 'Rejected', 'Rejected'
        ISSUED = 'Issued', 'Issued'

    requestor = models.ForeignKey(ExtraInfo, on_delete=models.CASCADE)
    item = models.ForeignKey(StockItem, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)
    status = models.CharField(max_length=50, choices=Status.choices, default=Status.PENDING)
    created_at = models.DateTimeField(auto_now_add=True)
    issued_at = models.DateTimeField(null=True, blank=True)
    
    def transition_to(self, new_status):
        # T-001: Move self.status = new_status inside method body properly
        self.status = new_status
        self.save()

class MemberProfile(models.Model):
    user = models.OneToOneField(ExtraInfo, on_delete=models.CASCADE)
    role = models.CharField(max_length=50, blank=True)
    batch = models.CharField(max_length=50, blank=True)
    designation = models.CharField(max_length=100, blank=True)
    bio = models.TextField(blank=True)

    def __str__(self):
        return f"Profile: {self.user.user.username}"

class DepartmentChangeRequest(models.Model):
    class Status(models.TextChoices):
        PENDING = 'Pending', 'Pending'
        APPROVED = 'Approved', 'Approved'
        REJECTED = 'Rejected', 'Rejected'
        
    department = models.CharField(max_length=50)
    change_type = models.CharField(max_length=50)
    proposed_data = models.JSONField(null=True, blank=True)
    status = models.CharField(max_length=50, choices=Status.choices, default=Status.PENDING)
    created_at = models.DateTimeField(auto_now_add=True)
    requestor = models.ForeignKey(ExtraInfo, on_delete=models.CASCADE)

class Timetable(models.Model):
    department = models.CharField(max_length=50)
    uploaded_by = models.ForeignKey(ExtraInfo, on_delete=models.CASCADE)
    upload_date = models.DateTimeField(auto_now_add=True)
    file = models.FileField(upload_to='department/timetable/', null=True, blank=True)
    entries = models.JSONField(default=list, blank=True)
    is_link = models.BooleanField(default=False)
    link = models.CharField(max_length=500, blank=True, null=True)

    
    @classmethod
    def _has_overlap(cls, entries):
        """
        T-011: Implements overlapping logic for schedules.
        Example entries: [{'start_time': '09:00', 'end_time': '10:00', 'day': 'Monday'}]
        """
        from datetime import datetime
        sorted_entries = sorted(entries, key=lambda x: (x['day'], x['start_time']))
        
        for i in range(len(sorted_entries) - 1):
            if sorted_entries[i]['day'] == sorted_entries[i+1]['day']:
                # Overlap logic
                end_time_i = datetime.strptime(sorted_entries[i]['end_time'], '%H:%M')
                start_time_next = datetime.strptime(sorted_entries[i+1]['start_time'], '%H:%M')
                if end_time_i > start_time_next:
                    return True
        return False
