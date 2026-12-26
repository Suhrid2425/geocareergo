from django.db.models import Q
from django.utils import timezone
from django.shortcuts import redirect, render

from jobs.models import Job


def home(request):

    trending_jobs = Job.objects.filter(
        Q(last_date__isnull=True) | Q(last_date__gte=timezone.localdate()),
        is_active=True,
        is_trending=True
    ).order_by("-created_at")[:6]

    return render(
        request,
        "core/home.html",
        {
            "trending_jobs": trending_jobs,
        }
    )


def mentorship(request):
    return redirect("career:home")
