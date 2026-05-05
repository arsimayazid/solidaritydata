from django.contrib import admin
from django.utils.html import format_html
from .models import Donateur, Cause, Don
import csv
from django.http import HttpResponse


@admin.register(Donateur)
class DonateurAdmin(admin.ModelAdmin):
    list_display = ['nom', 'prenom', 'email', 'adresse']
    search_fields = ['nom', 'prenom', 'email']
    list_filter = ['nom']
    ordering = ['nom']


@admin.register(Cause)
class CauseAdmin(admin.ModelAdmin):
    list_display = ['titre_projet', 'objectif_financier', 'total_collecte', 'pourcentage_bar', 'description_courte']
    search_fields = ['titre_projet']
    list_filter = ['titre_projet']
    ordering = ['titre_projet']
    
    def total_collecte(self, obj):
        return f"{obj.total_collecte:,.2f} €"
    total_collecte.short_description = "Collecté"
    
    def pourcentage_bar(self, obj):
        pct = obj.pourcentage
        color = "green" if pct >= 100 else "orange" if pct >= 50 else "red"
        return format_html(
            '<div style="width:100%;background:#eee;border-radius:5px;">'
            '<div style="width:{}%;background:{};color:white;text-align:center;padding:3px;border-radius:5px;">'
            '{:.1f}%</div></div>',
            min(pct, 100), color, pct
        )
    pourcentage_bar.short_description = "Progression"
    
    def description_courte(self, obj):
        return obj.description[:100] + "..." if len(obj.description) > 100 else obj.description
    description_courte.short_description = "Description"


@admin.register(Don)
class DonAdmin(admin.ModelAdmin):
    list_display = ['donateur', 'montant_colore', 'cause', 'date', 'mode_paiement_badge']
    list_filter = ['cause', 'mode_paiement', 'date']
    search_fields = ['donateur__nom', 'donateur__prenom', 'donateur__email']
    date_hierarchy = 'date'
    list_per_page = 25
    ordering = ['-date']
    
    actions = ['exporter_csv', 'exporter_excel']
    
    def montant_colore(self, obj):
        return format_html('<span style="color:green;font-weight:bold;">{:.2f} €</span>', obj.montant)
    montant_colore.short_description = "Montant"
    
    def mode_paiement_badge(self, obj):
        colors = {
            'carte': '#007bff',
            'virement': '#17a2b8',
            'cheque': '#ffc107',
        }
        color = colors.get(obj.mode_paiement, '#6c757d')
        return format_html(
            '<span style="background:{};color:white;padding:4px 8px;border-radius:12px;font-size:12px;">{}</span>',
            color, obj.get_mode_paiement_display()
        )
    mode_paiement_badge.short_description = "Paiement"
    
    def exporter_csv(self, request, queryset):
        response = HttpResponse(content_type='text/csv; charset=utf-8')
        response['Content-Disposition'] = 'attachment; filename="dons_export.csv"'
        response.write(u'\ufeff')
        writer = csv.writer(response)
        writer.writerow(['ID', 'Donateur', 'Email', 'Montant', 'Cause', 'Date', 'Mode Paiement'])
        for don in queryset:
            writer.writerow([
                don.id,
                str(don.donateur),
                don.donateur.email,
                don.montant,
                str(don.cause),
                don.date.strftime('%d/%m/%Y'),
                don.get_mode_paiement_display()
            ])
        return response
    exporter_csv.short_description = "📥 Exporter en CSV"
    
    def exporter_excel(self, request, queryset):
        response = HttpResponse(content_type='text/csv; charset=utf-8')
        response['Content-Disposition'] = 'attachment; filename="dons_export.xls"'
        response.write(u'\ufeff')
        writer = csv.writer(response, delimiter='\t')
        writer.writerow(['ID', 'Donateur', 'Email', 'Montant', 'Cause', 'Date', 'Mode Paiement'])
        for don in queryset:
            writer.writerow([
                don.id,
                str(don.donateur),
                don.donateur.email,
                don.montant,
                str(don.cause),
                don.date.strftime('%d/%m/%Y'),
                don.get_mode_paiement_display()
            ])
        return response
    exporter_excel.short_description = "📊 Exporter en Excel"