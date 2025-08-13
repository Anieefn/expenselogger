from django.db.models import Sum
from django.utils import timezone
from .models import Loggerbook

def get_max_category(user):
    max_category = (
        Loggerbook.objects.filter(userid=user)
        .values('category')
        .annotate(total_spent=Sum('price'))
        .order_by('-total_spent')
        .first()
    )
    return {
        'category': max_category['category'] if max_category else None,
        'amount': max_category['total_spent'] if max_category else 0
    }

def get_total_month(user):
    now = timezone.now()
    total_month = (
        Loggerbook.objects.filter(
            userid=user,
            date__year=now.year,
            date__month=now.month
        ).aggregate(total=Sum('price'))['total'] or 0
    )
    return total_month
