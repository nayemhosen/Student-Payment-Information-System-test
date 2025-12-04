from django.db import models


class StudentFee(models.Model):
    """Model to store student payment information"""
    roll = models.CharField(max_length=20, unique=True, db_index=True)
    department = models.CharField(max_length=50)
    name = models.CharField(max_length=100)
    subject = models.CharField(max_length=100)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['roll']
        verbose_name = 'Student Fee'
        verbose_name_plural = 'Student Fees'

    def __str__(self):
        return f"{self.roll} - {self.name}"
