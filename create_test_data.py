"""
Script to create test data for FormPulse application
Run: python manage.py shell < create_test_data.py
Or: python create_test_data.py (if DJANGO_SETTINGS_MODULE is set)
"""

import os
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'formpulse.settings')
django.setup()

from django.contrib.auth import get_user_model
from surveys.models import Survey, Question, Response, Answer
from django.utils.text import slugify
from datetime import datetime, timedelta
import uuid

User = get_user_model()

print("🚀 Creating test data for FormPulse...")

# Create test users
print("\n📝 Creating users...")

users_data = [
    {
        'username': 'john_free',
        'email': 'john@example.com',
        'password': 'test123',
        'first_name': 'John',
        'last_name': 'Doe',
        'plan': 'FREE',
        'company_name': 'Startup Inc'
    },
    {
        'username': 'sarah_pro',
        'email': 'sarah@example.com',
        'password': 'test123',
        'first_name': 'Sarah',
        'last_name': 'Smith',
        'plan': 'PRO',
        'company_name': 'Tech Solutions Ltd'
    },
    {
        'username': 'mike_enterprise',
        'email': 'mike@example.com',
        'password': 'test123',
        'first_name': 'Mike',
        'last_name': 'Johnson',
        'plan': 'ENTERPRISE',
        'company_name': 'Enterprise Corp'
    },
]

created_users = []
for user_data in users_data:
    user, created = User.objects.get_or_create(
        username=user_data['username'],
        email=user_data['email'],
        defaults={
            'first_name': user_data['first_name'],
            'last_name': user_data['last_name'],
            'plan': user_data['plan'],
            'company_name': user_data['company_name'],
        }
    )
    if created:
        user.set_password(user_data['password'])
        user.save()
        print(f"✅ Created user: {user.username} ({user.email}) - Plan: {user.plan}")
    else:
        print(f"⚠️  User already exists: {user.username}")
    created_users.append(user)

# Create surveys for each user
print("\n📊 Creating surveys...")

surveys_data = [
    {
        'title': 'Customer Satisfaction Survey',
        'description': 'Help us improve our service by sharing your feedback',
        'status': 'PUBLISHED',
        'is_active': True,
        'primary_color': '#4F46E5',
        'thank_you_message': 'Thank you for your valuable feedback!',
        'questions': [
            {'text': 'How satisfied are you with our service?', 'type': 'RATING', 'is_required': True, 'order': 1},
            {'text': 'What could we improve?', 'type': 'TEXT', 'is_required': False, 'order': 2},
            {'text': 'Would you recommend us to others?', 'type': 'CHOICE', 'is_required': True, 'order': 3,
             'options': ['Yes', 'No', 'Maybe']},
        ]
    },
    {
        'title': 'Product Feedback Form',
        'description': 'Share your thoughts about our latest product',
        'status': 'PUBLISHED',
        'is_active': True,
        'primary_color': '#10B981',
        'thank_you_message': 'Thanks for helping us improve!',
        'questions': [
            {'text': 'Which product did you purchase?', 'type': 'TEXT', 'is_required': True, 'order': 1},
            {'text': 'Rate the product quality', 'type': 'RATING', 'is_required': True, 'order': 2},
            {'text': 'Additional comments', 'type': 'TEXTAREA', 'is_required': False, 'order': 3},
        ]
    },
    {
        'title': 'Employee Engagement Survey',
        'description': 'Help us create a better workplace',
        'status': 'DRAFT',
        'is_active': False,
        'primary_color': '#F59E0B',
        'thank_you_message': 'Your feedback matters to us!',
        'questions': [
            {'text': 'How engaged do you feel at work?', 'type': 'RATING', 'is_required': True, 'order': 1},
            {'text': 'What motivates you most?', 'type': 'TEXTAREA', 'is_required': True, 'order': 2},
        ]
    },
    {
        'title': 'Event Feedback',
        'description': 'Tell us about your experience at our event',
        'status': 'PUBLISHED',
        'is_active': True,
        'primary_color': '#EF4444',
        'thank_you_message': 'Thank you for attending!',
        'questions': [
            {'text': 'Rate the event overall', 'type': 'RATING', 'is_required': True, 'order': 1},
            {'text': 'Best part of the event?', 'type': 'TEXT', 'is_required': False, 'order': 2},
            {'text': 'Will you attend future events?', 'type': 'CHOICE', 'is_required': True, 'order': 3,
             'options': ['Definitely', 'Probably', 'Not sure', 'No']},
        ]
    },
]

