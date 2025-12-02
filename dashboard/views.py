from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.db.models import Count, Q
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.utils import timezone
from datetime import datetime, timedelta
from evenements.models import Event
from registrations.models import Registration
from django.views.decorators.http import require_GET
import random

@require_GET
@login_required
def check_notifications(request):
    unread_notifications = 3  # Exemple statique
    return JsonResponse({'unread_count': unread_notifications})

@login_required
def dashboard_index(request):
    pending_events_count = Event.objects.filter(status=Event.STATUS_PENDING).count()
    categories = Event.CATEGORIES
    return render(request, 'dashboard/index.html', {
        'pending_events_count': pending_events_count,
        'categories': categories,
    })

@require_GET
@login_required
def get_stats(request):
    total_events = Event.objects.count()
    total_registrations = Registration.objects.count()
    approved_events = Event.objects.filter(status=Event.STATUS_APPROVED).count()
    pending_events = Event.objects.filter(status=Event.STATUS_PENDING).count()
    rejected_events = Event.objects.filter(status=Event.STATUS_REJECTED).count()

    now = timezone.now()
    current_month_start = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    last_month_end = current_month_start - timedelta(days=1)
    last_month_start = last_month_end.replace(day=1)

    events_current_month = Event.objects.filter(date__gte=current_month_start).count()
    events_last_month = Event.objects.filter(date__gte=last_month_start, date__lt=current_month_start).count()
    events_trend = round(((events_current_month - events_last_month) / events_last_month) * 100) if events_last_month > 0 else 0

    participants_current_month = Registration.objects.filter(date_registered__gte=current_month_start).count()
    participants_last_month = Registration.objects.filter(date_registered__gte=last_month_start, date_registered__lt=current_month_start).count()
    participants_trend = round(((participants_current_month - participants_last_month) / participants_last_month) * 100) if participants_last_month > 0 else 0

    approved_current_month = Event.objects.filter(status=Event.STATUS_APPROVED, date__gte=current_month_start).count()
    approved_last_month = Event.objects.filter(status=Event.STATUS_APPROVED, date__gte=last_month_start, date__lt=current_month_start).count()
    approved_trend = round(((approved_current_month - approved_last_month) / approved_last_month) * 100) if approved_last_month > 0 else 0

    pending_current_month = Event.objects.filter(status=Event.STATUS_PENDING, date__gte=current_month_start).count()
    pending_last_month = Event.objects.filter(status=Event.STATUS_PENDING, date__gte=last_month_start, date__lt=current_month_start).count()
    pending_trend = round(((pending_current_month - pending_last_month) / pending_last_month) * 100) if pending_last_month > 0 else 0

    rejected_current_month = Event.objects.filter(status=Event.STATUS_REJECTED, date__gte=current_month_start).count()
    rejected_last_month = Event.objects.filter(status=Event.STATUS_REJECTED, date__gte=last_month_start, date__lt=current_month_start).count()
    rejected_trend = round(((rejected_current_month - rejected_last_month) / rejected_last_month) * 100) if rejected_last_month > 0 else 0

    return JsonResponse({
        'total_events': total_events,
        'total_registrations': total_registrations,
        'approved_events': approved_events,
        'pending_events': pending_events,
        'rejected_events': rejected_events,
        'events_trend': f"+{events_trend}%" if events_trend >= 0 else f"{events_trend}%",
        'participants_trend': f"+{participants_trend}%" if participants_trend >= 0 else f"{participants_trend}%",
        'approved_trend': f"+{approved_trend}%" if approved_trend >= 0 else f"{approved_trend}%",
        'pending_trend': f"+{pending_trend}%" if pending_trend >= 0 else f"{pending_trend}%",
        'rejected_trend': f"+{rejected_trend}%" if rejected_trend >= 0 else f"{rejected_trend}%",
    })

@require_GET
@login_required
def get_chart_data(request):
    period = request.GET.get('period', 'year')
    now = timezone.now()
    if period == 'month':
        start_date = now.replace(day=1)
    elif period == 'week':
        start_date = now - timedelta(days=7)
    else:
        start_date = now.replace(month=1, day=1)

    categories_labels = []
    category_counts = []
    for code, label in Event.CATEGORIES:
        count = Event.objects.filter(categorie=code, date__gte=start_date).count()
        categories_labels.append(label)
        category_counts.append(count)

    pending_events = Event.objects.filter(status=Event.STATUS_PENDING, date__gte=start_date).count()
    approved_events = Event.objects.filter(status=Event.STATUS_APPROVED, date__gte=start_date).count()
    rejected_events = Event.objects.filter(status=Event.STATUS_REJECTED, date__gte=start_date).count()

    return JsonResponse({
        'categories': categories_labels,
        'category_counts': category_counts,
        'pending_events': pending_events,
        'approved_events': approved_events,
        'rejected_events': rejected_events,
    })

@require_GET
@login_required
def get_participants_event_data(request):
    """
    API endpoint pour récupérer les données du graphique des participants par événement.
    """
    period = request.GET.get('period', 'year')
    now = timezone.now()

    if period == 'month':
        start_date = now.replace(day=1)
    elif period == 'week':
        start_date = now - timedelta(days=7)
    else:  # year
        start_date = now.replace(month=1, day=1)

    events = Event.objects.filter(date__gte=start_date).annotate(
        participants_count=Count('registrations')
    ).order_by('-participants_count')[:10]  # Top 10 événements

    labels = [event.titre for event in events]
    data = [event.participants_count for event in events]
    background_colors = [f"hsl({random.randint(0, 360)}, 70%, 60%)" for _ in events]

    return JsonResponse({
        'labels': labels,
        'data': data,
        'background_colors': background_colors,
    })

