from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import HttpResponse, JsonResponse
from django.views.decorators.http import require_http_methods, require_POST
from django.db.models import Count, Avg, Q
from django.core.paginator import Paginator
from django.utils import timezone
import csv
import json

from .models import Survey, Question, Response, Answer
from .forms import SurveyForm, QuestionForm


# ============================================
# LANDING PAGE
# ============================================

def landing(request):
    """Landing page for the application."""
    if request.user.is_authenticated:
        return redirect('surveys:dashboard')
    return render(request, 'landing.html')


# ============================================
# DASHBOARD
# ============================================

@login_required
def dashboard(request):
    """User dashboard with survey overview."""
    surveys = Survey.objects.filter(user=request.user)

    # Calculate statistics
    total_surveys = surveys.count()
    total_responses = Response.objects.filter(survey__user=request.user).count()
    active_surveys = surveys.filter(status='ACTIVE').count()

    # Recent activity
    recent_responses = Response.objects.filter(
        survey__user=request.user
    ).select_related('survey').order_by('-submitted_at')[:5]

    # Survey list with response counts
    surveys_with_stats = surveys.annotate(
        response_count_num=Count('responses')
    ).order_by('-created_at')

    context = {
        'surveys': surveys_with_stats,
        'total_surveys': total_surveys,
        'total_responses': total_responses,
        'active_surveys': active_surveys,
        'recent_responses': recent_responses,
        'can_create': request.user.can_create_survey(),
        'survey_limit': request.user.get_survey_limit(),
    }
    return render(request, 'surveys/dashboard.html', context)


# ============================================
# SURVEY CRUD
# ============================================

@login_required
def survey_create(request):
    """Create a new survey."""
    if not request.user.can_create_survey():
        messages.warning(
            request,
            f'You have reached your survey limit ({request.user.get_survey_limit()}). '
            'Upgrade to Pro for more surveys.'
        )
        return redirect('surveys:dashboard')

    if request.method == 'POST':
        form = SurveyForm(request.POST)
        if form.is_valid():
            survey = form.save(commit=False)
            survey.user = request.user
            survey.save()
            messages.success(request, 'Survey created successfully! Now add some questions.')
            return redirect('surveys:survey_edit', pk=survey.pk)
    else:
        form = SurveyForm()

    return render(request, 'surveys/survey_create.html', {'form': form})


@login_required
def survey_detail(request, pk):
    """View survey details and share options."""
    survey = get_object_or_404(Survey, pk=pk, user=request.user)

    # Build share URL
    share_url = request.build_absolute_uri(f'/s/{survey.slug}/')

    context = {
        'survey': survey,
        'share_url': share_url,
        'questions': survey.questions.all(),
        'response_count': survey.response_count(),
    }
    return render(request, 'surveys/survey_detail.html', context)


@login_required
def survey_edit(request, pk):
    """Edit survey settings and questions."""
    survey = get_object_or_404(Survey, pk=pk, user=request.user)

    if request.method == 'POST':
        form = SurveyForm(request.POST, instance=survey)
        if form.is_valid():
            form.save()
            messages.success(request, 'Survey updated successfully!')
            return redirect('surveys:survey_edit', pk=pk)
    else:
        form = SurveyForm(instance=survey)

    context = {
        'form': form,
        'survey': survey,
        'questions': survey.questions.all(),
        'question_form': QuestionForm(),
    }
    return render(request, 'surveys/survey_edit.html', context)


@login_required
@require_POST
def survey_delete(request, pk):
    """Delete a survey."""
    survey = get_object_or_404(Survey, pk=pk, user=request.user)
    title = survey.title
    survey.delete()
    messages.success(request, f'Survey "{title}" has been deleted.')
    return redirect('surveys:dashboard')


