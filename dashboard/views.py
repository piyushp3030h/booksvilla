import os
import time

import requests
import wikipedia
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import get_object_or_404, redirect, render
from django.views import generic
from googleapiclient.discovery import build
from googletrans import Translator

from .forms import (
    Dashboardfom,
    HomeworkForm,
    NotesForm,
    TodoForm,
    TranslationForm,
    UserRegisterationForm,
    conversionform,
    conversionlengthform,
    conversionmassform,
)
from .models import Homework, Notes, Todo


def home(request):
    return render(request, 'dashboard/home.html')


@login_required
def notes(request):
    if request.method == 'POST':
        form = NotesForm(request.POST)
        if form.is_valid():
            note = Notes(
                user=request.user,
                title=form.cleaned_data['title'],
                description=form.cleaned_data['description'],
            )
            note.save()
            messages.success(request, f'Notes added from {request.user.username} successfully.')
            return redirect('notes')
    else:
        form = NotesForm()

    user_notes = Notes.objects.filter(user=request.user).order_by('-id')
    return render(request, 'dashboard/notes.html', {'notes': user_notes, 'form': form})


@login_required
def delete_note(request, pk=None):
    get_object_or_404(Notes, id=pk, user=request.user).delete()
    return redirect('notes')


class NotesDetailView(LoginRequiredMixin, generic.DetailView):
    model = Notes

    def get_queryset(self):
        return Notes.objects.filter(user=self.request.user)


@login_required
def homework(request):
    if request.method == 'POST':
        form = HomeworkForm(request.POST)
        if form.is_valid():
            homeworks = Homework(
                user=request.user,
                subject=form.cleaned_data['subject'],
                tittle=form.cleaned_data['tittle'],
                description=form.cleaned_data['description'],
                due=form.cleaned_data['due'],
                is_finished=form.cleaned_data.get('is_finished', False),
            )
            homeworks.save()
            messages.success(request, f'Homework added from {request.user.username}!')
            return redirect('homework')
    else:
        form = HomeworkForm()

    user_homework = Homework.objects.filter(user=request.user).order_by('due')
    context = {
        'homeworks': user_homework,
        'homeworks_done': not user_homework.exists(),
        'form': form,
    }
    return render(request, 'dashboard/homework.html', context)


@login_required
def update_homework(request, pk=None):
    hw = get_object_or_404(Homework, id=pk, user=request.user)
    hw.is_finished = not hw.is_finished
    hw.save(update_fields=['is_finished'])
    return redirect('homework')


@login_required
def delete_homework(request, pk=None):
    get_object_or_404(Homework, id=pk, user=request.user).delete()
    return redirect('homework')


def youtube(request):
    if request.method == 'POST':
        form = Dashboardfom(request.POST)
        if form.is_valid():
            text = form.cleaned_data['text']
            api_key = os.environ.get('YOUTUBE_API_KEY')
            if not api_key:
                messages.warning(request, 'YouTube search is unavailable: YOUTUBE_API_KEY is not configured.')
                return render(request, 'dashboard/youtube.html', {'form': form})

            try:
                yt = build('youtube', 'v3', developerKey=api_key)
                search_response = yt.search().list(
                    q=text,
                    part='snippet',
                    type='video',
                    maxResults=10,
                ).execute()
            except Exception:
                messages.warning(request, 'Unable to fetch YouTube results right now. Please try again later.')
                return render(request, 'dashboard/youtube.html', {'form': form})

            result_list = []
            for item in search_response.get('items', []):
                snippet = item.get('snippet', {})
                thumbnails = snippet.get('thumbnails', {})
                thumb_url = (
                    thumbnails.get('high', {}).get('url')
                    or thumbnails.get('default', {}).get('url', '')
                )
                video_id = item.get('id', {}).get('videoId', '')
                result_list.append({
                    'title': snippet.get('title', ''),
                    'channel': snippet.get('channelTitle', ''),
                    'thumbnails': thumb_url,
                    'published': snippet.get('publishedAt', ''),
                    'description': snippet.get('description', ''),
                    'link': f'https://www.youtube.com/watch?v={video_id}' if video_id else '#',
                })

            return render(request, 'dashboard/youtube.html', {'form': form, 'results': result_list})
    else:
        form = Dashboardfom()

    return render(request, 'dashboard/youtube.html', {'form': form})


@login_required
def todo(request):
    if request.method == 'POST':
        form = TodoForm(request.POST)
        if form.is_valid():
            todos = Todo(
                user=request.user,
                title=form.cleaned_data['title'],
                is_finished=form.cleaned_data.get('is_finished', False),
            )
            todos.save()
            messages.success(request, f'Todo added from {request.user.username}!')
            return redirect('todo')
    else:
        form = TodoForm()

    user_todos = Todo.objects.filter(user=request.user).order_by('-id')
    context = {
        'todos': user_todos,
        'form': form,
        'todos_done': not user_todos.exists(),
    }
    return render(request, 'dashboard/todo.html', context)


@login_required
def update_todo(request, pk=None):
    item = get_object_or_404(Todo, id=pk, user=request.user)
    item.is_finished = not item.is_finished
    item.save(update_fields=['is_finished'])
    return redirect('todo')


@login_required
def delete_todo(request, pk=None):
    get_object_or_404(Todo, id=pk, user=request.user).delete()
    return redirect('todo')


