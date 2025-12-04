from django.shortcuts import render
from django.http import JsonResponse
from .models import StudentFee


def student_search_page(request):
    """Public page for students to search their payment information"""
    return render(request, 'public_viewer/student_search.html')


def get_student_data(request, roll):
    """API endpoint to fetch student data by roll number"""
    try:
        student = StudentFee.objects.get(roll=roll)
        data = {
            'success': True,
            'data': {
                'roll': student.roll,
                'department': student.department,
                'name': student.name,
                'subject': student.subject,
                'amount': str(student.amount)
            }
        }
    except StudentFee.DoesNotExist:
        data = {
            'success': False,
            'message': 'No student found with this roll number'
        }
    
    return JsonResponse(data)
