from django.urls import path
from . import views

app_name = 'surveys'

urlpatterns = [
    # Landing page
    path('', views.landing, name='landing'),

    # Dashboard
    path('dashboard/', views.dashboard, name='dashboard'),

    # Survey CRUD
    path('surveys/new/', views.survey_create, name='survey_create'),
    path('surveys/<uuid:pk>/', views.survey_detail, name='survey_detail'),
    path('surveys/<uuid:pk>/edit/', views.survey_edit, name='survey_edit'),
    path('surveys/<uuid:pk>/delete/', views.survey_delete, name='survey_delete'),
    path('surveys/<uuid:pk>/duplicate/', views.survey_duplicate, name='survey_duplicate'),

    # Questions
    path('surveys/<uuid:survey_id>/questions/add/', views.question_add, name='question_add'),
    path('questions/<uuid:pk>/delete/', views.question_delete, name='question_delete'),
    path('surveys/<uuid:survey_id>/questions/reorder/', views.question_reorder, name='question_reorder'),

    # Responses & Analytics
    path('surveys/<uuid:pk>/responses/', views.survey_responses, name='survey_responses'),
    path('responses/<uuid:pk>/', views.response_detail, name='response_detail'),
    path('responses/<uuid:pk>/delete/', views.response_delete, name='response_delete'),

    # Export
    path('surveys/<uuid:pk>/export/csv/', views.export_csv, name='export_csv'),
    path('surveys/<uuid:pk>/export/json/', views.export_json, name='export_json'),

    # Public survey (no login required)
    path('s/<slug:slug>/', views.public_survey, name='public_survey'),
    path('s/<slug:slug>/thanks/', views.thank_you, name='thank_you'),
]
