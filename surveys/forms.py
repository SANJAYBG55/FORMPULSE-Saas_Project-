from django import forms
from .models import Survey, Question


class SurveyForm(forms.ModelForm):
    """Form for creating and editing surveys."""

    class Meta:
        model = Survey
        fields = ['title', 'description', 'status', 'thank_you_message', 'primary_color']
        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'form-input',
                'placeholder': 'Enter survey title',
                'autofocus': True,
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-input',
                'placeholder': 'Add a description to help respondents understand the purpose of this survey (optional)',
                'rows': 3,
            }),
            'status': forms.Select(attrs={
                'class': 'form-input',
            }),
            'thank_you_message': forms.Textarea(attrs={
                'class': 'form-input',
                'placeholder': 'Thank you for your feedback!',
                'rows': 2,
            }),
            'primary_color': forms.TextInput(attrs={
                'class': 'form-input',
                'type': 'color',
                'style': 'height: 50px; padding: 5px;',
            }),
        }


class QuestionForm(forms.ModelForm):
    """Form for creating and editing questions."""

    options_text = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={
            'class': 'form-input',
            'placeholder': 'Enter each option on a new line:\nOption 1\nOption 2\nOption 3',
            'rows': 4,
        }),
        help_text='Required for Multiple Choice questions. Enter one option per line.'
    )

    class Meta:
        model = Question
        fields = ['text', 'question_type', 'is_required', 'placeholder']
        widgets = {
            'text': forms.TextInput(attrs={
                'class': 'form-input',
                'placeholder': 'Enter your question',
            }),
            'question_type': forms.Select(attrs={
                'class': 'form-input',
                'id': 'question-type-select',
            }),
            'is_required': forms.CheckboxInput(attrs={
                'class': 'h-5 w-5 text-indigo-600 border-gray-300 rounded focus:ring-indigo-500',
            }),
            'placeholder': forms.TextInput(attrs={
                'class': 'form-input',
                'placeholder': 'Placeholder text (optional)',
            }),
        }

    def clean(self):
        cleaned_data = super().clean()
        question_type = cleaned_data.get('question_type')
        options_text = cleaned_data.get('options_text', '')

        if question_type == 'CHOICE':
            if not options_text.strip():
                raise forms.ValidationError({
                    'options_text': 'Please provide options for multiple choice questions.'
                })
            options = [opt.strip() for opt in options_text.strip().split('\n') if opt.strip()]
            if len(options) < 2:
                raise forms.ValidationError({
                    'options_text': 'Please provide at least 2 options.'
                })
            cleaned_data['options'] = options
        else:
            cleaned_data['options'] = None

        return cleaned_data

    def save(self, commit=True):
        instance = super().save(commit=False)
        if 'options' in self.cleaned_data:
            instance.options = self.cleaned_data['options']
        if commit:
            instance.save()
        return instance


class QuestionOrderForm(forms.Form):
    """Form for reordering questions."""
    order = forms.CharField(widget=forms.HiddenInput())


class SurveyShareForm(forms.Form):
    """Form for sharing surveys."""
    emails = forms.CharField(
        widget=forms.Textarea(attrs={
            'class': 'form-input',
            'placeholder': 'Enter email addresses, one per line',
            'rows': 5,
        }),
        help_text='Enter email addresses separated by new lines.'
    )
    message = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={
            'class': 'form-input',
            'placeholder': 'Add a personal message (optional)',
            'rows': 3,
        })
    )
