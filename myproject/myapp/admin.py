from django.contrib import admin
from .models import StudentFee
from django.http import HttpResponse
import csv


@admin.register(StudentFee)
class StudentFeeAdmin(admin.ModelAdmin):
    list_display = ['roll', 'name', 'department', 'subject', 'amount', 'created_at']
    list_filter = ['department', 'subject']
    search_fields = ['roll', 'name', 'department', 'subject']
    list_per_page = 20
    
    actions = ['export_to_csv']
    
    def export_to_csv(self, request, queryset):
        response = HttpResponse(content_type='text/csv')
        response['Content-Disposition'] = 'attachment; filename="student_fees.csv"'
        
        writer = csv.writer(response)
        writer.writerow(['Roll', 'Department', 'Name', 'Subject', 'Amount'])
        
        for fee in queryset:
            writer.writerow([fee.roll, fee.department, fee.name, fee.subject, fee.amount])
        
        return response
    
    export_to_csv.short_description = "Export selected to CSV"
