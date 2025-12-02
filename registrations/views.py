from django.shortcuts import render, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse, HttpResponseForbidden, HttpResponse
from django.views.decorators.http import require_POST
from django.core.mail import send_mail
from django.conf import settings
from .models import Event, Registration
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from io import BytesIO

@login_required
@require_POST
def register_for_event(request, event_id):
    """Gère l'inscription ou la désinscription d'un utilisateur à un événement via AJAX."""
    event = get_object_or_404(Event.objects.select_related('organisateur'), id=event_id)
    user = request.user
    if not event.valide:
        return JsonResponse({
            'success': False,
            'message': "Cet événement n'est pas encore validé par un administrateur."
        })
    existing_registration = Registration.objects.filter(participant=user, event=event).first()
    if existing_registration:
        existing_registration.delete()
        response_data = {
            'success': True,
            'message': f"Votre inscription à {event.titre} a été annulée avec succès.",
            'action': 'unregister',
            'username': user.username,
            'full_name': user.get_full_name() or user.username,
            'count': event.registrations.count(),
        }
        if event.organisateur and event.organisateur.email:
            try:
                send_mail(
                    subject=f"Annulation d'inscription — {event.titre}",
                    message=(
                        f"Bonjour {event.organisateur.username},\n\n"
                        f"{user.username} a annulé sa participation à votre événement « {event.titre} »."
                    ),
                    from_email=settings.DEFAULT_FROM_EMAIL,
                    recipient_list=[event.organisateur.email],
                    fail_silently=False,
                )
            except Exception as e:
                response_data['email_error'] = f"Erreur lors de l'envoi de l'email à l'organisateur : {e}"
        if user.email:
            try:
                send_mail(
                    subject="Annulation d'inscription",
                    message=(
                        f"Bonjour {user.username},\n\n"
                        f"Votre désinscription de l'événement « {event.titre} » a bien été enregistrée."
                    ),
                    from_email=settings.DEFAULT_FROM_EMAIL,
                    recipient_list=[user.email],
                    fail_silently=False,
                )
            except Exception as e:
                response_data['email_error'] = f"Erreur lors de l'envoi de l'email de confirmation : {e}"
    else:
        Registration.objects.create(participant=user, event=event)
        response_data = {
            'success': True,
            'message': f"Vous êtes inscrit à {event.titre} !",
            'action': 'register',
            'username': user.username,
            'full_name': user.get_full_name() or user.username,
            'count': event.registrations.count(),
        }
        if event.organisateur and event.organisateur.email:
            try:
                send_mail(
                    subject=f"Nouveau participant — {event.titre}",
                    message=(
                        f"Bonjour {event.organisateur.username},\n\n"
                        f"{user.username} vient de s'inscrire à votre événement « {event.titre} ».\n"
                        f"📅 Date : {event.date.strftime('%d/%m/%Y à %H:%M')}\n"
                        f"📍 Lieu : {event.lieu}\n\n"
                        f"Cordialement,\nPlateforme ProjetEvents"
                    ),
                    from_email=settings.DEFAULT_FROM_EMAIL,
                    recipient_list=[event.organisateur.email],
                    fail_silently=False,
                )
            except Exception as e:
                response_data['email_error'] = f"Erreur lors de l'envoi de l'email à l'organisateur : {e}"
        if user.email:
            try:
                send_mail(
                    subject="Confirmation d'inscription",
                    message=(
                        f"Bonjour {user.username},\n\n"
                        f"Votre inscription à l'événement « {event.titre} » a bien été enregistrée.\n"
                        f"📅 Date : {event.date.strftime('%d/%m/%Y à %H:%M')}\n"
                        f"📍 Lieu : {event.lieu}\n\n"
                        f"Merci de votre participation !"
                    ),
                    from_email=settings.DEFAULT_FROM_EMAIL,
                    recipient_list=[user.email],
                    fail_silently=False,
                )
            except Exception as e:
                response_data['email_error'] = f"Erreur lors de l'envoi de l'email de confirmation : {e}"
    return JsonResponse(response_data)

@login_required
def my_registrations(request):
    """Liste des événements auxquels l'utilisateur est inscrit."""
    registrations = Registration.objects.filter(participant=request.user)
    return render(request, "registrations/list.html", {"registrations": registrations})

@login_required
def participants_list(request, event_id):
    """Affiche la liste des participants d'un événement (réservé à l'organisateur)."""
    event = get_object_or_404(Event, id=event_id)
    if request.user != event.organisateur:
        return HttpResponseForbidden("Vous n'êtes pas autorisé à voir cette page.")
    participants = Registration.objects.filter(event=event).select_related("participant")
    return render(request, "registrations/participants_list.html", {
        "event": event,
        "participants": participants,
    })

