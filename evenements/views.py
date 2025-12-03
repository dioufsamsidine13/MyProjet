from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.db.models import Q
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from .models import Event
from .forms import EventForm
from dashboard.models import Message
from registrations.models import Registration

# Vérifie si l’utilisateur est admin/staff
def is_admin(user):
    return user.is_staff or user.is_superuser

# ---------------------
# Liste des événements
# ---------------------
@login_required
def event_list(request):
    """Affiche la liste des événements validés."""
    events = Event.objects.filter(valide=True).order_by('-created_at')
    return render(request, "evenements/list/event_list.html", {"events": events})

@login_required
def my_events(request):
    """Affiche les événements créés par l'utilisateur connecté."""
    events = Event.objects.filter(organisateur=request.user).order_by('-created_at')
    return render(request, "evenements/list/event_list.html", {"events": events, "my_events": True})

# ---------------------
# Détails et inscription
# ---------------------
@login_required
def event_detail(request, event_id):
    """Affiche les détails d'un événement et son statut d'inscription."""
    event = get_object_or_404(Event, id=event_id)
    user_registered = Registration.objects.filter(event=event, participant=request.user).exists()
    return render(request, "evenements/event_detail.html", {"event": event, "user_registered": user_registered})

# ---------------------
# Création, modification, suppression
# ---------------------
@login_required
def event_create(request):
    """Permet à un utilisateur de créer un nouvel événement (en attente de validation)."""
    if request.method == "POST":
        form = EventForm(request.POST)
        if form.is_valid():
            event = form.save(commit=False)
            event.organisateur = request.user
            event.valide = False  # Nécessite validation admin
            event.save()
            messages.success(request, "Événement créé avec succès. Il est en attente de validation par un administrateur.")
            return redirect("evenements:my_events")
    else:
        form = EventForm()
    return render(request, "evenements/form/event_form.html", {"form": form, "title": "Créer un événement"})

@login_required
def event_update(request, event_id):
    """Permet à l'organisateur de modifier son événement."""
    event = get_object_or_404(Event, id=event_id, organisateur=request.user)
    if request.method == "POST":
        form = EventForm(request.POST, instance=event)
        if form.is_valid():
            form.save()
            messages.success(request, "Événement mis à jour avec succès.")
            return redirect('evenements:my_events')
    else:
        form = EventForm(instance=event)
    return render(request, 'evenements/form/event_form.html', {
        'form': form,
        'title': 'Modifier l’événement',
        'event': event  # <-- Correction : passage de l'objet event au contexte
    })

@login_required
def confirm_delete(request, event_id):
    """Affiche une page de confirmation pour la suppression d'un événement."""
    event = get_object_or_404(Event, id=event_id, organisateur=request.user)
    return render(request, "evenements/confirm_delete.html", {"event": event})

@login_required
def event_delete(request, event_id):
    """Permet à l'organisateur de supprimer son événement."""
    event = get_object_or_404(Event, id=event_id, organisateur=request.user)
    if request.method == 'POST':
        titre = event.titre
        event.delete()
        messages.success(request, f"L'événement « {titre} » a été supprimé avec succès.")
        return redirect("evenements:my_events")
    return redirect("evenements:event_detail", event_id=event_id)

# ---------------------
# Validation par admin
# ---------------------
@user_passes_test(is_admin)
def pending_events(request):
    """Affiche la liste des événements en attente de validation."""
    statut = request.GET.get('statut', 'en_attente')
    query = request.GET.get('q', '')
    events = Event.objects.select_related('organisateur').order_by('-created_at')
    if statut == 'valide':
        events = events.filter(status=Event.STATUS_APPROVED)
    elif statut == 'rejete':
        events = events.filter(status=Event.STATUS_REJECTED)
    else:
        events = events.filter(status=Event.STATUS_PENDING)
    if query:
        events = events.filter(Q(titre__icontains=query) | Q(organisateur__username__icontains=query))
    paginator = Paginator(events, 10)
    page_number = request.GET.get('page')
    try:
        page_obj = paginator.page(page_number)
    except PageNotAnInteger:
        page_obj = paginator.page(1)
    except EmptyPage:
        page_obj = paginator.page(paginator.num_pages)
    events_en_attente = Event.objects.filter(status=Event.STATUS_PENDING).count()
    events_valides = Event.objects.filter(status=Event.STATUS_APPROVED).count()
    events_rejetes = Event.objects.filter(status=Event.STATUS_REJECTED).count()
    return render(request, 'evenements/pending_events.html', {
        'events': page_obj,
        'statut': statut,
        'events_en_attente': events_en_attente,
        'events_valides': events_valides,
        'events_rejetes': events_rejetes,
    })

@user_passes_test(is_admin)
def event_approve(request, event_id):
    """Permet à un admin de valider un événement."""
    event = get_object_or_404(Event, id=event_id)
    event.status = Event.STATUS_APPROVED
    event.valide = True
    event.save()
    # Créer un message pour l'organisateur
    Message.objects.create(
        recipient=event.organisateur,
        subject=f"Votre événement '{event.titre}' a été validé",
        body=(
            f"Félicitations ! Votre événement '{event.titre}' a été validé et est maintenant visible par tous les utilisateurs.\n\n"
            f"📅 Date : {event.date.strftime('%d/%m/%Y à %H:%M')}\n"
            f"📍 Lieu : {event.lieu}\n\n"
            f"Cordialement,\nL'équipe ProjetEvents"
        ),
        is_read=False
    )
    messages.success(request, f"L'événement « {event.titre} » a été validé.")
    return redirect('evenements:pending_events')

@user_passes_test(is_admin)
def event_reject(request, event_id):
    """Permet à un admin de rejeter un événement."""
    event = get_object_or_404(Event, id=event_id)
    if request.method == 'POST':
        event.status = Event.STATUS_REJECTED
        event.raison_rejet = request.POST.get('raison_rejet', '')
        event.save()
        # Créer un message pour l'organisateur
        Message.objects.create(
            recipient=event.organisateur,
            subject=f"Votre événement '{event.titre}' a été rejeté",
            body=(
                f"Désolé, votre événement '{event.titre}' n'a pas été validé.\n\n"
                f"📅 Date : {event.date.strftime('%d/%m/%Y à %H:%M')}\n"
                f"📍 Lieu : {event.lieu}\n"
                f"📝 Motif : {event.raison_rejet}\n\n"
                f"Cordialement,\nL'équipe ProjetEvents"
            ),
            is_read=False
        )
        messages.error(request, f"L'événement « {event.titre} » a été rejeté.")
        return redirect('evenements:pending_events')
    return render(request, 'evenements/reject_event.html', {'event': event})