@login_required
def survey_duplicate(request, pk):
    """Duplicate an existing survey."""
    original = get_object_or_404(Survey, pk=pk, user=request.user)

    if not request.user.can_create_survey():
        messages.warning(request, 'You have reached your survey limit.')
        return redirect('surveys:dashboard')

    # Create copy
    new_survey = Survey.objects.create(
        user=request.user,
        title=f"{original.title} (Copy)",
        description=original.description,
        thank_you_message=original.thank_you_message,
        primary_color=original.primary_color,
    )

    # Copy questions
    for question in original.questions.all():
        Question.objects.create(
            survey=new_survey,
            text=question.text,
            question_type=question.question_type,
            options=question.options,
            order=question.order,
            is_required=question.is_required,
            placeholder=question.placeholder,
        )

    messages.success(request, f'Survey duplicated successfully!')
    return redirect('surveys:survey_edit', pk=new_survey.pk)


# ============================================
# QUESTIONS
# ============================================

@login_required
@require_POST
def question_add(request, survey_id):
    """Add a question to a survey."""
    survey = get_object_or_404(Survey, pk=survey_id, user=request.user)
    form = QuestionForm(request.POST)

    if form.is_valid():
        question = form.save(commit=False)
        question.survey = survey
        question.order = survey.questions.count() + 1
        question.save()
        messages.success(request, 'Question added successfully!')
    else:
        for field, errors in form.errors.items():
            for error in errors:
                messages.error(request, f'{error}')

    return redirect('surveys:survey_edit', pk=survey_id)


@login_required
@require_POST
def question_delete(request, pk):
    """Delete a question."""
    question = get_object_or_404(Question, pk=pk, survey__user=request.user)
    survey_id = question.survey.pk
    question.delete()

    # Reorder remaining questions
    questions = Question.objects.filter(survey_id=survey_id).order_by('order')
    for i, q in enumerate(questions, 1):
        q.order = i
        q.save()

    messages.success(request, 'Question deleted.')
    return redirect('surveys:survey_edit', pk=survey_id)


@login_required
@require_POST
def question_reorder(request, survey_id):
    """Reorder questions via AJAX."""
    survey = get_object_or_404(Survey, pk=survey_id, user=request.user)

    try:
        data = json.loads(request.body)
        order_list = data.get('order', [])

        for index, question_id in enumerate(order_list, 1):
            Question.objects.filter(
                pk=question_id,
                survey=survey
            ).update(order=index)

        return JsonResponse({'success': True})
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=400)


# ============================================
# PUBLIC SURVEY
# ============================================

def public_survey(request, slug):
    """Public survey form for respondents."""
    survey = get_object_or_404(Survey, slug=slug)

    # Check if survey is active
    if survey.status != 'ACTIVE' or not survey.is_active:
        return render(request, 'surveys/survey_closed.html', {'survey': survey})

    questions = survey.questions.all()

    if request.method == 'POST':
        # Create response
        response = Response.objects.create(
            survey=survey,
            respondent_ip=get_client_ip(request),
            user_agent=request.META.get('HTTP_USER_AGENT', '')[:500],
        )

        # Save answers
        has_answers = False
        for question in questions:
            answer_value = request.POST.get(f'question_{question.pk}', '').strip()
            if answer_value:
                Answer.objects.create(
                    response=response,
                    question=question,
                    value=answer_value
                )
                has_answers = True

        if has_answers:
            return redirect('surveys:thank_you', slug=slug)
        else:
            response.delete()
            messages.error(request, 'Please answer at least one question.')

    context = {
        'survey': survey,
        'questions': questions,
    }
    return render(request, 'surveys/public_survey.html', context)


def thank_you(request, slug):
    """Thank you page after survey submission."""
    survey = get_object_or_404(Survey, slug=slug)
    return render(request, 'surveys/thank_you.html', {'survey': survey})


def get_client_ip(request):
    """Get client IP address from request."""
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        return x_forwarded_for.split(',')[0].strip()
    return request.META.get('REMOTE_ADDR')


# ============================================
# RESPONSES & ANALYTICS
# ============================================