@login_required
def export_participants_pdf(request, event_id):
    """Génère un PDF listant les participants."""
    event = get_object_or_404(Event, id=event_id)
    if request.user != event.organisateur:
        return HttpResponseForbidden("Vous n'avez pas la permission d'exporter ce document.")
    participants = Registration.objects.filter(event=event).select_related("participant").order_by("-date_registered")
    response = HttpResponse(content_type="application/pdf")
    response["Content-Disposition"] = f'attachment; filename="participants_{event.titre}.pdf"'
    doc = SimpleDocTemplate(response, pagesize=A4, rightMargin=0.5 * inch, leftMargin=0.5 * inch, topMargin=0.5 * inch, bottomMargin=0.5 * inch)
    styles = getSampleStyleSheet()
    custom_style1 = ParagraphStyle(name="CenteredTitle", alignment=TA_CENTER, fontSize=16, leading=20, spaceAfter=20, textColor=colors.HexColor("#1e40af"))
    styles.add(custom_style1)
    custom_style2 = ParagraphStyle(name="EventInfo", fontSize=12, leading=16, spaceAfter=10, textColor=colors.black)
    styles.add(custom_style2)
    elements = []
    elements.append(Paragraph(f"Liste des participants — {event.titre}", styles["CenteredTitle"]))
    event_info = [
        [" Date ", event.date.strftime("%d/%m/%Y %H:%M")],
        [" Lieu ", event.lieu],
        [" Nombre de participants ", str(participants.count())],
    ]
    event_table = Table(event_info, colWidths=[1.5 * inch, 4 * inch])
    event_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#e0f2fe")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.black),
        ("ALIGN", (0, 0), (-1, -1), "LEFT"),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("BOTTOMPADDING", (0, 0), (-1, 0), 8),
        ("GRID", (0, 0), (-1, -1), 1, colors.HexColor("#93c5fd")),
    ]))
    elements.append(event_table)
    elements.append(Spacer(1, 0.3 * inch))
    data = [
        ["Numéro", "Prénom", "Nom", "Email", "Téléphone", "Date d'inscription", "Confirmé"]
    ]
    for i, reg in enumerate(participants, start=1):
        participant = reg.participant
        data.append([
            str(i),
            participant.first_name or "N/A",
            participant.last_name or "N/A",
            participant.email or "N/A",
            getattr(participant, 'phone_number', "Non fourni"),
            reg.date_registered.strftime("%d/%m/%Y %H:%M"),
            "Oui" if reg.confirmed else "Non"
        ])
    col_widths = [0.5 * inch, 1.2 * inch, 1.2 * inch, 2 * inch, 1.2 * inch, 1.5 * inch, 0.8 * inch]
    table = Table(data, colWidths=col_widths, repeatRows=1)
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1e40af")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("ALIGN", (0, 0), (-1, 0), "CENTER"),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, 0), 10),
        ("BOTTOMPADDING", (0, 0), (-1, 0), 8),
        ("BACKGROUND", (0, 1), (-1, -1), colors.HexColor("#f8fafc")),
        ("GRID", (0, 0), (-1, -1), 1, colors.HexColor("#e2e8f0")),
        ("ALIGN", (0, 1), (-1, -1), "LEFT"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("FONTSIZE", (0, 1), (-1, -1), 9),
    ]))
    elements.append(table)
    doc.build(elements)
    return response

@login_required
@require_POST
def toggle_registration_confirmation(request, registration_id):
    """Confirmer ou annuler une inscription."""
    registration = get_object_or_404(Registration, id=registration_id)
    if request.user != registration.event.organisateur:
        return HttpResponseForbidden("Vous n'êtes pas autorisé à effectuer cette action.")
    registration.confirmed = not registration.confirmed
    registration.save()
    if registration.confirmed:
        subject = f"Votre inscription à {registration.event.titre} a été confirmée"
        message = (
            f"Bonjour {registration.participant.username},\n\n"
            f"Votre inscription à l'événement « {registration.event.titre} » a été confirmée.\n"
            f"📅 Date : {registration.event.date.strftime('%d/%m/%Y à %H:%M')}\n"
            f"📍 Lieu : {registration.event.lieu}\n\n"
            f"Merci de votre participation !"
        )
    else:
        subject = f"Votre inscription à {registration.event.titre} a été annulée"
        message = (
            f"Bonjour {registration.participant.username},\n\n"
            f"Votre inscription à l'événement « {registration.event.titre} » a été annulée.\n"
            f"N'hésitez pas à nous contacter pour plus d'informations.\n\n"
            f"Cordialement,\nPlateforme ProjetEvents"
        )
    try:
        send_mail(
            subject=subject,
            message=message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[registration.participant.email],
            fail_silently=False,
        )
    except Exception as e:
        return JsonResponse({
            'success': True,
            'message': f"L'inscription a été {'confirmée' if registration.confirmed else 'annulée'}.",
            'email_error': f"Erreur lors de l'envoi de l'email : {e}"
        })
    return JsonResponse({
        'success': True,
        'message': f"L'inscription a été {'confirmée' if registration.confirmed else 'annulée'}.",
        'confirmed': registration.confirmed,
    })
