from django.db import models

class Donateur(models.Model):
    nom = models.CharField(max_length=100)
    prenom = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    adresse = models.TextField(blank=True)
    
    def __str__(self):
        return f"{self.prenom} {self.nom}"

class Cause(models.Model):
    titre_projet = models.CharField(max_length=200)
    objectif_financier = models.DecimalField(max_digits=12, decimal_places=2)
    description = models.TextField()
    
    def __str__(self):
        return self.titre_projet
    
    @property
    def total_collecte(self):
        return sum(don.montant for don in self.don_set.all())
    
    @property
    def pourcentage(self):
        if self.objectif_financier > 0:
            return (self.total_collecte / self.objectif_financier) * 100
        return 0

class Don(models.Model):
    MODE_PAIEMENT_CHOICES = [
        ('carte', 'Carte Bancaire'),
        ('virement', 'Virement'),
        ('cheque', 'Chèque'),
    ]
    
    donateur = models.ForeignKey(Donateur, on_delete=models.CASCADE)
    montant = models.DecimalField(max_digits=10, decimal_places=2)
    cause = models.ForeignKey(Cause, on_delete=models.CASCADE)
    date = models.DateField()
    mode_paiement = models.CharField(max_length=20, choices=MODE_PAIEMENT_CHOICES)
    
    def __str__(self):
        return f"{self.montant}€ - {self.donateur}"