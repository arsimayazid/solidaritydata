from django.db.models.signals import post_migrate
from django.dispatch import receiver
from .models import Cause


@receiver(post_migrate)
def create_default_causes(sender, **kwargs):
    if sender.name == 'donations':
        causes_data = [
            {
                'titre_projet': 'Éducation',
                'objectif_financier': 50000,
                'description': 'Projet d\'éducation pour les enfants défavorisés'
            },
            {
                'titre_projet': 'Accès à l\'eau',
                'objectif_financier': 30000,
                'description': 'Construction de puits et points d\'eau potable'
            },
            {
                'titre_projet': 'Urgence humanitaire',
                'objectif_financier': 100000,
                'description': 'Aide d\'urgence pour les populations en détresse'
            },
            {
                'titre_projet': 'Santé',
                'objectif_financier': 75000,
                'description': 'Construction de centres de santé et approvisionnement médical'
            },
            {
                'titre_projet': 'Nutrition',
                'objectif_financier': 40000,
                'description': 'Distribution de nourriture et lutte contre la malnutrition'
            }
        ]
        
        for data in causes_data:
            Cause.objects.get_or_create(
                titre_projet=data['titre_projet'],
                defaults=data
            )
        
        print(f"✅ Causes par défaut créées: {Cause.objects.count()}")