def books(request):
    if request.method == 'POST':
        form = Dashboardfom(request.POST)
        if form.is_valid():
            text = form.cleaned_data['text']
            try:
                response = requests.get(
                    'https://www.googleapis.com/books/v1/volumes',
                    params={'q': text, 'maxResults': 10},
                    timeout=10,
                )
                response.raise_for_status()
                answer = response.json()
            except (requests.RequestException, ValueError):
                messages.warning(request, 'Unable to fetch books right now. Please try again later.')
                return render(request, 'dashboard/books.html', {'form': form})

            result_list = []
            for item in answer.get('items', [])[:10]:
                volume_info = item.get('volumeInfo', {})
                image_links = volume_info.get('imageLinks') or {}
                result_list.append({
                    'title': volume_info.get('title', 'Untitled'),
                    'subtitle': volume_info.get('subtitle'),
                    'description': volume_info.get('description'),
                    'count': volume_info.get('pageCount'),
                    'catagories': volume_info.get('categories'),
                    'rating': volume_info.get('averageRating'),
                    'thumbnail': image_links.get('thumbnail', ''),
                    'preview': volume_info.get('previewLink', '#'),
                })

            return render(request, 'dashboard/books.html', {'form': form, 'results': result_list})
    else:
        form = Dashboardfom()

    return render(request, 'dashboard/books.html', {'form': form})


def dictionary(request):
    retries = 3
    if request.method == 'POST':
        form = TranslationForm(request.POST)
        if form.is_valid():
            text = form.cleaned_data.get('word')
            language = form.cleaned_data.get('language')
            for attempt in range(retries):
                try:
                    translator = Translator()
                    translation = translator.translate(text, dest=language)
                    return render(
                        request,
                        'dashboard/dictionary.html',
                        {'form': form, 'input': text, 'answer': translation.text},
                    )
                except Exception:
                    if attempt < retries - 1:
                        time.sleep(1)
            messages.warning(request, 'Translation service timed out. Please try again.')
            return render(request, 'dashboard/dictionary.html', {'form': form, 'input': text})
    else:
        form = TranslationForm()

    return render(request, 'dashboard/dictionary.html', {'form': form})


def wiki(request):
    if request.method == 'POST':
        form = Dashboardfom(request.POST)
        if form.is_valid():
            text = form.cleaned_data['text']
            try:
                search = wikipedia.page(text)
                return render(
                    request,
                    'dashboard/wiki.html',
                    {
                        'form': form,
                        'title': search.title,
                        'link': search.url,
                        'details': search.summary,
                    },
                )
            except wikipedia.DisambiguationError as exc:
                options = ', '.join(exc.options[:5])
                messages.warning(request, f'Topic is ambiguous. Try being more specific (e.g., {options}).')
            except wikipedia.PageError:
                messages.warning(request, f'No Wikipedia page found for "{text}".')
            except Exception:
                messages.warning(request, 'Unable to reach Wikipedia right now.')
            return render(request, 'dashboard/wiki.html', {'form': form})
    else:
        form = Dashboardfom()

    return render(request, 'dashboard/wiki.html', {'form': form})


def conversion(request):
    if request.method == 'POST':
        form = conversionform(request.POST)
        measurement = request.POST.get('measurement')
        context = {'form': form, 'input': False}

        if measurement == 'length':
            measurement_form = conversionlengthform()
            context = {'form': form, 'm_form': measurement_form, 'input': True}
            raw_input = request.POST.get('input', '').strip()
            if raw_input:
                first = request.POST.get('measure1')
                second = request.POST.get('measure2')
                try:
                    value = float(raw_input)
                    if value >= 0:
                        if first == second:
                            result = value
                        elif first == 'yard' and second == 'foot':
                            result = value * 3
                        elif first == 'foot' and second == 'yard':
                            result = value / 3
                        else:
                            result = value
                        context['answer'] = f'{raw_input} {first} = {result:g} {second}'
                    else:
                        messages.warning(request, 'Please enter a non-negative number.')
                except ValueError:
                    messages.warning(request, 'Please enter a valid number.')
        elif measurement == 'mass':
            measurement_form = conversionmassform()
            context = {'form': form, 'm_form': measurement_form, 'input': True}
            raw_input = request.POST.get('input', '').strip()
            if raw_input:
                first = request.POST.get('measure1')
                second = request.POST.get('measure2')
                try:
                    value = float(raw_input)
                    if value >= 0:
                        if first == second:
                            result = value
                        elif first == 'pound' and second == 'kilogram':
                            result = value * 0.453592
                        elif first == 'kilogram' and second == 'pound':
                            result = value * 2.20462
                        else:
                            result = value
                        context['answer'] = f'{raw_input} {first} = {result:g} {second}'
                    else:
                        messages.warning(request, 'Please enter a non-negative number.')
                except ValueError:
                    messages.warning(request, 'Please enter a valid number.')
        return render(request, 'dashboard/conversion.html', context)

    form = conversionform()
    return render(request, 'dashboard/conversion.html', {'form': form, 'input': False})


def register(request):
    if request.method == 'POST':
        form = UserRegisterationForm(request.POST)
        if form.is_valid():
            form.save()
            username = form.cleaned_data.get('username')
            messages.success(request, f'Account created for {username}!')
            return redirect('login')
    else:
        form = UserRegisterationForm()

    return render(request, 'dashboard/register.html', {'form': form})


@login_required
def profile(request):
    homeworks = Homework.objects.filter(is_finished=False, user=request.user)
    todos = Todo.objects.filter(is_finished=False, user=request.user)
    context = {
        'homeworks': homeworks,
        'todos': todos,
        'homeworks_done': not homeworks.exists(),
        'todos_done': not todos.exists(),
    }
    return render(request, 'dashboard/profile.html', context)
