from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.models import User
from django.contrib.auth import authenticate
from .imageexp import extract_text_from_image
from .models import Loggerbook
import re
from django.db.models import Sum
from django.db.models.functions import TruncMonth
from django.contrib import messages
from .spendcal import get_max_category, get_total_month  # If you move them to utils.py


def index(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(username=username, password=password)
        if user:
            return redirect('home', userid=user.id)
        else:
            return render(request, 'login.html', {'error': 'Username or password is incorrect'})
    return render(request, 'login.html')


def signup(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        email = request.POST.get('email')

        if not username or not password or not email:
            return render(request, 'signup.html', {'error': 'All fields are required'})

        if User.objects.filter(username=username).exists():
            return render(request, 'signup.html', {'error': 'Username already taken'})

        user = User.objects.create_user(username=username, password=password, email=email)
        return render(request, 'login.html')

    return render(request, 'signup.html')



def book(request, userid):
    context = {}
    user = get_object_or_404(User, id=userid)

    # Fetch existing posts
    posts = Loggerbook.objects.filter(userid=user).order_by('-id')
    context['userid'] = user.id
    context['username'] = user.username
    context['posts'] = posts

    # Max category & total month
    max_cat = get_max_category(user)
    context['max_category'] = max_cat['category']
    context['max_category_amount'] = max_cat['amount']
    context['total_month'] = get_total_month(user)

    # Handle POST (image upload & save)
    if request.method == 'POST':
        category = request.POST.get('category')
        img = request.FILES.get('bill_image')

        if not img:
            context['error'] = "No image uploaded."
            return render(request, 'home.html', context)

        try:
            # Extract text from uploaded image
            text = extract_text_from_image(img)
            lines = [line.strip() for line in text.split('\n') if line.strip()]
            buyer = lines[0] if lines else "Unknown"

            # Find amount in text
            amount_pattern = r'(?:Total|Amount|Grand Total|total value|Total Value|NET AMT)[^\d]*(₹|Rs\.?)?\s?([\d,]+(?:\.\d{1,3})?)'
            matches = re.findall(amount_pattern, text, flags=re.IGNORECASE)

            if matches:
                _, raw_amount = matches[-1]
                amount = float(raw_amount.replace(',', ''))
            else:
                context['error'] = "Could not detect total amount in the image."
                return render(request, 'home.html', context)

            # Save to DB
            new_entry = Loggerbook.objects.create(
                category=category,
                shop=buyer,
                price=amount,
                userid=user
            )

            if new_entry.id:
                context['success'] = f"Data saved successfully: ₹{new_entry.price} at {new_entry.shop} ({new_entry.category})"
            else:
                context['error'] = "Data save failed. Please try again."

            # Refresh posts
            posts = Loggerbook.objects.filter(userid=user).order_by('-id')
            context['posts'] = posts

            # Recalculate using helper functions
            max_cat = get_max_category(user)
            context['max_category'] = max_cat['category']
            context['max_category_amount'] = max_cat['amount']
            context['total_month'] = get_total_month(user)

        except Exception as e:
            context['error'] = f"Unexpected error: {str(e)}"

    return render(request, 'home.html', context)



def spend_dashboard(request, userid):
    user = get_object_or_404(User, id=userid)

    # Monthly Spend Aggregation
    monthly_data = (
        Loggerbook.objects
        .filter(userid=user)
        .annotate(month=TruncMonth('date'))
        .values('month')
        .annotate(total=Sum('price'))
        .order_by('month')
    )

    months = [entry['month'].strftime('%B') for entry in monthly_data]
    monthly_totals = [float(entry['total']) for entry in monthly_data]

    # Category Spend Aggregation
    category_data = (
        Loggerbook.objects
        .filter(userid=user)
        .values('category')
        .annotate(total=Sum('price'))
        .order_by('-total')
    )

    categories = [entry['category'] for entry in category_data]
    category_totals = [float(entry['total']) for entry in category_data]

    context = {
        'months': months,
        'monthly_totals': monthly_totals,
        'categories': categories,
        'category_totals': category_totals,
        'username': user.username,
        'userid': user.id,
    }

    return render(request, 'report.html', context)

def edit_entry(request, userid, entry_id):
    user = get_object_or_404(User, id=userid)
    entry = get_object_or_404(Loggerbook, id=entry_id, userid=user)

    if request.method == 'POST':
        category = request.POST.get('category')
        shop = request.POST.get('shop')
        price = request.POST.get('price')

        try:
            entry.category = category
            entry.shop = shop
            entry.price = float(price)
            entry.save()

            messages.success(request, "Expense updated successfully.")
            return redirect('home', userid=user.id)  # redirects to book() which recalculates everything

        except Exception as e:
            messages.error(request, f"Error updating entry: {str(e)}")

    context = {
        'entry': entry,
        'userid': user.id,
        'username': user.username
    }
    return render(request, 'edit.html', context)

def logout(request):
    return render(request, 'login.html')

