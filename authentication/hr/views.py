from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from django.core.mail import send_mail
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.pdfgen import canvas
from .forms import PayslipForm

from myapp.models import CustomUser
from hr.models import Payslip

from django.utils import timezone

# 🔐 Access control: HR or superuser only
def is_hr_or_admin(user):
    return user.role == "HR" or user.is_superuser

# 🏠 HR Dashboard
@login_required
@user_passes_test(is_hr_or_admin)
def HR_dashboard(request):
    return render(request, 'Hr_dashboard.html')

from django.shortcuts import render, get_object_or_404
from num2words import num2words  # pip install num2words
from .models import Payslip

def payslip_view(request, pk):
    payslip = get_object_or_404(Payslip, pk=pk)
    employee = payslip.employee

    context = {
        "employee": employee,
        "month": payslip.month,
        "paid_days": payslip.paid_days,
        "lop_days": payslip.lop_days,
        "lopr_days": payslip.lopr_days,
        "payment_mode": payslip.mode_of_pay,
        "earnings": {
            "basic": payslip.basic,
            "hra": payslip.hra,
            "travelling_allowance": payslip.travelling_allowance,
            "medical_allowance": payslip.medical_allowance,
            "special_allowances": payslip.special_allowance,
        },
        "deductions": {
            "professional_tax": payslip.professional_tax,
            "ewf": payslip.ewf,
        },
        "gross_earnings": payslip.gross_earnings,
        "gross_deductions": payslip.gross_deductions,
        "net_pay": payslip.net_pay,
        "net_pay_in_words": num2words(payslip.net_pay, lang='en_IN').title() + " Rupees", 
        "bank": {"name": employee.bank_name, "account": employee.bank_account},
        "generated_on": payslip.generated_on,
        "company": {"logo_url": "/static/images/logo.png"},  # adjust logo path
    }
    
    return render(request, "payslip.html", context)



# 👥 Select Employee for Payslip
@login_required
@user_passes_test(is_hr_or_admin)
def generate_payslip_view(request):
    if request.method == "POST":
        emp_id = request.POST.get("employee_id")
        return redirect("payslip_view", pk=emp_id)

    employees = CustomUser.objects.filter(role="Employee")
    return render(request, "payslip_select.html", {"employees": employees})


# 📄 View Payslip Details
# @login_required
# @user_passes_test(is_hr_or_admin)
# def generate_payslip_detail(request, emp_id):
#     # emp = get_object_or_404(CustomUser, pk=emp_id)
#     # # build earnings/deductions lists (example)
#     # earnings = [
#     #     {"name": "Basic", "amount": 7020.00},
#     #     {"name": "HRA", "amount": 3060.00},
#     #     {"name": "Travelling Allowance", "amount": 1260.00},
#     #     {"name": "Medical Allowance", "amount": 1020.00},
#     #     {"name": "Special Allowances", "amount": 2640.00},
#     # ]
#     # deductions = [
#     #     {"name": "Professional Tax", "amount": 200.00},
#     #     {"name": "EWF", "amount": 600.00},
#     # ]
#     # gross_earnings = sum(item["amount"] for item in earnings)
#     # gross_deductions = sum(item["amount"] for item in deductions)
#     # net_pay = gross_earnings - gross_deductions

#     # context = {
#     #     "employee": {
#     #         "name": f"{emp.name}",
#     #         "employee_id": getattr(emp, 'employee_id', emp.pk),
#     #         "designation": getattr(emp, 'designation', ''),
#     #         "pan": getattr(emp, 'pan', ''),
#     #         "joining_date": getattr(emp, 'joining_date', ''),
#     #         "email": emp.email,
#     #     },
#     #     "earnings": earnings,
#     #     "deductions": deductions,
#     #     "gross_earnings": gross_earnings,
#     #     "gross_deductions": gross_deductions,
#     #     "net_pay": net_pay,
#     #     "net_pay_in_words": "Fourteen Thousand Two Hundred Indian Rupees",  # you can generate programmatically
#     #     "month": "July 2025",
#     #     "paid_days": 31,
#     #     "lop_days": 0,
#     #     "payment_mode": "Bank",
#     #     "bank": {"name": "Union Bank", "account": "371202010028023"},
#     #     "generated_on": timezone.now().date(),
#     # }
#     # return render(request, "payslip.html", context)

#     employee = get_object_or_404(CustomUser, id=emp_id)
#     payslip = Payslip.objects.filter(employee=employee).order_by('-generated_on').first()

#     if not payslip:
#         return render(request, 'no_payslip.html', {
#             'employee': employee,
#             'message': f"No payslip found for {employee.get_full_name()}."
#         })

#     context = {
#         'payslip': payslip,
#         'employee': employee,
#         'company_name': "Aptsol Global Pvt. Ltd.",
#         'company_address': "1st Floor, Huda Tecno Enclave, Hyderabad – 560001",
#         'company_phone': "+91 98765 43210",
#         'company_logo': None,  # Add logo path or ImageField if available
#     }
#     return render(request, 'payslip.html', context)


# # 🧾 Generate Payslip PDF
# @login_required
# @user_passes_test(is_hr_or_admin)
# def generate_payslip_pdf(request, employee_id):
#     employee = get_object_or_404(CustomUser, id=employee_id)
#     payslip = Payslip.objects.filter(employee=employee).order_by('-generated_on').first()

#     if not payslip:
#         return HttpResponse("No payslip found for this employee.", status=404)

#     response = HttpResponse(content_type='application/pdf')
#     response['Content-Disposition'] = f'attachment; filename="Payslip_{employee.username}.pdf"'

#     c = canvas.Canvas(response, pagesize=A4)
#     c.setFont("Helvetica-Bold", 16)
#     c.drawString(200, 800, f"Payslip - {employee.get_full_name()}")

#     c.setFont("Helvetica", 12)
#     y = 750
#     for item in payslip.earnings:
#         c.drawString(100, y, f"{item['name']}: ₹{item['amount']}")
#         y -= 20
#     for item in payslip.deductions:
#         c.drawString(100, y, f"{item['name']}: ₹{item['amount']}")
#         y -= 20

#     c.drawString(100, y - 10, f"Net Pay: ₹{payslip.net_pay}")
#     c.drawString(100, y - 30, f"In Words: {payslip.net_pay_words}")

#     c.showPage()
#     c.save()

#     return response
# from django.shortcuts import render, redirect
# from django.contrib.auth.decorators import login_required, user_passes_test
# from .forms import PayslipForm

# # 🔐 Access control: HR or superuser only
# def is_hr_or_admin(user):
#     return user.role == "HR" or user.is_superuser

# 🧾 Create Payslip View
@login_required
@user_passes_test(is_hr_or_admin)
def create_payslip(request):
    if request.method == "POST":
        form = PayslipForm(request.POST)
        if form.is_valid():
            payslip = form.save()
            return redirect("payslip_view",pk=payslip.id)
    else:
        form = PayslipForm()

    return render(request, "create_payslip.html", {"form": form})