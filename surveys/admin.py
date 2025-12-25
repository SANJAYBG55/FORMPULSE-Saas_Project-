from django.contrib import admin
from .models import Survey, Question, Response, Answer


class QuestionInline(admin.TabularInline):
    model = Question
    extra = 1
    ordering = ['order']


class AnswerInline(admin.TabularInline):
    model = Answer
    extra = 0
    readonly_fields = ['question', 'value', 'created_at']
    can_delete = False


@admin.register(Survey)
class SurveyAdmin(admin.ModelAdmin):
    list_display = ['title', 'user', 'status', 'response_count', 'created_at']
    list_filter = ['status', 'is_active', 'created_at']
    search_fields = ['title', 'description', 'user__email']
    prepopulated_fields = {'slug': ('title',)}
    inlines = [QuestionInline]
    readonly_fields = ['created_at', 'updated_at']
    date_hierarchy = 'created_at'

    fieldsets = (
        (None, {
            'fields': ('user', 'title', 'description', 'slug')
        }),
        ('Settings', {
            'fields': ('status', 'is_active', 'thank_you_message', 'primary_color')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    list_display = ['text', 'survey', 'question_type', 'order', 'is_required']
    list_filter = ['question_type', 'is_required', 'survey']
    search_fields = ['text', 'survey__title']
    ordering = ['survey', 'order']


@admin.register(Response)
class ResponseAdmin(admin.ModelAdmin):
    list_display = ['survey', 'submitted_at', 'respondent_ip', 'is_complete']
    list_filter = ['is_complete', 'submitted_at', 'survey']
    search_fields = ['survey__title', 'respondent_ip']
    inlines = [AnswerInline]
    readonly_fields = ['submitted_at']
    date_hierarchy = 'submitted_at'


@admin.register(Answer)
class AnswerAdmin(admin.ModelAdmin):
    list_display = ['get_question_text', 'value', 'get_survey', 'created_at']
    list_filter = ['question__question_type', 'created_at']
    search_fields = ['value', 'question__text']
    readonly_fields = ['created_at']

    def get_question_text(self, obj):
        return obj.question.text[:50]
    get_question_text.short_description = 'Question'

    def get_survey(self, obj):
        return obj.response.survey.title
    get_survey.short_description = 'Survey'
