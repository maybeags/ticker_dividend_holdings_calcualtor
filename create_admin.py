#!/usr/bin/env python
import os
import django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'dividend_tracker.settings')
django.setup()

from django.contrib.auth.models import User

if not User.objects.filter(username='admin').exists():
    User.objects.create_superuser('admin', 'admin@example.com', 'admin123')
    print('✓ 슈퍼유저 생성됨 (admin / admin123)')
else:
    print('✓ 슈퍼유저 이미 존재함')
