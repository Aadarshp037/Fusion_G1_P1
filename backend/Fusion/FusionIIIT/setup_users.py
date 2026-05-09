import os
import django
import sys

# Crucial logic to let python locate the django modules natively
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'FusionIIIT.settings')
django.setup()

from django.contrib.auth.models import User
from applications.globals.models import Designation, HoldsDesignation, ExtraInfo

# 1. Provide User 23bme001
me, _ = User.objects.get_or_create(username='23bme001')
me.set_password('23bme001')
me.save()
ei_me, _ = ExtraInfo.objects.get_or_create(user=me, defaults={'id': me.username, 'user_type': 'student'})

roles = [85, 106, 15, 45, 56, 57]
for d_id in roles:
    # Get or create the designation just in case the db is empty 
    designation, _ = Designation.objects.get_or_create(id=d_id, defaults={'name': f'MockRole_{d_id}'})
    HoldsDesignation.objects.get_or_create(user=me, working=me, designation=designation)

# 2. Provide Atul
atul, _ = User.objects.get_or_create(username='atul')
atul.set_password('user@123')
atul.save()
ei_atul, _ = ExtraInfo.objects.get_or_create(user=atul, defaults={'id': 'atul', 'user_type': 'faculty'})

prof_des, _ = Designation.objects.get_or_create(id=1, defaults={'name': 'Professor'})
HoldsDesignation.objects.get_or_create(user=atul, working=atul, designation=prof_des)

print("USERS AND ROLES MAPPED SUCCESSFULLY!")
