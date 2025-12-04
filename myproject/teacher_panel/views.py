from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.http import JsonResponse, HttpResponse
from myapp.models import StudentFee
import pandas as pd
from io import BytesIO
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph
from reportlab.lib.styles import getSampleStyleSheet


def teacher_login(request):
    """Login page for teachers"""
    if request.user.is_authenticated:
        return redirect('teacher_panel:dashboard')
    
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        
        if user is not None:
            login(request, user)
            return redirect('teacher_panel:dashboard')
        else:
            messages.error(request, 'Invalid username or password')
    
    return render(request, 'teacher_panel/login.html')


def teacher_logout(request):
    """Logout view"""
    logout(request)
    messages.success(request, 'You have been logged out successfully')
    return redirect('myapp:search')


@login_required
def dashboard(request):
    """Teacher dashboard with student list"""
    students = StudentFee.objects.all()
    
    # Filters
    department = request.GET.get('department')
    subject = request.GET.get('subject')
    search = request.GET.get('search')
    
    if department:
        students = students.filter(department=department)
    if subject:
        students = students.filter(subject=subject)
    if search:
        students = students.filter(name__icontains=search) | students.filter(roll__icontains=search)
    
    # Get unique departments and subjects for filters
    departments = StudentFee.objects.values_list('department', flat=True).distinct()
    subjects = StudentFee.objects.values_list('subject', flat=True).distinct()
    
    context = {
        'students': students,
        'departments': departments,
        'subjects': subjects,
        'total_students': StudentFee.objects.count(),
        'total_amount': sum(s.amount for s in StudentFee.objects.all()),
    }
    
    return render(request, 'teacher_panel/dashboard.html', context)


@login_required
def add_student(request):
    """Add new student"""
    if request.method == 'POST':
        roll = request.POST.get('roll')
        department = request.POST.get('department')
        name = request.POST.get('name')
        subject = request.POST.get('subject')
        amount = request.POST.get('amount')
        
        try:
            StudentFee.objects.create(
                roll=roll,
                department=department,
                name=name,
                subject=subject,
                amount=amount
            )
            messages.success(request, 'Student added successfully')
        except Exception as e:
            messages.error(request, f'Error adding student: {str(e)}')
        
        return redirect('teacher_panel:dashboard')
    
    return render(request, 'teacher_panel/add_student.html')


@login_required
def edit_student(request, pk):
    """Edit student information"""
    student = get_object_or_404(StudentFee, pk=pk)
    
    if request.method == 'POST':
        student.roll = request.POST.get('roll')
        student.department = request.POST.get('department')
        student.name = request.POST.get('name')
        student.subject = request.POST.get('subject')
        student.amount = request.POST.get('amount')
        
        try:
            student.save()
            messages.success(request, 'Student updated successfully')
            return redirect('teacher_panel:dashboard')
        except Exception as e:
            messages.error(request, f'Error updating student: {str(e)}')
    
    return render(request, 'teacher_panel/edit_student.html', {'student': student})


@login_required
def delete_student(request, pk):
    """Delete student"""
    student = get_object_or_404(StudentFee, pk=pk)
    
    if request.method == 'POST':
        student.delete()
        messages.success(request, 'Student deleted successfully')
        return redirect('teacher_panel:dashboard')
    
    return render(request, 'teacher_panel/delete_confirm.html', {'student': student})


@login_required
def upload_excel(request):
    """Upload Excel file to import student data"""
    if request.method == 'POST' and request.FILES.get('excel_file'):
        excel_file = request.FILES['excel_file']
        
        try:
            # Read Excel file
            df = pd.read_excel(excel_file)
            
            # Expected columns: Roll, Department, Name, Subject, Amount
            required_columns = ['Roll', 'Department', 'Name', 'Subject', 'Amount']
            
            if not all(col in df.columns for col in required_columns):
                messages.error(request, f'Excel file must contain columns: {", ".join(required_columns)}')
                return redirect('teacher_panel:upload_excel')
            
            # Import data
            success_count = 0
            error_count = 0
            
            for _, row in df.iterrows():
                try:
                    StudentFee.objects.update_or_create(
                        roll=str(row['Roll']),
                        defaults={
                            'department': row['Department'],
                            'name': row['Name'],
                            'subject': row['Subject'],
                            'amount': float(row['Amount'])
                        }
                    )
                    success_count += 1
                except Exception as e:
                    error_count += 1
                    print(f"Error importing row: {e}")
            
            messages.success(request, f'Successfully imported {success_count} records. {error_count} errors.')
            return redirect('teacher_panel:dashboard')
            
        except Exception as e:
            messages.error(request, f'Error processing Excel file: {str(e)}')
    
    return render(request, 'teacher_panel/upload_excel.html')


@login_required
def export_excel(request):
    """Export student data to Excel"""
    students = StudentFee.objects.all()
    
    # Apply filters if provided
    department = request.GET.get('department')
    subject = request.GET.get('subject')
    
    if department:
        students = students.filter(department=department)
    if subject:
        students = students.filter(subject=subject)
    
    # Create DataFrame
    data = {
        'Roll': [s.roll for s in students],
        'Department': [s.department for s in students],
        'Name': [s.name for s in students],
        'Subject': [s.subject for s in students],
        'Amount': [s.amount for s in students],
    }
    
    df = pd.DataFrame(data)
    
    # Create Excel file
    output = BytesIO()
    with pd.ExcelWriter(output, engine='openpyxl') as writer:
        df.to_excel(writer, index=False, sheet_name='Student Fees')
    
    output.seek(0)
    
    response = HttpResponse(
        output.read(),
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    )
    response['Content-Disposition'] = 'attachment; filename="student_fees.xlsx"'
    
    return response


@login_required
def export_pdf(request):
    """Export student data to PDF"""
    students = StudentFee.objects.all()
    
    # Apply filters if provided
    department = request.GET.get('department')
    subject = request.GET.get('subject')
    
    if department:
        students = students.filter(department=department)
    if subject:
        students = students.filter(subject=subject)
    
    # Create PDF
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4)
    elements = []
    
    # Table data
    data = [['Roll', 'Department', 'Name', 'Subject', 'Amount']]
    for student in students:
        data.append([
            student.roll,
            student.department,
            student.name,
            student.subject,
            f"${student.amount}"
        ])
    
    # Create table
    table = Table(data)
    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 12),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
        ('GRID', (0, 0), (-1, -1), 1, colors.black)
    ]))
    
    elements.append(table)
    doc.build(elements)
    
    buffer.seek(0)
    
    response = HttpResponse(buffer.read(), content_type='application/pdf')
    response['Content-Disposition'] = 'attachment; filename="student_fees.pdf"'
    
    return response
