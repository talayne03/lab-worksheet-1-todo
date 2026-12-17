from django import forms

from .models import Todo


class TodoForm(forms.ModelForm):
    class Meta:
        model = Todo
        # created_at is left out so the user cannot change it.
        fields = ["title", "description", "completed"]
        widgets = {"description": forms.Textarea(attrs={"rows": 5})}
        # CharField strips surrounding whitespace before validating, so a title
        # made only of spaces becomes empty and raises the "required" error.
        # The 150 character limit comes from the model and is checked here too.
        error_messages = {
            "title": {
                "required": "Enter a title. It cannot be empty or only spaces.",
                "max_length": "The title can be at most %(limit_value)d characters "
                "(it has %(show_value)d).",
            }
        }