created_surveys = []
for i, user in enumerate(created_users):
    # Each user gets 1-2 surveys
    num_surveys = 2 if user.plan != 'FREE' else 1
    for j in range(num_surveys):
        survey_data = surveys_data[(i * 2 + j) % len(surveys_data)]
        
        survey, created = Survey.objects.get_or_create(
            title=survey_data['title'],
            user=user,
            defaults={
                'description': survey_data['description'],
                'slug': slugify(survey_data['title']) + f'-{uuid.uuid4().hex[:6]}',
                'status': survey_data['status'],
                'is_active': survey_data['is_active'],
                'primary_color': survey_data['primary_color'],
                'thank_you_message': survey_data['thank_you_message'],
            }
        )
        
        if created:
            print(f"✅ Created survey: {survey.title} (by {user.username})")
            
            # Add questions
            for q_data in survey_data['questions']:
                question = Question.objects.create(
                    survey=survey,
                    text=q_data['text'],
                    question_type=q_data['type'],
                    is_required=q_data['is_required'],
                    order=q_data['order'],
                    options=q_data.get('options', None)
                )
            print(f"   Added {len(survey_data['questions'])} questions")
            created_surveys.append(survey)
        else:
            print(f"⚠️  Survey already exists: {survey.title}")

# Create sample responses for published surveys
print("\n💬 Creating sample responses...")

published_surveys = Survey.objects.filter(status='PUBLISHED', is_active=True)

response_count = 0
for survey in published_surveys[:2]:  # Add responses to first 2 published surveys
    for i in range(3):  # 3 responses per survey
        response = Response.objects.create(
            survey=survey
        )
        
        # Add answers for each question
        for question in survey.questions.all():
            if question.question_type == 'RATING':
                answer_value = str((i % 5) + 1)  # Rating 1-5
            elif question.question_type == 'CHOICE':
                options = question.options if question.options else ['Yes', 'No']
                answer_value = options[i % len(options)]
            elif question.question_type == 'TEXT':
                answer_value = f'Sample text answer {i+1}'
            else:  # TEXTAREA
                answer_value = f'This is a longer sample answer number {i+1}. It provides more detailed feedback.'
            
            Answer.objects.create(
                response=response,
                question=question,
                value=answer_value
            )
        
        response_count += 1

print(f"✅ Created {response_count} sample responses")

# Print summary
print("\n" + "="*60)
print("📋 TEST DATA SUMMARY")
print("="*60)
print(f"👥 Users created: {len(created_users)}")
for user in created_users:
    surveys_count = user.surveys.count()
    print(f"   • {user.username} ({user.email}) - {user.plan} plan - {surveys_count} survey(s)")

print(f"\n📊 Total surveys: {Survey.objects.count()}")
print(f"   • Published: {Survey.objects.filter(status='PUBLISHED').count()}")
print(f"   • Draft: {Survey.objects.filter(status='DRAFT').count()}")

print(f"\n❓ Total questions: {Question.objects.count()}")
print(f"💬 Total responses: {Response.objects.count()}")
print(f"💡 Total answers: {Answer.objects.count()}")

print("\n" + "="*60)
print("🎉 Test data creation completed!")
print("="*60)
print("\n📝 Test User Credentials:")
print("   • Username: john_free | Email: john@example.com | Password: test123")
print("   • Username: sarah_pro | Email: sarah@example.com | Password: test123")
print("   • Username: mike_enterprise | Email: mike@example.com | Password: test123")
print("\n   Admin: admin@example.com | Password: admin@123")
print("="*60)