@login_required
def survey_responses(request, pk):
    """View all responses and analytics for a survey."""
    survey = get_object_or_404(Survey, pk=pk, user=request.user)
    responses = survey.responses.all().order_by('-submitted_at')
    questions = survey.questions.all()

    # Pagination
    paginator = Paginator(responses, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    # Calculate analytics
    analytics = []
    for question in questions:
        answers = Answer.objects.filter(question=question)
        answer_count = answers.count()

        stat = {
            'question': question,
            'total': answer_count,
        }

        if question.question_type == 'RATING':
            values = [int(a.value) for a in answers if a.value.isdigit()]
            if values:
                stat['average'] = round(sum(values) / len(values), 1)
                stat['distribution'] = {}
                for i in range(1, 6):
                    count = len([v for v in values if v == i])
                    stat['distribution'][i] = {
                        'count': count,
                        'percent': round(count / len(values) * 100, 1)
                    }
            else:
                stat['average'] = 0
                stat['distribution'] = {i: {'count': 0, 'percent': 0} for i in range(1, 6)}
            stat['type'] = 'rating'

        elif question.question_type in ['CHOICE', 'YES_NO']:
            counts = {}
            for answer in answers:
                counts[answer.value] = counts.get(answer.value, 0) + 1

            stat['data'] = [
                {
                    'label': label,
                    'count': count,
                    'percent': round(count / answer_count * 100, 1) if answer_count else 0
                }
                for label, count in sorted(counts.items(), key=lambda x: -x[1])
            ]
            stat['type'] = 'choice'

        else:
            stat['answers'] = list(answers.values_list('value', flat=True)[:10])
            stat['type'] = 'text'

        analytics.append(stat)

    context = {
        'survey': survey,
        'page_obj': page_obj,
        'analytics': analytics,
        'total_responses': responses.count(),
        'questions': questions,
    }
    return render(request, 'surveys/survey_responses.html', context)


@login_required
def response_detail(request, pk):
    """View individual response details."""
    response = get_object_or_404(
        Response,
        pk=pk,
        survey__user=request.user
    )

    context = {
        'response': response,
        'survey': response.survey,
        'answers': response.answers.select_related('question').all(),
    }
    return render(request, 'surveys/response_detail.html', context)


@login_required
@require_POST
def response_delete(request, pk):
    """Delete a response."""
    response = get_object_or_404(Response, pk=pk, survey__user=request.user)
    survey_id = response.survey.pk
    response.delete()
    messages.success(request, 'Response deleted.')
    return redirect('surveys:survey_responses', pk=survey_id)


# ============================================
# EXPORT
# ============================================

@login_required
def export_csv(request, pk):
    """Export survey responses to CSV."""
    survey = get_object_or_404(Survey, pk=pk, user=request.user)
    responses = survey.responses.all()
    questions = survey.questions.all()

    # Create CSV response
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = f'attachment; filename="{survey.slug}-responses.csv"'

    writer = csv.writer(response)

    # Header row
    headers = ['Response ID', 'Submitted At'] + [q.text for q in questions]
    writer.writerow(headers)

    # Data rows
    for resp in responses:
        row = [
            str(resp.pk)[:8],
            resp.submitted_at.strftime('%Y-%m-%d %H:%M:%S')
        ]
        for question in questions:
            answer = resp.answers.filter(question=question).first()
            row.append(answer.value if answer else '')
        writer.writerow(row)

    return response


@login_required
def export_json(request, pk):
    """Export survey responses to JSON."""
    survey = get_object_or_404(Survey, pk=pk, user=request.user)
    responses = survey.responses.all()

    data = {
        'survey': {
            'title': survey.title,
            'description': survey.description,
            'created_at': survey.created_at.isoformat(),
        },
        'responses': []
    }

    for resp in responses:
        response_data = {
            'id': str(resp.pk),
            'submitted_at': resp.submitted_at.isoformat(),
            'answers': {}
        }
        for answer in resp.answers.select_related('question').all():
            response_data['answers'][answer.question.text] = answer.value
        data['responses'].append(response_data)

    response = HttpResponse(
        json.dumps(data, indent=2),
        content_type='application/json'
    )
    response['Content-Disposition'] = f'attachment; filename="{survey.slug}-responses.json"'
    return response
