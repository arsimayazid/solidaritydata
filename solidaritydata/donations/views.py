from django.shortcuts import render, get_object_or_404, redirect
from django.db.models import Sum, Q, Count
from django.contrib.auth.decorators import login_required
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.contrib import messages
from .models import Don, Donateur, Cause


# ========== AUTH ==========
def login_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            return redirect('donations:dashboard')
        else:
            messages.error(request, 'Nom d\'utilisateur ou mot de passe incorrect!')
    
    return render(request, 'donations/login.html')


def logout_view(request):
    logout(request)
    return redirect('donations:login')


def inscription_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')
        password_confirm = request.POST.get('password_confirm')
        first_name = request.POST.get('first_name')
        last_name = request.POST.get('last_name')
        
        if password != password_confirm:
            messages.error(request, 'Les mots de passe ne correspondent pas!')
            return redirect('donations:inscription')
        
        if User.objects.filter(username=username).exists():
            messages.error(request, 'Ce nom d\'utilisateur existe déjà!')
            return redirect('donations:inscription')
        
        if User.objects.filter(email=email).exists():
            messages.error(request, 'Cet email est déjà utilisé!')
            return redirect('donations:inscription')
        
        user = User.objects.create_user(
            username=username,
            email=email,
            password=password,
            first_name=first_name,
            last_name=last_name
        )
        user.save()
        
        messages.success(request, 'Compte créé avec succès! Vous pouvez maintenant vous connecter.')
        return redirect('donations:login')
    
    return render(request, 'donations/inscription.html')


# ========== DASHBOARD ==========
@login_required
def dashboard(request):
    if Cause.objects.count() == 0:
        causes_data = [
            {'titre_projet': 'Éducation', 'objectif_financier': 50000, 'description': 'Projet éducation'},
            {'titre_projet': 'Accès à l\'eau', 'objectif_financier': 30000, 'description': 'Construction puits'},
            {'titre_projet': 'Urgence humanitaire', 'objectif_financier': 100000, 'description': 'Aide urgente'},
            {'titre_projet': 'Santé', 'objectif_financier': 75000, 'description': 'Centres santé'},
            {'titre_projet': 'Nutrition', 'objectif_financier': 40000, 'description': 'Distribution nourriture'},
        ]
        for data in causes_data:
            Cause.objects.get_or_create(titre_projet=data['titre_projet'], defaults=data)
    
    causes = Cause.objects.all()
    total_dons = Don.objects.aggregate(total=Sum('montant'))['total'] or 0
    total_donateurs = Donateur.objects.count()
    nombre_dons = Don.objects.count()
    recent_dons = Don.objects.select_related('donateur', 'cause').order_by('-date')[:10]
    
    stats_paiement = Don.objects.values('mode_paiement').annotate(
        total=Sum('montant'), count=Count('id')
    ).order_by('-total')
    
    context = {
        'causes': causes,
        'total_dons': total_dons,
        'total_donateurs': total_donateurs,
        'nombre_dons': nombre_dons,
        'recent_dons': recent_dons,
        'stats_paiement': stats_paiement,
        'is_admin': request.user.is_staff,
    }
    return render(request, 'donations/dashboard.html', context)


# ========== DONS ==========
@login_required
def liste_dons(request):
    dons = Don.objects.select_related('donateur', 'cause').all()
    
    cause_filter = request.GET.get('cause')
    mode_filter = request.GET.get('mode')
    mois_filter = request.GET.get('mois')
    annee_filter = request.GET.get('annee')
    recherche = request.GET.get('q')
    
    if cause_filter:
        dons = dons.filter(cause_id=cause_filter)
    if mode_filter:
        dons = dons.filter(mode_paiement=mode_filter)
    if mois_filter:
        dons = dons.filter(date__month=mois_filter)
    if annee_filter:
        dons = dons.filter(date__year=annee_filter)
    if recherche:
        dons = dons.filter(
            Q(donateur__nom__icontains=recherche) |
            Q(donateur__prenom__icontains=recherche) |
            Q(donateur__email__icontains=recherche)
        )
    
    total_filtre = dons.aggregate(total=Sum('montant'))['total'] or 0
    
    causes = Cause.objects.all()
    modes = Don.MODE_PAIEMENT_CHOICES
    annees = Don.objects.dates('date', 'year', order='DESC')
    
    context = {
        'dons': dons,
        'causes': causes,
        'modes': modes,
        'annees': annees,
        'total_filtre': total_filtre,
        'is_admin': request.user.is_staff,
    }
    return render(request, 'donations/liste_dons.html', context)


@login_required
def ajouter_don(request):
    causes = Cause.objects.all()
    modes = Don.MODE_PAIEMENT_CHOICES
    
    if request.method == 'POST':
        email = request.POST.get('email')
        donateur, created = Donateur.objects.get_or_create(
            email=email,
            defaults={
                'nom': request.POST.get('nom'),
                'prenom': request.POST.get('prenom'),
                'adresse': request.POST.get('adresse', '')
            }
        )
        
        cause_id = request.POST.get('cause')
        try:
            cause = Cause.objects.get(id=cause_id)
            Don.objects.create(
                donateur=donateur,
                montant=request.POST.get('montant'),
                cause=cause,
                date=request.POST.get('date'),
                mode_paiement=request.POST.get('mode_paiement')
            )
            messages.success(request, "Don enregistré avec succès!")
            return redirect('donations:liste_dons')
        except Cause.DoesNotExist:
            messages.error(request, "La cause sélectionnée n'existe pas!")
        except Exception as e:
            messages.error(request, f"Erreur: {str(e)}")
    
    context = {
        'causes': causes,
        'modes': modes,
        'is_admin': request.user.is_staff,
    }
    return render(request, 'donations/ajouter_don.html', context)


# ========== DONATEURS - GHA LISTE ==========
@login_required
def liste_donateurs(request):
    donateurs = Donateur.objects.all().annotate(
        total_dons=Sum('don__montant'),
        nombre_dons=Count('don')
    ).order_by('-total_dons')
    
    recherche = request.GET.get('q')
    if recherche:
        donateurs = donateurs.filter(
            Q(nom__icontains=recherche) |
            Q(prenom__icontains=recherche) |
            Q(email__icontains=recherche)
        )
    
    context = {
        'donateurs': donateurs,
        'is_admin': request.user.is_staff,
    }
    return render(request, 'donations/liste_donateurs.html', context)


# ========== CAUSES ==========
@login_required
def detail_cause(request, pk):
    cause = get_object_or_404(Cause, pk=pk)
    dons = Don.objects.filter(cause=cause).select_related('donateur').order_by('-date')
    
    context = {
        'cause': cause,
        'dons': dons,
        'is_admin': request.user.is_staff,
    }
    return render(request, 'donations/detail_cause.html', context)