@require_GET
@login_required
def get_participants_category_data(request):
    """
    API endpoint pour récupérer les données du graphique des participants par catégorie.
    """
    period = request.GET.get('period', 'year')
    now = timezone.now()

    if period == 'month':
        start_date = now.replace(day=1)
    elif period == 'week':
        start_date = now - timedelta(days=7)
    else:  # year
        start_date = now.replace(month=1, day=1)

    participants_by_category = Registration.objects.filter(
        event__date__gte=start_date
    ).values('event__categorie').annotate(
        total=Count('id')
    ).order_by('-total')

    categories = dict(Event.CATEGORIES)
    labels = []
    data = []

    for code, label in Event.CATEGORIES:
        total = 0
        for item in participants_by_category:
            if item['event__categorie'] == code:
                total = item['total']
                break
        labels.append(label)
        data.append(total)

    return JsonResponse({
        'labels': labels,
        'data': data,
    })

@require_GET
@login_required
def filter_events(request):
    page = request.GET.get('page', 1)
    category = request.GET.get('category', '')
    status = request.GET.get('status', '')
    start_date = request.GET.get('start_date', '')
    end_date = request.GET.get('end_date', '')
    search = request.GET.get('search', '')
    date_filter = request.GET.get('date_filter', '')

    events = Event.objects.annotate(participants_count=Count('registrations'))

    if category:
        events = events.filter(categorie=category)
    if status:
        events = events.filter(status=status)
    if start_date:
        try:
            start_date_obj = datetime.strptime(start_date, '%Y-%m-%d').date()
            events = events.filter(date__date__gte=start_date_obj)
        except ValueError:
            pass
    if end_date:
        try:
            end_date_obj = datetime.strptime(end_date, '%Y-%m-%d').date()
            events = events.filter(date__date__lte=end_date_obj)
        except ValueError:
            pass

    now = timezone.now()
    if date_filter == 'today':
        today = now.date()
        events = events.filter(date__date=today)
    elif date_filter == 'week':
        week_start = now.date() - timedelta(days=now.weekday())
        week_end = week_start + timedelta(days=6)
        events = events.filter(date__date__gte=week_start, date__date__lte=week_end)
    elif date_filter == 'month':
        month_start = now.date().replace(day=1)
        events = events.filter(date__date__gte=month_start)
    elif date_filter == 'upcoming':
        events = events.filter(date__gte=now)
    elif date_filter == 'past':
        events = events.filter(date__lt=now)

    if search:
        events = events.filter(
            Q(titre__icontains=search) |
            Q(description__icontains=search) |
            Q(lieu__icontains=search) |
            Q(organisateur__username__icontains=search)
        )

    sort_by = request.GET.get('sort_by', 'date_desc')
    if sort_by == 'date_asc':
        events = events.order_by('date')
    elif sort_by == 'title_asc':
        events = events.order_by('titre')
    elif sort_by == 'title_desc':
        events = events.order_by('-titre')
    elif sort_by == 'participants_desc':
        events = events.order_by('-participants_count')
    elif sort_by == 'participants_asc':
        events = events.order_by('participants_count')
    else:
        events = events.order_by('-date')

    paginator = Paginator(events, 10)
    try:
        events_page = paginator.page(page)
    except PageNotAnInteger:
        events_page = paginator.page(1)
    except EmptyPage:
        events_page = paginator.page(paginator.num_pages)

    events_data = []
    for event in events_page:
        status_display = ""
        if event.status == Event.STATUS_APPROVED:
            status_display = "Validé"
        elif event.status == Event.STATUS_PENDING:
            status_display = "En attente"
        elif event.status == Event.STATUS_REJECTED:
            status_display = "Rejeté"

        category_display = ""
        for code, label in Event.CATEGORIES:
            if code == event.categorie:
                category_display = label
                break

        events_data.append({
            'id': event.id,
            'titre': event.titre,
            'date': event.date.isoformat(),
            'lieu': event.lieu,
            'categorie': category_display,
            'participants_count': event.participants_count,
            'status': event.status,
            'status_display': status_display,
            'organisateur': event.organisateur.username if event.organisateur else '',
        })

    return JsonResponse({
        'events': events_data,
        'current_page': events_page.number,
        'total_pages': paginator.num_pages,
        'total_events': paginator.count,
    })


from django.http import JsonResponse
from django.db.models import Q
from evenements.models import Event # Assurez-vous que le modèle est correct
from django.utils.dateformat import format as date_format
from django.contrib.auth.decorators import login_required


@login_required
def search_suggestions(request):
    """
    API endpoint pour fournir des suggestions de recherche d'événements.
    """
    query = request.GET.get('q', '')
    if len(query) < 2:
        return JsonResponse({'suggestions': []})

    # Adaptez la requête à votre modèle Evenement
    events = Evenement.objects.filter(
        Q(titre__icontains=query) |
        Q(description__icontains=query) |
        Q(lieu__icontains=query)
    ).filter(status='approved')[:5]  # Limiter à 5 suggestions pour la performance

    suggestions = []
    for event in events:
        suggestions.append({
            'id': event.id,
            'title': event.titre,
            'date': date_format(event.date, 'd M Y'),
            'location': event.lieu
        })

    return JsonResponse({'suggestions': suggestions})
