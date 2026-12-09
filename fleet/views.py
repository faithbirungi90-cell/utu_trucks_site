from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.core.mail import send_mail
from django.conf import settings
from .models import TruckCategory, TruckModel, QuoteRequest
from .forms import FleetInquiryForm


def home(request):
    trucks = TruckModel.objects.all().order_by('id')
    featured_truck = TruckModel.objects.filter(featured=True).first() or trucks.first()

    return render(
        request,
        'fleet/home.html',
        {
            'trucks': trucks,
            'featured_truck': featured_truck,
        },
    )


def lineup(request, category_slug=None):
    # Order by creation ID so it follows the intended fleet sequence
    trucks = TruckModel.objects.select_related('category').all().order_by('id')
    categories = TruckCategory.objects.all().order_by('id')

    # Support both /lineup/<category_slug>/ and /lineup/?category=<slug>
    active_category = category_slug or request.GET.get('category')
    if active_category:
        trucks = trucks.filter(category__slug=active_category)

    return render(
        request,
        'fleet/lineup.html',
        {
            'categories': categories,
            'trucks': trucks,
            'selected_category': active_category,
        },
    )


def truck_detail(request, pk):
    truck = get_object_or_404(TruckModel, pk=pk)
    related_trucks = (
        TruckModel.objects.filter(category=truck.category)
        .exclude(pk=pk)
        .order_by('id')[:3]
    )
    # Safely fetch related inline gallery images if available
    gallery_manager = getattr(truck, 'images', None)
    gallery_images = gallery_manager.all() if gallery_manager is not None else []

    return render(
        request,
        'fleet/truck_detail.html',
        {
            'truck': truck,
            'related_trucks': related_trucks,
            'gallery_images': gallery_images,
        },
    )


def technology(request):
    return render(request, 'fleet/technology.html')


def financing_view(request):
    return render(request, 'fleet/financing.html')


def dc_charging_view(request):
    return render(request, 'fleet/dc_charging.html')


def get_quote(request):
    trucks = TruckModel.objects.all().order_by('id')
    selected_truck_id = request.GET.get('truck_id')

    if request.method == 'POST':
        full_name = (request.POST.get('full_name') or '').strip()
        company_name = (request.POST.get('company_name') or 'N/A').strip()
        email = (request.POST.get('email') or '').strip()
        phone = (request.POST.get('phone') or '').strip()
        truck_id = request.POST.get('truck_id')
        message = (request.POST.get('message') or 'None').strip()

        truck_obj = (
            TruckModel.objects.filter(id=truck_id).first() if truck_id else None
        )

        # 1. Save to database
        QuoteRequest.objects.create(
            full_name=full_name,
            company_name=company_name,
            email=email,
            phone=phone,
            truck_model=truck_obj,
            message=message,
        )

        # 2. Build email notification
        truck_name = truck_obj.name if truck_obj else 'General Inquiry / Unspecified'
        subject = f"New Commercial Fleet Quote Request - {full_name}"
        email_body = f"""
New Quote Request Received:

Client Details:
- Name: {full_name}
- Company: {company_name}
- Email: {email}
- Phone: {phone}
- Requested Model: {truck_name}

Message / Notes:
{message}
"""

        # 3. Send email to Customer Care without blocking quote creation
        try:
            send_mail(
                subject=subject,
                message=email_body,
                from_email=getattr(settings, 'DEFAULT_FROM_EMAIL', 'noreply@utufleet.africa'),
                recipient_list=['customercare@utucars.africa'],
                fail_silently=False,
            )
        except Exception:
            pass

        messages.success(
            request,
            'Thank you! Your quote request has been sent to UTU Fleet Sales.',
        )
        return redirect('get_quote')

    return render(
        request,
        'fleet/quote.html',
        {
            'trucks': trucks,
            'selected_truck_id': selected_truck_id,
        },
    )


def inquiry_view(request):
    if request.method == 'POST':
        form = FleetInquiryForm(request.POST)
        if form.is_valid():
            inquiry = form.save()

            send_mail(
                subject=f"New Fleet Inquiry from {inquiry.name}",
                message=(
                    f"Name: {inquiry.name}\n"
                    f"Email: {inquiry.email}\n"
                    f"Phone: {inquiry.phone}\n"
                    f"Vehicle: {inquiry.vehicle_type}\n"
                    f"Range: {inquiry.desired_range}\n"
                    f"Fleet Size: {inquiry.fleet_size}\n\n"
                    f"Questions:\n{inquiry.specific_questions}"
                ),
                from_email=getattr(settings, 'DEFAULT_FROM_EMAIL', 'noreply@utufleet.africa'),
                recipient_list=['inquiries@utucars.africa'],
                fail_silently=True,
            )
            return render(request, 'fleet/inquiry_success.html', {'inquiry': inquiry})
    else:
        form = FleetInquiryForm()

    return render(request, 'fleet/inquiry_form.html', {'form': form})