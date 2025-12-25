"""
WSGI config for FormPulse project.
"""

import os

from django.core.wsgi import get_wsgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'formpulse.settings')

application = get_wsgi_application()
